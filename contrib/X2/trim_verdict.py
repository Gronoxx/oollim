"""Fact 3: does malloc_trim between the phases change the peak, decidably?

Reads the two arms phase_run.py wrote, with and without the trim, and compares
them duration by duration. The convention is the one eligibility-cross.json
states and is repeated here rather than assumed: a difference is clear when it
exceeds twice the spread of the measurements it rests on, marginal between once
and twice, and not decidable below once. The factor of two is a convention this
module states, not something the protocol fixes.

Two quantities, and they answer different things.

 returned   what the trim actually gave back, from the resident size read on
            both sides of the call at the same boundary. It needs no replicate
            to mean something, because it is a difference measured within one
            call.
 peak       whether the peak moved. It needs replicates, and the verdict is
            withheld when the difference is inside the spread.

A run with one replicate per duration is never called decidable, because a
spread of zero there comes from the absence of data and not from precision.
"""
import argparse
import json
from pathlib import Path


def spread_and_peaks(entry):
 replicates = entry.get('replicates')
 if replicates:
  peaks = [r['peak_gib'] for r in replicates]
 else:
  peaks = [entry['peak_gib']]
 return peaks, (max(peaks) - min(peaks)), sum(peaks) / len(peaks)


def floors(entry, phases):
 """Mean resident floor at each phase boundary, over the replicates."""
 runs = entry.get('replicates') or [entry]
 out = {}
 for phase in phases:
  values = [r['phases'][phase]['rss_before_gib'] for r in runs]
  out[phase] = {'mean_gib': sum(values) / len(values), 'values_gib': values}
 return out


def separation(one, two):
 """An order-based reading that does not use the spread at all.

 The convention above compares a difference of means against a spread, and with
 three measurements a spread is a poor estimate. This looks instead at the order
 of the values: how many of the pairs between the two sets go one way, and
 whether the two sets are disjoint.

 For two labelled groups of three there are 20 ways to split six values, and
 exactly one of them puts all of the first group below all of the second, so
 complete separation in a stated direction has probability 1 in 20 under random
 ordering. That is a statement about this comparison and not a test the protocol
 fixes, and it is reported beside the convention rather than instead of it,
 including when the two disagree.
 """
 from itertools import product
 lower = sum(1 for a, b in product(one, two) if b < a)
 higher = sum(1 for a, b in product(one, two) if b > a)
 pairs = len(one) * len(two)
 disjoint = max(two) < min(one) or min(two) > max(one)
 direction = ('every trimmed peak below every untrimmed one' if max(two) < min(one)
              else 'every trimmed peak above every untrimmed one'
              if min(two) > max(one) else 'the two sets overlap')
 return {'pairs': pairs, 'pairs_where_the_trim_is_lower': lower,
         'pairs_where_the_trim_is_higher': higher,
         'disjoint': bool(disjoint), 'reading': direction,
         'ways_to_split': 20 if pairs == 9 else None,
         'probability_of_complete_separation_under_random_ordering':
             0.05 if pairs == 9 else None}


def strength(margin, spread, n):
 if n < 2:
  return 'not decidable, one measurement gives no spread'
 if spread <= 0:
  return 'not decidable, the replicates gave an identical figure'
 ratio = abs(margin) / spread
 if ratio > 2:
  return f'clear, the difference is {ratio:.2f} times the spread'
 if ratio > 1:
  return f'marginal, the difference is {ratio:.2f} times the spread'
 return f'not decidable, the difference is {ratio:.2f} times the spread'


def main():
 ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
 ap.add_argument('--without', type=Path, required=True)
 ap.add_argument('--with-trim', type=Path, required=True)
 ap.add_argument('--output', type=Path, required=True)
 a = ap.parse_args()
 plain = json.loads(a.without.read_text())
 trimmed = json.loads(a.with_trim.read_text())
 if plain.get('trim_at_every_boundary') or not trimmed.get('trim_at_every_boundary'):
  raise ValueError(f'the arms are the wrong way round or mislabelled: the file '
                   f'given as untrimmed reports trim '
                   f'{plain.get("trim_at_every_boundary")} and the other reports '
                   f'{trimmed.get("trim_at_every_boundary")}')
 if plain['option'] != trimmed['option']:
  raise ValueError(f'{plain["option"]} against {trimmed["option"]}, which is a '
                   f'comparison of two options and not of the trim')
 phases = plain['phase_order']
 if phases != trimmed['phase_order']:
  raise ValueError(f'the two arms report different phases, {phases} against '
                   f'{trimmed["phase_order"]}')
 shared = sorted(set(plain['by_duration']) & set(trimmed['by_duration']), key=int)
 if not shared:
  raise ValueError('the two arms share no duration, so there is nothing to compare')
 report = {'schema_version': 'x2-trim-verdict-v1', 'option': plain['option'],
           'convention': 'clear above twice the spread, marginal between once '
                         'and twice, not decidable below once',
           'by_duration': {}}
 for secs in shared:
  one = plain['by_duration'][secs]
  two = trimmed['by_duration'][secs]
  peaks_one, spread_one, mean_one = spread_and_peaks(one)
  peaks_two, spread_two, mean_two = spread_and_peaks(two)
  pooled = max(spread_one, spread_two)
  margin = mean_two - mean_one
  returned = [r['trim']['returned_in_total_gib']
              for r in (two.get('replicates') or [two])]
  entry = {
      'peak_mean_without_gib': mean_one, 'peak_mean_with_trim_gib': mean_two,
      'peaks_without_gib': peaks_one, 'peaks_with_trim_gib': peaks_two,
      'spread_without_gib': spread_one, 'spread_with_trim_gib': spread_two,
      'difference_gib': margin,
      'verdict': strength(margin, pooled, min(len(peaks_one), len(peaks_two))),
      'separation': separation(peaks_one, peaks_two),
      'floor_without_gib': floors(one, phases),
      'floor_with_trim_gib': floors(two, phases),
      'floor_dropped_gib': {
          phase: (floors(one, phases)[phase]['mean_gib']
                  - floors(two, phases)[phase]['mean_gib'])
          for phase in phases},
      'returned_by_trim_gib': returned,
      'returned_by_trim_mean_gib': sum(returned) / len(returned),
      'boundaries_where_glibc_said_it_released':
          [r['trim']['boundaries_where_glibc_said_it_released']
           for r in (two.get('replicates') or [two])]}
  report['by_duration'][secs] = entry
  print(f"{int(secs):4d} s  without trim {mean_one:6.3f}  with trim "
        f"{mean_two:6.3f}  difference {margin:+6.3f}  returned by the trim "
        f"{entry['returned_by_trim_mean_gib']:6.3f}", flush=True)
  print(f"        {entry['verdict']}", flush=True)
  sep = entry['separation']
  print(f"        by the order: {sep['pairs_where_the_trim_is_lower']} of "
        f"{sep['pairs']} pairs favour the trim, "
        f"{'disjoint sets' if sep['disjoint'] else 'overlapping sets'}, "
        f"{sep['reading']}", flush=True)
  dropped = '  '.join(f'{phase} {entry["floor_dropped_gib"][phase]:+.3f}'
                      for phase in phases)
  print(f'        floor between phases, drop with the trim: {dropped}',
        flush=True)
 a.output.parent.mkdir(parents=True, exist_ok=True)
 a.output.write_text(json.dumps(report, indent=1, sort_keys=True) + '\n')
 print('written:', a.output)


if __name__ == '__main__':
 main()
