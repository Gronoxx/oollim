#!/usr/bin/env python3
"""How long one utterance takes on the persistent path, measured on its own.

The identity of that path is proved and committed. Its time is not. The identity
file says so in its own note, because both paths ran in one process on a shared
machine, and `persistent_check.py` times only the two together. So any projection
that wants the time of this path has no measured figure to use, and this
produces one.

It is a measurement, so the machine guard applies in full rather than being
bypassed as a pass bypasses it. It refuses on a host that is paging, on one
without the memory the guard requires, and on one running our own heavy work.

It also refuses a figure from a path that did not persist. The record says how
many encoder builds were avoided, and if that is zero the timing is the
per-call path under another name, which is the error this file exists to avoid.

It times one option's persistent path per run, the release by default. For any
other option the installer receipt is the control, because the block comparison
against the release store cannot be one: `UNTOUCHED_BY` gives () for A3 and A5,
which change every block, so there is nothing a store comparison could hold
fixed. A receipt of zero touched instances is refused, since that timing would
be the release path under another name.

    python contrib/X2/persistent_timing.py --self-check
    python contrib/X2/persistent_timing.py --features .../X4/train-features \\
        --resources .../speech/resources --limit 20 --output <dir>
    python contrib/X2/persistent_timing.py --option A3 --features ... \\
        --resources ... --limit 20 --output <dir>
"""
import argparse
import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
for path in (str(ROOT), str(ROOT / 'speech'), str(HERE)):
 if path not in sys.path:
  sys.path.insert(0, path)
import host
import machine
import persistent

MIN_BUILDS_AVOIDED = 1


def gpu_compute_processes():
 """Any compute process on the card, ours included.

 A time measured on the processor while the card is busy is contaminated, and
 the wrapper that waits for our heavy work cannot close the gap: if the
 processor frees first and a card job starts a minute later, a measurement that
 began in that gap is spoiled halfway through. So the refusal lives here, in
 the measurement, and is checked again at the end.
 """
 import subprocess
 out = subprocess.run(['nvidia-smi', '--query-compute-apps=pid,used_memory',
                       '--format=csv,noheader'], capture_output=True, text=True)
 found = []
 for line in out.stdout.splitlines():
  line = line.strip()
  if not line:
   continue
  pid = line.split(',')[0].strip()
  try:
   with open(f'/proc/{pid}/cmdline', 'rb') as handle:
    command = handle.read().replace(b'\0', b' ').decode('utf-8', 'replace')
  except OSError:
   command = '(gone)'
  found.append(f'{line} {command.strip()[:90]}')
 return found


def self_check():
 """The refusal that matters, without building anything."""
 record = {'builds_avoided': 0, 'builds_done': 40}
 try:
  verify(record, 20)
  raise AssertionError('a record with no build avoided was accepted')
 except SystemExit as problem:
  assert 'did not persist' in str(problem), problem
 # A record that did avoid builds passes, and the count has to be consistent
 # with the number of utterances: three encoders per utterance after the first.
 verify({'builds_avoided': 38, 'builds_done': 2}, 20)
 try:
  verify({'builds_avoided': 2, 'builds_done': 38}, 20)
  raise AssertionError('a record avoiding almost nothing was accepted')
 except SystemExit as problem:
  assert 'only 2' in str(problem), problem
 # An option reporting no touched instance has to be refused, and A0 has to
 # pass the same branch, or the control is either absent or blocks the release.
 # This mirrors the refusal in main rather than calling it, because reaching it
 # there needs a scorer, and a self-check that needs 5.5 GiB of weights is a
 # self-check nobody runs.
 for option, touched, should_refuse in (('A3', 0, True), ('A5', 0, True),
                                        ('A3', 210, False), ('A0', 0, False)):
  refused = bool(option != 'A0' and not touched)
  if refused != should_refuse:
   raise AssertionError(f'{option} with {touched} touched instance(s) would be '
                        f'{"refused" if refused else "allowed"} by the control '
                        f'and should be the other')

 print('self-check ok: a timing from a path that avoided no build is refused, '
       'so is one that avoided far fewer than the utterances imply, and so is '
       'an option whose installer touched nothing')


def verify(record, utterances):
 avoided = record.get('builds_avoided', 0)
 if avoided < MIN_BUILDS_AVOIDED:
  raise SystemExit(
   f'the record says {avoided} encoder builds were avoided, so this path did '
   f'not persist and the timing would be the per-call path under another name')
 # Two encoders are built once and reused, so a run over n utterances should
 # avoid about 2(n - 1) builds. Far fewer means the cache was dropped part way.
 expected = 2 * (utterances - 1)
 if avoided < expected // 2:
  raise SystemExit(
   f'the record avoided only {avoided} builds where {utterances} utterances '
   f'imply about {expected}, so the cache was dropped part way and the timing '
   f'mixes the two paths')
 return True


def main():
 ap = argparse.ArgumentParser(description=__doc__,
                              formatter_class=argparse.RawDescriptionHelpFormatter)
 ap.add_argument('--features', type=Path)
 ap.add_argument('--resources', type=Path)
 ap.add_argument('--output', type=Path)
 ap.add_argument('--limit', type=int, default=20)
 ap.add_argument('--threads', type=int, default=4)
 ap.add_argument('--option', default='A0',
                 help='the option whose persistent path is timed. A0, the '
                      'release, is the default and is the only one measured on '
                      '5 December 2026. An option is installed before the '
                      'scorer is built, because A1 and A3 are global forward '
                      'pre-hooks and A5 wraps build_encoder, which the '
                      'persistent cache wraps in turn, so the order is not '
                      'free.')
 ap.add_argument('--window', type=float,
                 help='the window in seconds, for A5 alone, as pass_by_encoder '
                      'takes it')
 ap.add_argument('--verify-once', action='store_true',
                 help='hash each asset once per process instead of once per '
                      'utterance, through this module\'s own verify_once. The '
                      'release re-hashes the phonetic weights of 2.2 GiB on '
                      'every call, and the difference between a run with this '
                      'and a run without it is what that costs per utterance on '
                      'the persistent path')
 ap.add_argument('--not-a-measurement', action='store_true',
                 help='exercise the whole path on a machine that is not quiet, '
                      'to prove an option installs and persists at all. The '
                      'machine guards are skipped, the times are not figures, '
                      'the product says so in its own name and in '
                      'is_measurement, and this module already refuses such a '
                      'file as a figure: cost_hosts.is_measurement reads the '
                      'same marker. Never pass it for a figure.')
 ap.add_argument('--self-check', action='store_true')
 a = ap.parse_args()
 if a.self_check:
  self_check()
  return
 for needed in ('features', 'resources', 'output'):
  if getattr(a, needed) is None:
   ap.error(f'--{needed} is needed unless --self-check is passed')

 # The guard's own names, not a guess at them. An earlier version of this file
 # called refuse_if_dirty and state, neither of which exists, with a hasattr
 # fallback that missed both: it would have raised at the moment it mattered.
 if a.not_a_measurement:
  print('NOT A MEASUREMENT: the machine guards are skipped and the times of '
        'this run are not figures. It runs to prove that the option installs '
        'and the path persists.', flush=True)
 else:
  machine.refuse_if_our_work_is_running()
  machine.refuse_unless_clean()
  on_the_card = gpu_compute_processes()
  if on_the_card:
   raise SystemExit('the card holds compute work, so a time measured on the '
                    'processor now would be contaminated:\n  '
                    + '\n  '.join(on_the_card))
 # The hardware, refused unless it is the host the results of this module are
 # filed under. A time without it is a number, and a time under the block of
 # another machine is worse, because the block makes it look checked.
 facts, host_block = host.committed_block(HERE / 'results')
 before = machine.conditions()

 import torch
 torch.set_num_threads(a.threads)
 manifest = json.loads((a.features / 'manifest.json').read_text())
 rows = manifest['rows'][:a.limit]

 # The scorer and the single-utterance call come from this module's own pass
 # runner, not from a second construction here. An earlier version of this file
 # guessed a from_config that does not exist, and the constructor takes a
 # checkpoint path rather than the extractor metadata, so the guess would have
 # built the wrong thing or failed.
 sys.path.insert(0, str(ROOT / 'speech'))
 import extract_option as E
 from extract_option import build_scorer, extract_one, verify_once
 from pass_by_encoder import install_option_for

 # The option first, then the scorer, then persistence. That is the order
 # pass_by_encoder uses and the comment there says why: A1 and A3 are global
 # forward pre-hooks, so a scorer built before them is a scorer they never
 # reach, and A5 wraps build_encoder, which the persistent cache wraps in turn.
 # A timing of an option that was installed too late is a timing of A0 under
 # another name, which is the error this file already refuses in the other
 # direction for persistence.
 handle, option_state, applied = install_option_for(E, a)
 try:
  scorer, meta = build_scorer(ROOT / 'configs/extractor.json')
  hashing = verify_once(a.verify_once)
  record, close = persistent.install()
  seconds = []
  try:
   for row in rows:
    started = time.perf_counter()
    extract_one(scorer, row['audio_path'], row['reference_text'], a.resources,
                expect_width=scorer.width)
    seconds.append(time.perf_counter() - started)
  finally:
   close()
 finally:
  handle.remove()
 touched = applied()
 if a.option != 'A0' and not touched:
  raise SystemExit(
      f'{a.option} was installed and touched nothing, so this timing is the '
      f'release path under another name. UNTOUCHED_BY says this option changes '
      f'{"every block" if not E.UNTOUCHED_BY.get(a.option, ()) else "some blocks"} '
      f'and the receipt counts {touched}. The block comparison that catches this '
      f'for other options cannot be used for one that leaves no block untouched, '
      f'so the receipt is the control')
 verify(record, len(rows))
 # Checked again, because a card job that started while this was running would
 # have spoiled the second half of it without spoiling the first.
 after_card = [] if a.not_a_measurement else gpu_compute_processes()
 if after_card:
  raise SystemExit('the card took compute work while this was measuring, so '
                   'these times are not a measurement:\n  '
                   + '\n  '.join(after_card))
 first, rest = seconds[0], seconds[1:]
 payload = {
  'schema_version': 'x2-persistent-timing-v1',
  'option': a.option,
  'window_seconds': a.window,
  'option_state': option_state,
  'option_instances_touched': touched,
  'utterances': len(seconds),
  'recording_ids': [row['recording_id'] for row in rows],
  'manifest': '/'.join(Path(a.features).parts[-1:]) + '/manifest.json',
  'first_utterance_seconds': first,
  'seconds_per_utterance_after_the_first': (sum(rest) / len(rest) if rest
                                            else None),
  'seconds_per_utterance_including_the_first': sum(seconds) / len(seconds),
  'all_seconds': seconds,
  'persistent_record': record,
  'threads': a.threads,
  'scorer_blocks': list(scorer.blocks),
  'scorer_width': int(scorer.width),
  'extractor_sha256': __import__('hashlib').sha256(
   (ROOT / 'configs/extractor.json').read_bytes()).hexdigest(),
  'machine_before': before,
  'machine_after': machine.conditions(),
  'is_measurement': not a.not_a_measurement,
  'times_are_for_this_host': not a.not_a_measurement,
  'host': facts,
  'host_block': host_block,
  'verify_once': hashing,
  'card_was_idle_before_and_after': not a.not_a_measurement,
  'note': 'the first utterance carries the cold page cache and the two encoder '
          'builds this path does once, so it is reported separately rather '
          'than dropped, since dropping it would be a choice made inside the '
          'data',
  'what_the_control_is': (
      'the block comparison against the release store is the control for a '
      'pass of an option that leaves some block untouched. It cannot be the '
      'control for one that leaves none, and UNTOUCHED_BY gives () for A3 and '
      'A5 for that reason. So the control here is the installer receipt, '
      'option_instances_touched, which is refused when it is zero for any '
      'option other than A0.'),
 }
 a.output.mkdir(parents=True, exist_ok=True)
 # The name carries the marker too, because a file read out of its directory
 # keeps its name and loses the flag beside it.
 name = ('persistent-timing-not-a-measurement.json' if a.not_a_measurement
         else 'persistent-timing.json')
 (a.output / name).write_text(json.dumps(payload, indent=1) + '\n')
 print(f'{len(seconds)} utterances, first {first:.2f} s, '
       f'{payload["seconds_per_utterance_after_the_first"]:.2f} s each after '
       f'it, {record["builds_avoided"]} builds avoided')
 print(f'written: {a.output / name}')


if __name__ == '__main__':
 main()
