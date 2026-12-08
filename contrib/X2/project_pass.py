"""From the cost of fifty utterances to the cost of a pass over the corpus.

The per-utterance measurement is what decides scope, and a projection from it is
not a measurement. Everything this script derives is labelled derived, and the
two things it rests on are reported beside it: how representative the sample is,
and how far the per-utterance cost varies within the sample.

Why a projection and not a measured pass. A pass over the training store takes
hours per option and there are three options, so the decision of whether to
spend that has to be made from a sample. The sample is every tenth development
utterance, 50 rows over all 25 development speakers. Taking the first 50 instead
would have covered 3 speakers and run 31 per cent short of the population mean
duration, which is why the rule is a stride and not a prefix.

The projection is linear in audio seconds plus a fixed cost per utterance, fitted
by least squares over the sample, and the residuals are printed because the model
is worth exactly what they say. A pass is then the fixed cost times the number of
utterances plus the rate times the total audio.
"""
import argparse
import json
import statistics
from pathlib import Path


def durations(manifest_paths):
 """Audio seconds per split, read from the file headers and not decoded."""
 import soundfile
 by_split = {}
 for path in manifest_paths:
  loaded = json.loads(path.read_text())
  rows = loaded['rows'] if isinstance(loaded, dict) else loaded
  for row in rows:
   info = soundfile.info(row['audio_path'])
   entry = by_split.setdefault(row['split'], {'utterances': 0, 'seconds': 0.0})
   entry['utterances'] += 1
   entry['seconds'] += info.frames / info.samplerate
 return by_split


def fit(points):
 """Least squares for seconds = fixed + rate * audio_seconds, with residuals."""
 n = len(points)
 if n < 3:
  raise ValueError(f'{n} points cannot support a fit with two parameters and a '
                   f'residual worth reading')
 xs = [p[0] for p in points]
 ys = [p[1] for p in points]
 mean_x, mean_y = sum(xs) / n, sum(ys) / n
 variance = sum((x - mean_x) ** 2 for x in xs)
 if variance <= 0:
  raise ValueError('every utterance in the sample has the same duration, so a '
                   'rate per second of audio cannot be separated from a fixed '
                   'cost per utterance')
 rate = sum((x - mean_x) * (y - mean_y) for x, y in points) / variance
 fixed = mean_y - rate * mean_x
 residuals = [y - (fixed + rate * x) for x, y in points]
 total = sum((y - mean_y) ** 2 for y in ys)
 explained = 1.0 - sum(r * r for r in residuals) / total if total > 0 else None
 return {'fixed_seconds_per_utterance': fixed,
         'seconds_per_second_of_audio': rate,
         'largest_residual_seconds': max(abs(r) for r in residuals),
         'residual_as_share_of_the_mean': max(abs(r) for r in residuals) / mean_y,
         'share_of_variance_explained': explained,
         'points': n}


def main():
 ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
 ap.add_argument('--measured', type=Path, action='append', required=True,
                 help='an extract-<option>.json from the per-utterance run')
 ap.add_argument('--sample-manifest', type=Path, required=True,
                 help='the manifest the per-utterance run used')
 ap.add_argument('--population-manifest', type=Path, action='append',
                 required=True, help='the full corpus manifests, repeatable')
 ap.add_argument('--output', type=Path, required=True)
 a = ap.parse_args()

 sample = json.loads(a.sample_manifest.read_text())
 sample_rows = sample['rows']
 population = durations(a.population_manifest)
 sample_seconds = [r['duration_s'] for r in sample_rows if 'duration_s' in r]
 if len(sample_seconds) != len(sample_rows):
  raise ValueError(f'{len(sample_rows) - len(sample_seconds)} rows of the sample '
                   f'manifest carry no duration, so the sample cannot be compared '
                   f'with the population it is drawn from')

 # How representative the sample is, which is the first thing a projection rests
 # on and the first thing a reader should be able to doubt.
 dev = population.get('validation') or population.get('dev')
 if not dev:
  raise ValueError(f'the population manifests hold no development split, only '
                   f'{sorted(population)}, so the sample cannot be placed in one')
 population_mean = dev['seconds'] / dev['utterances']
 sample_mean = statistics.fmean(sample_seconds)
 representativeness = {
     'sample_utterances': len(sample_rows),
     'sample_speakers': len({r['speaker_id'] for r in sample_rows}),
     'population_utterances': dev['utterances'],
     'sample_mean_seconds': sample_mean,
     'population_mean_seconds': population_mean,
     'relative_difference': (sample_mean - population_mean) / population_mean}

 report = {'schema_version': 'x2-pass-projection-v1',
           'everything_below_the_measured_block_is_derived': True,
           'sample': representativeness,
           'audio_by_split': {k: {'utterances': v['utterances'],
                                  'minutes': v['seconds'] / 60.0}
                              for k, v in sorted(population.items())},
           'by_option': {}}

 by_id = {r['recording_id']: r for r in sample_rows}
 for path in a.measured:
  measured = json.loads(path.read_text())
  if measured.get('timings_are_not_a_measurement'):
   raise ValueError(
       f'{path.name} was produced with the machine guard bypassed, for this '
       f'reason: {measured.get("not_a_measurement_reason")}. Its timings share a '
       f'machine with other work and {measured.get("seconds_paused", 0):.0f} s of '
       f'them were spent standing aside, so a projection from them would '
       f'describe the contention and not the option. Use a pass measured on a '
       f'clean machine.')
  option = measured['option']
  per = measured.get('per_utterance_seconds') or measured.get('seconds_per_utterance')
  rows = measured.get('timings') or []
  points, ordered = [], []
  for row in rows:
   audio = row.get('audio_seconds')
   if audio is None:
    recording = by_id.get(row.get('recording_id'))
    audio = recording['duration_s'] if recording else None
   if audio is not None and 'seconds' in row:
    points.append((audio, row['seconds']))
    ordered.append((row.get('position'), audio, row['seconds']))
  entry = {'measured': {'total_seconds': measured.get('seconds'),
                        'utterances': len(measured.get('recording_ids', []))
                        or measured.get('utterances'),
                        'seconds_per_utterance': per,
                        'verify_once': measured.get('verify_once'),
                        'trim': measured.get('trim')}}
  if points:
   entry['fit'] = fit(points)
   # The first utterance of a run carries the cold page cache. It is kept in the
   # fit and the fit without it is reported beside it, so the effect is visible
   # and the choice is not made inside the data.
   without_first = [(x, y) for pos, x, y in ordered if pos != 1]
   if len(without_first) >= 3:
    entry['fit_without_the_first_utterance'] = fit(without_first)
   entry['derived_pass_seconds'] = {
       split: entry['fit']['fixed_seconds_per_utterance'] * v['utterances']
       + entry['fit']['seconds_per_second_of_audio'] * v['seconds']
       for split, v in population.items()}
   if 'fit_without_the_first_utterance' in entry:
    other = entry['fit_without_the_first_utterance']
    entry['derived_pass_seconds_without_the_first_utterance'] = {
        split: other['fixed_seconds_per_utterance'] * v['utterances']
        + other['seconds_per_second_of_audio'] * v['seconds']
        for split, v in population.items()}
  else:
   # Without per-utterance timings only the mean is available, and a projection
   # from a mean carries no rate, so it is stated as the cruder thing it is.
   total = measured.get('seconds')
   count = len(measured.get('recording_ids', [])) or None
   if total and count:
    mean = total / count
    entry['derived_pass_seconds_from_the_mean_alone'] = {
        split: mean * v['utterances'] for split, v in population.items()}
    entry['note'] = ('the run recorded no per-utterance timing, so this scales a '
                     'mean by the utterance count and cannot separate a fixed '
                     'cost from a rate per second of audio')
  report['by_option'][option] = entry

 a.output.parent.mkdir(parents=True, exist_ok=True)
 a.output.write_text(json.dumps(report, indent=1, sort_keys=True) + '\n')
 r = representativeness
 print(f"sample: {r['sample_utterances']} utterances over "
       f"{r['sample_speakers']} speakers, mean {r['sample_mean_seconds']:.2f} s "
       f"against the development mean of {r['population_mean_seconds']:.2f} s, "
       f"{r['relative_difference']:+.2%}")
 for split, v in report['audio_by_split'].items():
  print(f"  {split:11} {v['utterances']:5d} utterances, {v['minutes']:8.2f} minutes")
 for option, entry in sorted(report['by_option'].items()):
  print(f"\n{option}: measured {entry['measured']['seconds_per_utterance']} s per "
        f"utterance over {entry['measured']['utterances']} utterances")
  if 'fit' in entry:
   f = entry['fit']
   print(f"  derived fit: {f['fixed_seconds_per_utterance']:.2f} s per utterance "
         f"plus {f['seconds_per_second_of_audio']:.2f} s per second of audio, "
         f"largest residual {f['residual_as_share_of_the_mean']:.1%} of the mean")
   for split, seconds in sorted(entry['derived_pass_seconds'].items()):
    other = entry.get('derived_pass_seconds_without_the_first_utterance', {})
    extra = (f", {other[split] / 3600:6.2f} without the first utterance"
             if split in other else '')
    print(f"  derived pass over {split:11} {seconds / 3600:6.2f} hours{extra}")
  elif 'derived_pass_seconds_from_the_mean_alone' in entry:
   for split, seconds in sorted(
           entry['derived_pass_seconds_from_the_mean_alone'].items()):
    print(f"  derived from the mean alone, pass over {split:11} "
          f"{seconds / 3600:6.2f} hours")
 print('\nwritten:', a.output)


if __name__ == '__main__':
 main()
