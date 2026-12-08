"""One pass over the corpus per encoder, holding one encoder at a time.

The release builds and discards each encoder inside every scoring call, so a
pass over 5,000 recordings builds 15,000 encoders. Two ways out were considered.
Holding all three resident removes the rebuilds and undoes the release's own
discipline, the first line of `extract`'s docstring, at a cost of 5.47 GiB of
weights held at once. This one keeps the discipline: it walks the corpus three
times, with XEUS resident for the first walk, XLS-R for the second and
PhoneticXeus for the third, so three encoders are built in all and never more
than one is resident.

It rests on the blocks being independent inside the release call, which is
checked in the source rather than assumed. In `fusion.py`, every write to
`values` reads only `batch`: line 122 for the plain blocks and lines 140 to 145
for the phonetic pair. The only reads of `values` are the width check at line 148
and the concatenation at line 150. So no block is computed from another.

One qualification, and it is why the groups are three and not four:
`phoneticxeus` and `ipa` both come from the single model pass at line 140, the
first from the frames and the second from the logits. They cannot be separated
without running PhoneticXeus twice.

The mechanism is the release's own loop, restricted. `extract` iterates
`self.blocks`, so setting that to one group makes the call compute that group
and nothing else, through exactly the code the release runs. Nothing
checksummed is edited.
"""
import argparse
import hashlib
import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'speech'), str(HERE)]
import machine                                                              # noqa: E402
import options as O                                                         # noqa: E402
import persistent                                                           # noqa: E402

# The three groups, in the order the release computes them, and the reason the
# third is a pair.
GROUPS = (('xeus',), ('xlsr',), ('phoneticxeus', 'ipa'))


def one_group(E, scorer, group, rows, resources, cache_dir, log, every=25):
 """Walk the corpus once with only this group built, writing each vector."""
 import numpy as np
 original_blocks = scorer.blocks
 scorer.blocks = tuple(group)
 width = sum(scorer.widths[name] for name in group)
 cache_dir.mkdir(parents=True, exist_ok=True)
 state, close = persistent.install()
 done, timings = 0, []
 try:
  for i, row in enumerate(rows, 1):
   target = cache_dir / f"{row['recording_id']}.npz"
   if target.exists():
    held = np.load(target, allow_pickle=False)
    if str(held['audio_sha256']) != row['audio_sha256']:
     raise ValueError(f"the cached {group} of {row['recording_id']} came from "
                      f"audio hashing {str(held['audio_sha256'])[:12]} and the "
                      f"manifest says {row['audio_sha256'][:12]}")
    done += 1
    continue
   started = time.perf_counter()
   vector, _ = E.extract_one(scorer, row['audio_path'], row['reference_text'],
                             resources, expect_width=width)
   elapsed = time.perf_counter() - started
   np.savez(target, vector=np.asarray(vector), audio_sha256=row['audio_sha256'])
   timings.append({'recording_id': row['recording_id'], 'seconds': elapsed,
                   'audio_seconds': row.get('duration_s'), 'position': i})
   done += 1
   if i % every == 0 or i == len(rows):
    log(f"  {'+'.join(group)} {i}/{len(rows)}  "
        f"{(sum(x['seconds'] for x in timings) / max(len(timings), 1)):.2f} s per "
        f"extraction, {state['builds_avoided'] + state['phonetic_builds_avoided']} "
        f"builds avoided")
 finally:
  scorer.blocks = original_blocks
  record = close()
 return {'group': list(group), 'width': width, 'recordings': done,
         'extracted_in_this_run': len(timings), 'timings': timings,
         'persistent_record': record}


def install_option_for(E, a):
 """The option, through the installers of extract_option, or nothing for A0."""
 if a.option == 'A0':
  if a.window:
   raise ValueError('--window was given with A0, which has no window')

  class Nothing:
   def remove(self):
    return None
  return Nothing(), {'option': 'A0', 'changed': 'nothing', 'baseline': True}, \
      (lambda: 0)
 if a.option == 'A5':
  if not a.window:
   raise ValueError('A5 needs --window in seconds')
  handle, state = E.install_a5(a.window)
  return handle, state, (lambda: state.get('calls', 0))
 installers = {'A1': E.install_a1, 'A3': E.install_a3}
 if a.option not in installers:
  raise ValueError(f'{a.option} is not applied by this script. Only A0, A1, A3 '
                   f'and A5 are.')
 handle, state = installers[a.option]()
 field = {'A1': 'patched', 'A3': 'layers_replaced'}[a.option]
 return handle, state, (lambda: int(state.get(field, 0)))


def main():
 ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
 ap.add_argument('--manifest', type=Path, action='append', required=True)
 ap.add_argument('--resources', type=Path, required=True)
 ap.add_argument('--cache', type=Path, required=True)
 ap.add_argument('--output', type=Path, required=True)
 ap.add_argument('--threads', type=int, default=4)
 ap.add_argument('--limit', type=int, default=0)
 ap.add_argument('--extractor', type=Path, default=ROOT / 'configs/extractor.json')
 ap.add_argument('--option', default='A0',
                 help='the X2 option to apply. A1 and A3 install global forward '
                      'pre-hooks, so they compose with the per-encoder walk '
                      'without any ordering question, and A3 then quantizes each '
                      'encoder once instead of once per recording')
 ap.add_argument('--window', type=float,
                 help='the window of arm A5, in seconds')
 ap.add_argument('--reference-store', type=Path,
                 help='assemble the groups into one vector per recording and '
                      'compare with this store, block by block. The X4 store is '
                      'the per-call path of this module, proved to the bit on 13 '
                      'November 2026, so agreeing with it is agreeing with that '
                      'path')
 ap.add_argument('--features-out', type=Path,
                 help='where to write the assembled store')
 ap.add_argument('--not-a-measurement', metavar='REASON', default='',
                 help='run although the machine is shared, marking the timings '
                      'as unusable for a projection')
 a = ap.parse_args()

 machine.refuse_if_our_work_is_running('the per-encoder pass')
 if a.not_a_measurement:
  print(f'the machine guard is bypassed: {a.not_a_measurement}', flush=True)
 else:
  machine.refuse_unless_clean('the per-encoder pass')

 import torch
 torch.set_num_threads(a.threads)
 torch.set_num_interop_threads(a.threads)
 import extract_option as E

 rows = []
 for path in a.manifest:
  loaded = json.loads(path.read_text())
  rows.extend(loaded['rows'] if isinstance(loaded, dict) else loaded)
 if a.limit:
  rows = rows[:a.limit]
 seen = set()
 for row in rows:
  if row['recording_id'] in seen:
   raise ValueError(f"{row['recording_id']} appears twice across the manifests")
  seen.add(row['recording_id'])

 # The option is installed for the whole run, outside the per-group walks, so a
 # hook that fires on the outermost module of a forward pass sees each cached
 # encoder once. A1 and A3 are global forward pre-hooks and A5 wraps
 # build_encoder, which the persistent cache then wraps in turn.
 handle, seen, applied = install_option_for(E, a)
 scorer, meta = E.build_scorer(a.extractor)
 missing = [name for group in GROUPS for name in group if name not in scorer.blocks]
 if missing:
  raise ValueError(f'{missing} are in the group table and not in the scorer, '
                   f'which has {scorer.blocks}, so a pass would skip a block the '
                   f'store needs')
 if set(scorer.blocks) != {name for group in GROUPS for name in group}:
  raise ValueError(f'the scorer has {scorer.blocks} and the groups cover '
                   f'{[n for g in GROUPS for n in g]}. A block outside the groups '
                   f'would never be extracted and the store would be short of it.')

 report = {'schema_version': 'x2-pass-by-encoder-v1',
           'option': a.option, 'window_seconds': a.window,
           'groups': [list(g) for g in GROUPS],
           'recordings': len(rows), 'threads': a.threads,
           'timings_are_not_a_measurement': bool(a.not_a_measurement),
           'not_a_measurement_reason': a.not_a_measurement or None,
           'extractor_sha256': hashlib.sha256(
               Path(a.extractor).read_bytes()).hexdigest(),
           'machine_before': machine.conditions(),
           'environment': O.environment(), 'by_group': {}}

 for group in GROUPS:
  print(f"pass for {'+'.join(group)}", flush=True)
  result = one_group(E, scorer, group, rows, a.resources,
                     a.cache / '+'.join(group),
                     lambda message: print(message, flush=True))
  report['by_group']['+'.join(group)] = result
  report['machine_after_' + '+'.join(group)] = machine.conditions()
  # Written after every group, so an interruption costs one group and not three.
  a.output.parent.mkdir(parents=True, exist_ok=True)
  a.output.with_suffix('.partial.json').write_text(
      json.dumps(report, indent=1, sort_keys=True, default=str) + '\n')

 # Assemble, because three caches are not a store, and compare, because a pass
 # by a new path is worth nothing until it agrees with the path it replaces.
 import numpy as np
 order = [name for group in GROUPS for name in group]
 if order != list(scorer.blocks):
  raise ValueError(f'the groups give the order {order} and the scorer declares '
                   f'{list(scorer.blocks)}. Assembling in the wrong order would '
                   f'put every block under the name of another.')
 assembled, ids = [], []
 for row in rows:
  pieces = []
  for group in GROUPS:
   one = a.cache / '+'.join(group) / f"{row['recording_id']}.npz"
   if not one.exists():
    raise ValueError(f'{one} is missing, so the pass did not finish and the '
                     f'store would be short of a group')
   pieces.append(np.load(one, allow_pickle=False)['vector'])
  assembled.append(np.concatenate(pieces))
  ids.append(row['recording_id'])
 features = np.stack(assembled)
 if features.shape != (len(rows), scorer.width):
  raise ValueError(f'the assembled store is {features.shape} and the scorer '
                   f'declares {(len(rows), scorer.width)}')
 report['assembled'] = {'recordings': len(ids), 'width': int(features.shape[1])}

 if a.features_out:
  a.features_out.parent.mkdir(parents=True, exist_ok=True)
  np.savez_compressed(a.features_out, recording_ids=np.array(ids),
                      features=features)
  report['features_out'] = str(a.features_out)

 if a.reference_store:
  # Only the blocks this option leaves exactly as the release computes them.
  # Comparing a block the option changes would fail by design and say nothing.
  to_check = E.BLOCKS if a.option == 'A0' else E.UNTOUCHED_BY.get(a.option, ())
  if not to_check:
   raise ValueError(f'{a.option} leaves no block untouched, so there is nothing '
                    f'to compare with a store. Drop --reference-store for it.')
  held = dict(np.load(a.reference_store / 'features.npz'))
  where = {str(v): k for k, v in enumerate(held['recording_ids'])}
  by_block, start = {}, 0
  for name in order:
   width = held[name].shape[1]
   if name not in to_check:
    start += width
    continue
   mine = features[:, start:start + width]
   theirs = np.stack([held[name][where[i]] for i in ids])
   gap = np.abs(mine.astype(np.float64) - theirs.astype(np.float64))
   by_block[name] = {'width': int(width),
                     'max_abs_difference': float(gap.max()),
                     'recordings_identical': int((gap.max(axis=1) == 0).sum()),
                     'bitwise': bool(np.array_equal(mine, theirs))}
   start += width
  # A comparison that cannot fail proves nothing.
  probe = features.copy()
  probe[0, 0] = np.nextafter(probe[0, 0], np.inf)
  if np.array_equal(probe, features):
   raise ValueError('the comparison does not see a one-bit change')
  report['against_the_reference_store'] = {
      'store': str(a.reference_store), 'by_block': by_block,
      'one_bit_probe_detected': True,
      'identical': all(row['bitwise'] for row in by_block.values())}
  for name, row in by_block.items():
   print(f"  {name:14} width {row['width']:5d}  max "
         f"{row['max_abs_difference']:.3e}  identical "
         f"{row['recordings_identical']}/{len(ids)}", flush=True)
  bad = [name for name, row in by_block.items() if not row['bitwise']]
  if bad:
   raise ValueError(
       f'the per-encoder pass differs from the reference store in {bad}, by '
       f'{ {k: by_block[k]["max_abs_difference"] for k in bad} }. The store is '
       f'the per-call path of this module, so this path does not reproduce it '
       f'and no pass may use it.')
  print('  identical to the reference store in every block', flush=True)

 handle.remove()
 report['option_record'] = {k: v for k, v in seen.items()
                            if isinstance(v, (int, float, str, bool, type(None)))}
 report['option_touched'] = applied()
 if a.option != 'A0' and not applied():
  raise ValueError(f'{a.option} touched nothing, so this store is the unmodified '
                   f'release under that name. Record: {report["option_record"]}')
 report['machine_after'] = machine.conditions()
 a.output.write_text(json.dumps(report, indent=1, sort_keys=True, default=str) + '\n')
 partial = a.output.with_suffix('.partial.json')
 if partial.exists():
  partial.unlink()
 print('written:', a.output)


if __name__ == '__main__':
 main()
