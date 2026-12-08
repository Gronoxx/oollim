"""The trim cell of amendment 6: eight replicates per arm, both readings.

Reads the files cost_run.py wrote, which measure the peak of the whole call with
no probes, and compares the arm with malloc_trim at every phase boundary against
the arm without it. The size was fixed at eight per arm before the runs and
every replicate is reported.

Two readings, as `trim_verdict.py` does for the phase arm, because they can
disagree and the disagreement is the state of the measurement: the difference of
means against the spread, under the convention `eligibility-cross.json` states,
and the order of the values, which uses no spread at all.
"""
import argparse
import json
from itertools import product
from pathlib import Path


def load(directory):
 arms = {'plain': [], 'trim': []}
 for path in sorted(Path(directory).glob('cost-A0*.json')):
  report = json.loads(path.read_text())
  if len(report['runs']) != 1:
   raise ValueError(f'{path.name} holds {len(report["runs"])} runs and this cell '
                    f'measures one duration per process')
  run = report['runs'][0]
  if 'failed' in run:
   raise ValueError(f'{path.name} records a failure: {run["failed"]}')
  if run['audio_seconds'] != 120:
   raise ValueError(f'{path.name} measured {run["audio_seconds"]} s and the cell '
                    f'is 120 s only')
  arm = 'trim' if report.get('trim_between_phases') else 'plain'
  before = run.get('machine_before') or {}
  arms[arm].append({
      'file': path.name, 'replicate': report.get('replicate'),
      'peak_gib': run['peak_resident_gib'], 'seconds': run['seconds'],
      'swap_out_pages_per_second': before.get('swap_out_pages_per_second'),
      'memory_available_without_us_gib':
          before.get('memory_available_without_us_gib'),
      'foreign_above_1_gib': len(before.get('foreign_processes_above_1_gib', []))
      if before else None})
 return arms


def main():
 ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
 ap.add_argument('--cell', required=True)
 ap.add_argument('--output', type=Path, required=True)
 a = ap.parse_args()

 arms = load(a.cell)
 for name, rows in arms.items():
  if len(rows) < 2:
   raise ValueError(f'the {name} arm has {len(rows)} replicates, and a spread '
                    f'from fewer than two is the absence of data and not a '
                    f'precision')
 plain = [row['peak_gib'] for row in arms['plain']]
 trim = [row['peak_gib'] for row in arms['trim']]
 means = {'plain': sum(plain) / len(plain), 'trim': sum(trim) / len(trim)}
 spreads = {'plain': max(plain) - min(plain), 'trim': max(trim) - min(trim)}
 pooled = max(spreads.values())
 difference = means['trim'] - means['plain']
 ratio = abs(difference) / pooled if pooled > 0 else None

 if ratio is None:
  strength = 'not decidable, the replicates gave an identical figure'
 elif ratio > 2:
  strength = f'clear, the difference is {ratio:.2f} times the spread'
 elif ratio > 1:
  strength = f'marginal, the difference is {ratio:.2f} times the spread'
 else:
  strength = f'not decidable, the difference is {ratio:.2f} times the spread'

 lower = sum(1 for one, two in product(plain, trim) if two < one)
 pairs = len(plain) * len(trim)
 disjoint = max(trim) < min(plain) or min(trim) > max(plain)

 # The replicates whose machine conditions were recorded, which is a subset
 # defined by a condition and not by the figures: the guard was written after
 # the first two replicates of each arm, so those carry no reading. It is
 # worth asking what it would mean if the spread fell to the 0.075 GiB that
 # three runs of 12 November showed. It did not, so the question is answered
 # from the other side and those three were not representative.
 clean = {name: [row for row in rows
                 if row['swap_out_pages_per_second'] is not None]
          for name, rows in arms.items()}
 clean_summary = {}
 for name, rows in clean.items():
  values = [row['peak_gib'] for row in rows]
  clean_summary[name] = {
      'n': len(values),
      'mean_gib': sum(values) / len(values) if values else None,
      'spread_gib': (max(values) - min(values)) if len(values) > 1 else None,
      'swap_out_pages_per_second': sorted(
          {row['swap_out_pages_per_second'] for row in rows}),
      'memory_available_without_us_gib': [
          round(row['memory_available_without_us_gib'], 2) for row in rows],
      'foreign_above_1_gib': sorted({row['foreign_above_1_gib'] for row in rows})}
 if clean_summary['plain']['n'] > 1 and clean_summary['trim']['n'] > 1:
  clean_pooled = max(clean_summary['plain']['spread_gib'],
                     clean_summary['trim']['spread_gib'])
  clean_difference = clean_summary['trim']['mean_gib'] - clean_summary['plain']['mean_gib']
  clean_summary['difference_gib'] = clean_difference
  clean_summary['ratio_to_the_spread'] = (abs(clean_difference) / clean_pooled
                                          if clean_pooled else None)

 report = {
     'schema_version': 'x2-trim-cell-v1',
     'with_recorded_conditions_only': clean_summary,
     'amendment': 'AMENDMENT-6.md, size fixed before the runs',
     'exploratory': True,
     'outside_the_default_profile_rule': True,
     'quantity': 'the peak of the whole call at 120 s, measured without probes',
     'by_arm': {name: {'replicates': rows, 'n': len(rows),
                       'mean_gib': means[name], 'spread_gib': spreads[name]}
                for name, rows in arms.items()},
     'difference_gib': difference,
     'against_the_spread': strength,
     'by_order': {'pairs': pairs, 'pairs_where_the_trim_is_lower': lower,
                  'share': lower / pairs, 'disjoint': bool(disjoint)},
 }
 a.output.parent.mkdir(parents=True, exist_ok=True)
 a.output.write_text(json.dumps(report, indent=1, sort_keys=True) + '\n')

 for name in ('plain', 'trim'):
  values = sorted(row['peak_gib'] for row in arms[name])
  print(f"{name:6} n={len(values)}  min {values[0]:.3f}  max {values[-1]:.3f}  "
        f"mean {means[name]:.3f}  spread {spreads[name]:.3f}")
 print(f'difference {difference:+.3f} GiB, {strength}')
 print(f'by order: {lower} of {pairs} pairs favour the trim '
       f'({lower / pairs:.0%}), '
       f'{"disjoint" if disjoint else "overlapping"}')
 for name in ('plain', 'trim'):
  row = clean_summary[name]
  if row['n'] > 1:
   print(f"  with recorded conditions, {name:6} n={row['n']}  "
         f"mean {row['mean_gib']:.3f}  spread {row['spread_gib']:.3f}")
 if 'ratio_to_the_spread' in clean_summary:
  print(f"  with recorded conditions, difference "
        f"{clean_summary['difference_gib']:+.3f} GiB, "
        f"{clean_summary['ratio_to_the_spread']:.2f} times the spread")
 print('written:', a.output)


if __name__ == '__main__':
 main()
