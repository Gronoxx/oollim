"""Cost of arm A5, one window size at a time, with the phase that sets the peak.

The measures of PROTOCOL.md for each of the three windows, plus one more:
which phase of `fusion.extract` sets the peak at 120 s under each window. The phase figure is measured and not derived from the total.

The two probes compose, and the order matters. `windows.install` wraps
`build_encoder` so each encoder sees one window at a time. `phase_peaks.install`
wraps it again, from outside, so its boundary fires once per block with all of
that block's windows inside the phase. They are therefore closed inner last, and
the run asserts that the release's own binding is back at the end. Closing them
in the other order would leave the windowing installed on a module that claims
to have restored it.

With a window longer than the recording there is one window and the features are
the release's bit for bit, which is this arm's control. `--control` adds that
window so the claim is measured rather than argued.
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
import phase_peaks                                                           # noqa: E402
import windows as W                                                          # noqa: E402
import windows_check                                                         # noqa: E402
from cost_run import (install_e1_with_guard, check_e1, verify_recordings)     # noqa: E402

CONTROL_SECONDS = 1e6


def control_features(E, scorer, checked, resources, window, seconds):
 """Features with a window longer than the recording, against the release's.

 Extracted twice in one process: first with the windowing closed, which is the
 release path, then with it installed. Identical is the claim, and a one-bit
 probe shows the comparison can see a difference of one representable step, so
 a verdict of identical means something.
 """
 import numpy as np
 wav = Path(checked[seconds]['path'])
 text = wav.with_suffix('.txt').read_text().strip()
 # The windowing is already closed when this runs, so the first pass here is
 # the release path and the second is the windowed one. An earlier version had
 # these two labels the other way round, which would have compared the release
 # against itself and called the control passed.
 release, _ = E.extract_one(scorer, wav, text, resources)
 state, close = W.install(window)
 try:
  windowed, _ = E.extract_one(scorer, wav, text, resources)
 finally:
  closed = close()
 if any(v['windows'] != 1 for v in closed['blocks'].values()):
  counts = {k: v['windows'] for k, v in closed['blocks'].items()}
  raise ValueError(f'the control pass used more than one window: {counts}')
 x = np.asarray(windowed, dtype=np.float32).ravel()
 y = np.asarray(release, dtype=np.float32).ravel()
 if x.shape != y.shape:
  raise ValueError(f'the control gave {x.shape} features and the release '
                   f'{y.shape}, which is not a comparison')
 probe = x.copy()
 probe[0] = np.nextafter(probe[0], np.float32(np.inf))
 if probe[0] == x[0] or np.array_equal(x, probe):
  raise ValueError('the comparison does not see a one-bit change, so a verdict '
                   'of identical from it would mean nothing')
 identical = bool(np.array_equal(x, y)) and x.tobytes() == y.tobytes()
 gap = float(np.abs(x.astype(np.float64) - y.astype(np.float64)).max())
 out = {'recording': wav.name, 'seconds': seconds, 'width': int(x.size),
        'identical_to_the_release': identical, 'largest_difference': gap,
        'one_bit_probe_detected': True,
        'windows_per_block': {k: v['windows'] for k, v in closed['blocks'].items()},
        'frames_dropped_per_block': {k: v['frames_dropped']
                                     for k, v in closed['blocks'].items()}}
 if not identical:
  raise ValueError(
      f'the control is not identical to the release: the largest difference is '
      f'{gap:.3e} over {x.size} features of {wav.name}. With a window longer '
      f'than the recording there is one window and the concatenation is the '
      f'original sequence, so a difference here is a fault in the windowing and '
      f'every A5 figure would rest on it.')
 return out


def main():
 ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
 ap.add_argument('--recordings', type=Path, required=True)
 ap.add_argument('--record', type=Path, required=True)
 ap.add_argument('--resources', type=Path, required=True)
 ap.add_argument('--output', type=Path, required=True)
 ap.add_argument('--windows', type=float, nargs='+', default=[5, 10, 20])
 ap.add_argument('--seconds', type=int, nargs='+', default=[15, 30, 45, 60, 90, 120])
 ap.add_argument('--phase-at', type=int, nargs='*', default=[120],
                 help='durations where the phase table is measured as well')
 ap.add_argument('--threads', type=int, default=4)
 ap.add_argument('--control', action='store_true',
                 help='also run a window longer than any recording, which must '
                      'reproduce the release')
 ap.add_argument('--extractor', type=Path, default=ROOT / 'configs/extractor.json')
 a = ap.parse_args()

 # The arithmetic first. It raises, so nothing is measured on a bad accumulator.
 windows_check.main()

 record = json.loads(a.record.read_text())
 checked = verify_recordings(a.recordings, record)

 import torch
 import pronunciation.encoders as encoders
 torch.set_num_threads(a.threads)
 torch.set_num_interop_threads(a.threads)
 pristine = encoders.build_encoder

 import extract_option as E
 report = {'schema_version': 'x2-window-cost-v1', 'threads': a.threads,
           'environment': O.environment(), 'by_window': {}}
 sizes = list(a.windows) + ([CONTROL_SECONDS] if a.control else [])

 for window in sizes:
  label = 'control' if window == CONTROL_SECONDS else f'{window:g}'
  state, close_windows = W.install(window)
  e1_handle, e1_guard, e1_seen = install_e1_with_guard()
  scorer, meta = E.build_scorer(a.extractor)
  plain = [b for b in scorer.blocks if b not in ('ipa', 'phoneticxeus')]
  entry = {'window_seconds': None if label == 'control' else window,
           'durations': {}, 'phases': {}}

  first = min(checked)
  warm = Path(checked[first]['path'])
  started = time.perf_counter()
  E.extract_one(scorer, warm, warm.with_suffix('.txt').read_text().strip(), a.resources)
  entry['warmup_seconds_discarded'] = time.perf_counter() - started

  for seconds in a.seconds:
   if seconds not in checked:
    raise ValueError(f'{seconds} s is not among the verified recordings')
   wav = Path(checked[seconds]['path'])
   text = wav.with_suffix('.txt').read_text().strip()
   _, cost = O.measure(
       lambda: E.extract_one(scorer, wav, text, a.resources), seconds,
       f'A5 {label} at {seconds} s')
   entry['durations'][str(seconds)] = {
       'peak_resident_gib': cost['peak_resident_gib'], 'seconds': cost['seconds'],
       'seconds_per_minute_of_audio': cost['seconds_per_minute_of_audio']}
   print(f"  window {label:>7}  {seconds:3d} s  peak "
         f"{cost['peak_resident_gib']:6.3f} GiB  {cost['seconds']:7.1f} s", flush=True)

   if seconds in (a.phase_at or []):
    probe, close_phases = phase_peaks.install(plain)
    try:
     E.extract_one(scorer, wav, text, a.resources)
    finally:
     table = close_phases()
    entry['phases'][str(seconds)] = table
    print(f"  window {label:>7}  {seconds:3d} s  the phase that sets the peak "
          f"is {table['phase_that_sets_the_peak']}, at "
          f"{table['peak_gib']:.3f} GiB", flush=True)

  e1_guard.remove(); e1_handle.remove()
  entry['e1'] = check_e1(e1_seen, f'the A5 run with window {label}')
  entry['windowing'] = {k: v for k, v in close_windows().items() if k != 'pooled'}
  if encoders.build_encoder is not pristine:
   raise ValueError('the release binding of build_encoder was not restored, so '
                    'the next window would measure through this one\'s wrapper')
  blocks = entry['windowing']['blocks']
  if label == 'control':
   dropped = {k: v['frames_dropped'] for k, v in blocks.items()}
   if any(dropped.values()) or any(v['windows'] != 1 for v in blocks.values()):
    raise ValueError(f'the control used more than one window or dropped frames, '
                     f'{dropped}, so it is not the release and proves nothing')
   # The geometry is not the claim. The claim is that the features come out
   # identical, so they are extracted twice in this one process, once with the
   # windowing still installed and once after it is closed, and compared bit for
   # bit. Measured in the same process so that nothing but the windowing differs.
   entry['control_features'] = control_features(E, scorer, checked, a.resources,
                                                window, min(a.seconds))
  report['by_window'][label] = entry

 a.output.parent.mkdir(parents=True, exist_ok=True)
 a.output.write_text(json.dumps(report, indent=1, sort_keys=True, default=str) + '\n')
 print('written:', a.output)


if __name__ == '__main__':
 main()
