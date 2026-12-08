"""Self-check of the parts of the A5 windowing that need no model.

The window boundaries and the exact accumulator are arithmetic, and arithmetic
can be checked without loading 7.6 GiB of weights. Each check is written so that
it can fail: the accumulator is also run on a deliberately wrong accumulation,
and the run refuses if the comparison does not catch it.
"""
import sys
from pathlib import Path

import numpy as np

sys.path[:0] = [str(Path(__file__).resolve().parent)]
import windows as W                                                          # noqa: E402


def check_cut():
 if W.cut(16000 * 10, 16000 * 20) != [(0, 160000)]:
  raise ValueError('a window longer than the recording must give exactly one '
                   'window covering all of it, which is the case that has to '
                   'reproduce the release')
 even = W.cut(16000 * 20, 16000 * 5)
 if even != [(0, 80000), (80000, 160000), (160000, 240000), (240000, 320000)]:
  raise ValueError(f'an exact division gave {even}')
 tail = W.cut(16000 * 5 + 200, 16000 * 5)
 if tail != [(0, 80200)]:
  raise ValueError(f'a tail of 200 samples yields no frame and has to be merged '
                   f'into the window before it, not dropped and not padded. Got '
                   f'{tail}')
 try:
  W.cut(16000, 100)
 except ValueError as exc:
  if 'cannot yield a frame' not in str(exc):
   raise
 else:
  raise ValueError('a window too short for one frame has to be refused')
 if W.frames_for(16000 * 15) != 749 or W.frames_for(399) != 0:
  raise ValueError('frames_for does not match (samples - 400) // 320 + 1')
 return {'cut': 'ok', 'frames_for_15_s': W.frames_for(16000 * 15)}


def relative_gap(a, b):
 """The largest difference, divided by the magnitude of the values."""
 scale = float(max(np.abs(b).max(), 1.0))
 return float(np.abs(a - b).max()) / scale


def release_form(x):
 """The release pooling in the release's precision, as windows.py computes it.

 Not in float64. The comparison exists to report the cancellation between the
 centred form and the accumulator form, and in float64 that cancellation is
 invisible, so a check written in float64 would pass on an implementation the
 real one would fail.
 """
 n = np.float32(len(x))
 mean = x.sum(0) / n
 centred = x - mean
 std = np.sqrt((centred * centred).sum(0) / n + np.float32(1e-5))
 return np.concatenate([mean, std]).astype(np.float64)


def check_accumulator():
 rng = np.random.default_rng(7)
 x = rng.normal(size=(1499, 64)).astype(np.float32)
 accumulated = W.Accumulator()
 for piece in np.array_split(x, 5):
  accumulated.add(piece)
 one_pass, negative = accumulated.pooled()
 two_pass = release_form(x)
 # Relative, as the module compares it. Comparing an absolute gap against a
 # relative tolerance would check something the module does not do, and the
 # tolerance became relative because the real features reach a magnitude of 138
 # where this synthetic case reaches 4.
 gap = relative_gap(one_pass, two_pass)
 if gap > W.TOLERANCE:
  raise ValueError(f'the accumulator and the release form differ by {gap:.3e} of '
                   f'the scale of the values')

 # The comparison has to be able to fail, or a verdict from it means nothing.
 wrong = W.Accumulator()
 for piece in np.array_split(x, 5):
  wrong.add(piece * 1.0001)
 caught = relative_gap(wrong.pooled()[0], two_pass)
 # And once at the size of a real 120 s recording, where the cancellation is
 # largest, so the tolerance is tested where it matters and not only on a
 # small case.
 big = np.random.default_rng(11).normal(size=(5999, 1024)).astype(np.float32)
 big_acc = W.Accumulator()
 for piece in np.array_split(big, 24):
  big_acc.add(piece)
 big_gap = relative_gap(big_acc.pooled()[0], release_form(big))
 if big_gap > W.TOLERANCE:
  raise ValueError(f'at the size of a 120 s recording in 24 windows the two '
                   f'forms differ by {big_gap:.3e}, over the tolerance')
 if caught <= W.TOLERANCE:
  raise ValueError(f'an error of one part in ten thousand came back as '
                   f'{caught:.3e}, inside the tolerance, so the comparison does '
                   f'not detect a wrong accumulation')

 flat = np.full((500, 4), 3.25, dtype=np.float32)
 constant = W.Accumulator()
 for piece in np.array_split(flat, 4):
  constant.add(piece)
 pooled, clipped = constant.pooled()
 # A scale where a relative tolerance has to be anchored: a constant feature
 # has a standard deviation of sqrt(1e-5), which is 0.003, so the divisor is
 # floored at one in both the module and here.
 if abs(pooled[0] - 3.25) > 1e-12 or abs(pooled[4] - np.sqrt(1e-5)) > 1e-9:
  raise ValueError(f'a constant feature pooled to mean {pooled[0]} and deviation '
                   f'{pooled[4]}, which should be 3.25 and sqrt(1e-5)')
 return {'largest_difference': gap, 'detects_one_in_ten_thousand': caught,
         'largest_difference_at_120_s_in_24_windows': big_gap,
         'negative_variances_clipped': negative + clipped}


def main():
 report = {'cut': check_cut(), 'accumulator': check_accumulator()}
 print(f"window boundaries ok, frames at 15 s {report['cut']['frames_for_15_s']}")
 print(f"accumulator against the release form: "
       f"{report['accumulator']['largest_difference']:.3e} on the small case and "
       f"{report['accumulator']['largest_difference_at_120_s_in_24_windows']:.3e} "
       f"at the size of a 120 s recording in 24 windows, and it detects an error "
       f"of one part in ten thousand as "
       f"{report['accumulator']['detects_one_in_ten_thousand']:.3e}")
 return report


if __name__ == '__main__':
 main()
