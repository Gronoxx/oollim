"""Which part of the XEUS phase sets the peak: the frontend or the blocks?

The phase table locates the peak of a scoring call in the xeus phase, and the
attention test rules out the attention working table as the cause. This asks
which direct child of the XEUS encoder the peak falls in, because a fixed window
limits a convolutional frontend and a stack of blocks in different proportions
and the expected return of arm A5 depends on which one it is.

No new model and no new pass. The encoder the release builds is used as it is,
with a pair of hooks on each of its direct children. Only direct children are
hooked: the high-water mark is reset at each entry, and a nested pair would
reset the mark its parent is measuring.
"""
import argparse
import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'speech'), str(HERE)]
import options as O                                                          # noqa: E402
from cost_run import (install_option, install_e1_with_guard, check_e1,        # noqa: E402
                      verify_recordings)


def install(on_first_encoder, into=None):
 """Hook the direct children of the first encoder the release builds.

 The first `build_encoder` call of `fusion.extract` is the xeus block. Both
 bindings of the name are patched, because `fusion.py` line 8 imports its own
 and patching the encoders module alone never reaches it.

 One level at a time, and that is a constraint and not a preference. A hook on a
 grandchild resets the high-water mark inside the window its parent is being
 measured over, so the parent's figure would become the largest of whatever ran
 after its last grandchild rather than its own peak. To go deeper, name the
 child in `into` and run again: XeusEncoder has frontend, preencoder and
 encoder, and `--into encoder` then gives the parts of the block stack.
 """
 import pronunciation.encoders as encoders
 import pronunciation.fusion as fusion

 original = encoders.build_encoder
 if original is not fusion.build_encoder:
  raise ValueError('the two bindings of build_encoder already differ, so one is '
                   'someone else\'s patch and wrapping both would nest it')
 state = {'calls': 0, 'children': {}, 'order': [], 'hooked': False}

 def enter(name):
  def hook(module, args):
   O.reset_peak()
   state['children'].setdefault(name, {})['entered'] = \
       state['children'].get(name, {}).get('entered', 0) + 1
   state['children'][name]['rss_at_entry_gib'] = O.read_peak_kb() / (1024 ** 2)
   state['children'][name]['started'] = time.perf_counter()
   return None
  return hook

 def leave(name):
  def hook(module, args, output):
   entry = state['children'][name]
   hwm = O.read_peak_kb()
   grew = hwm / (1024 ** 2) - entry['rss_at_entry_gib']
   # The largest pass through this child is what a peak is about, so the
   # maximum is kept rather than the last or the mean.
   if grew > entry.get('grew_gib', -1.0):
    entry['grew_gib'] = grew
    entry['hwm_gib'] = hwm / (1024 ** 2)
   entry['seconds'] = entry.get('seconds', 0.0) + (time.perf_counter()
                                                   - entry['started'])
   return None
  return hook

 def build_encoder(cfg, *args, **kwargs):
  model = original(cfg, *args, **kwargs)
  state['calls'] += 1
  if state['calls'] == 1 and on_first_encoder:
   root = model
   if into:
    # A dotted path, because one level is sometimes not enough. With
    # return_all_hs the block stack is iterated layer by layer rather than
    # called as a container, so a hook on `encoder.encoders` never fires and
    # the level has to be `encoder.encoders` to reach the layers themselves.
    for step in into.split('.'):
     available = dict(root.named_children())
     if step not in available:
      raise ValueError(f'{step} is not a child of this level. Its children are '
                       f'{sorted(available)}, and the path asked for was {into}')
     root = available[step]
    state['into'] = into
   for name, child in root.named_children():
    state['order'].append(name)
    child.register_forward_pre_hook(enter(name))
    child.register_forward_hook(leave(name))
   state['hooked'] = True
   if len(state['order']) < 2:
    raise ValueError(
        f'the level being measured has {len(state["order"])} children, '
        f'{state["order"]}, so the table would attribute the peak to the only '
        f'row in it, which is not an attribution. Name a child with --into to '
        f'go one level down.')
  return model

 encoders.build_encoder = build_encoder
 fusion.build_encoder = build_encoder

 def close():
  encoders.build_encoder = original
  fusion.build_encoder = original
  if not state['hooked']:
   raise ValueError('no encoder was built, so no child was hooked and this run '
                    'measured nothing')
  # .get, because a hooked child that never ran a forward has no entry at all.
  # Indexing it raised a KeyError inside close, so the run died on the way to
  # reporting which children were silent, which is the one thing close is for.
  silent = [n for n in state['order']
            if 'grew_gib' not in state['children'].get(n, {})]
  if len(silent) == len(state['order']):
   raise ValueError(f'none of the {len(silent)} children ran a forward, so the '
                    f'table would be empty: {silent}')
  measured = {n: state['children'][n] for n in state['order']
              if 'grew_gib' in state['children'].get(n, {})}
  winner = max(measured, key=lambda n: measured[n]['hwm_gib'])
  # A child that sets the peak without having grown is not an attribution: its
  # reading is the floor it inherited. That happened at `--into encoder`, where
  # the block stack never ran because the container is not called, and
  # after_norm came out as the peak with a growth of 0.000. The table was
  # written and said nothing.
  if measured[winner]['grew_gib'] <= 0:
   raise ValueError(
       f'{winner} is reported as setting the peak and grew '
       f"{measured[winner]['grew_gib']:.3f} GiB, so its reading is the floor it "
       f'inherited and not an attribution. Children that never ran: '
       f'{silent}. The level being measured is wrong, or the child that does the '
       f'work is not called as a module at this level.')
  return {'children_in_declaration_order': state['order'],
          'children_that_never_ran': silent,
          'by_child': measured,
          'child_that_sets_the_peak': winner,
          'peak_gib': measured[winner]['hwm_gib']}

 return state, close


def main():
 ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
 ap.add_argument('--recordings', type=Path, required=True)
 ap.add_argument('--record', type=Path, required=True)
 ap.add_argument('--resources', type=Path, required=True)
 ap.add_argument('--output', type=Path, required=True)
 ap.add_argument('--option', default='A0')
 ap.add_argument('--seconds', type=int, nargs='+', default=[120])
 ap.add_argument('--threads', type=int, default=4)
 ap.add_argument('--extractor', type=Path, default=ROOT / 'configs/extractor.json')
 ap.add_argument('--into', help='measure the children of this child instead of '
                                'the top level, in a run of its own')
 a = ap.parse_args()

 record = json.loads(a.record.read_text())
 checked = verify_recordings(a.recordings, record)

 import torch
 torch.set_num_threads(a.threads)
 torch.set_num_interop_threads(a.threads)
 handle, seen, applied = install_option(a.option)
 e1_handle, e1_guard, e1_seen = install_e1_with_guard()

 import extract_option as E
 scorer, meta = E.build_scorer(a.extractor)
 report = {'schema_version': 'x2-xeus-submodules-v1', 'option': a.option,
           'level': a.into or 'the encoder itself', 'threads': a.threads,
           'environment': O.environment(), 'by_duration': {}}

 first = min(checked)
 warm = Path(checked[first]['path'])
 started = time.perf_counter()
 E.extract_one(scorer, warm, warm.with_suffix('.txt').read_text().strip(), a.resources)
 report['warmup_seconds_discarded'] = time.perf_counter() - started

 for seconds in a.seconds:
  if seconds not in checked:
   raise ValueError(f'{seconds} s is not among the verified recordings')
  wav = Path(checked[seconds]['path'])
  text = wav.with_suffix('.txt').read_text().strip()
  state, close = install(True, a.into)
  try:
   E.extract_one(scorer, wav, text, a.resources)
  finally:
   table = close()
  report['by_duration'][str(seconds)] = table
  rows = sorted(table['by_child'].items(), key=lambda kv: -kv[1]['hwm_gib'])
  print(f'{seconds:3d} s, {len(rows)} child(ren) measured, the peak is in '
        f'{table["child_that_sets_the_peak"]}', flush=True)
  for name, e in rows:
   print(f'    {name:18} peak {e["hwm_gib"]:6.3f} GiB  grew {e["grew_gib"]:6.3f}  '
         f'{e["seconds"]:6.2f} s  {e["entered"]} pass(es)', flush=True)
  if table['children_that_never_ran']:
   print(f'    never ran: {table["children_that_never_ran"]}', flush=True)

 e1_guard.remove(); e1_handle.remove()
 report['e1'] = check_e1(e1_seen, 'the submodule run')
 handle.remove()
 a.output.parent.mkdir(parents=True, exist_ok=True)
 a.output.write_text(json.dumps(report, indent=1, sort_keys=True, default=str) + '\n')
 print('written:', a.output)


if __name__ == '__main__':
 main()
