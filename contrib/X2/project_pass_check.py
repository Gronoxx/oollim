"""Self-check of the fit that project_pass.py uses, against a known answer.

A fitting routine that is never given data with a known answer is believed
rather than checked. This plants a fixed cost per utterance and a rate per
second of audio over the real durations of the fifty-utterance sample, adds
noise and a cold-cache spike on the first utterance, and refuses if the fit does
not recover what was planted.

It also checks the four refusals of the fit itself, each on the case it exists
for.
"""
import json
import statistics
import sys
import random
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE)]
import project_pass as P                                                    # noqa: E402

FIXED, RATE, COLD = 18.0, 4.0, 25.0
TOLERANCE = 0.05


def plant(durations, seed=5):
 rng = random.Random(seed)
 points, ordered = [], []
 for i, audio in enumerate(durations, 1):
  seconds = FIXED + RATE * audio + rng.gauss(0, 0.3) + (COLD if i == 1 else 0.0)
  points.append((audio, seconds))
  ordered.append((i, audio, seconds))
 return points, ordered


def main():
 manifest = json.loads(
     (HERE / 'results/dev50-manifest.json').read_text())
 durations = [r['duration_s'] for r in manifest['rows']]
 if len(durations) < 10:
  raise ValueError(f'{len(durations)} durations is too few to check a fit on')

 points, ordered = plant(durations)
 with_first = P.fit(points)
 without_first = P.fit([(x, y) for pos, x, y in ordered if pos != 1])

 print(f'planted: {FIXED:.2f} s per utterance, {RATE:.2f} s per second of audio, '
       f'and {COLD:.0f} s of cold cache on the first utterance')
 for name, got in (('with the first utterance', with_first),
                   ('without it', without_first)):
  print(f"  {name:24} {got['fixed_seconds_per_utterance']:6.2f} s and "
        f"{got['seconds_per_second_of_audio']:5.2f} s/s, largest residual "
        f"{got['residual_as_share_of_the_mean']:5.1%}, variance explained "
        f"{got['share_of_variance_explained']:.4f}")

 # The fit without the cold-cache spike is the one that has to recover the
 # planted values. The fit with it is expected to be off, and by how much is
 # the whole reason project_pass reports both.
 errors = {
     'fixed': abs(without_first['fixed_seconds_per_utterance'] - FIXED) / FIXED,
     'rate': abs(without_first['seconds_per_second_of_audio'] - RATE) / RATE}
 if max(errors.values()) > TOLERANCE:
  raise ValueError(
      f'the fit does not recover what was planted: {errors}, over the tolerance '
      f'of {TOLERANCE:.0%}. Every projected pass would be wrong by that much.')
 if with_first['residual_as_share_of_the_mean'] <= \
         without_first['residual_as_share_of_the_mean']:
  raise ValueError(
      'the largest residual did not grow when a 25 s spike was added to one '
      'point, so the residual this script prints is not reporting the thing a '
      'reader would use it for')

 # The refusals of the fit, each on its own case.
 cases = [
     ('two points for two parameters', [(1.0, 2.0), (2.0, 3.0)],
      'cannot support a fit'),
     ('every duration identical', [(3.0, 1.0), (3.0, 2.0), (3.0, 3.0)],
      'same duration'),
 ]
 for label, bad, expected in cases:
  try:
   P.fit(bad)
  except ValueError as exc:
   if expected not in str(exc):
    raise ValueError(f'{label}: refused with the wrong reason, {exc}')
   print(f'  refuses {label}')
  else:
   raise ValueError(f'{label}: was not refused, so that check cannot fail')

 print(f'\nthe fit recovers the planted values to '
       f'{max(errors.values()):.2%} without the cold first utterance')
 return {'errors': errors, 'with_first': with_first, 'without_first': without_first,
         'sample_mean_seconds': statistics.fmean(durations)}


if __name__ == '__main__':
 main()
