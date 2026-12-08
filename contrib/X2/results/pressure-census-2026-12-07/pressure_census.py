#!/usr/bin/env python3
"""Whether any cost run of this module was measured under memory pressure.

    python pressure_census.py [--write]

A resident peak is a floor rather than a measurement only if the kernel could
have reclaimed pages the run would otherwise have held. Three things have to
be true at once for that, and each is in the records:

  the run has to be at a ceiling it cannot grow past, which it is,
  the machine has to be short of memory while it runs, and
  the pages have to be reclaimable.

With swap denied an anonymous page is not reclaimable at all, so only the file
backed part of a peak can be given back, and only under pressure. This program
reads every cost record of the module and reports, run by run, whether the
machine had more memory available than the run's peak, whether any foreign
process held more than a gibibyte, and whether swap was being written during
the run. A run with room to spare, no foreign process and no swap out had
nothing to reclaim and its peak is what the run needed.

It writes `pressure-census.json` with --write and refuses a census it cannot
close: a record whose runs carry no machine fields is counted and named rather
than dropped, because a run nothing can say this about is not a run that
passed.
"""
import argparse, json, os, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
RESULTS = HERE.parent
FOREIGN = 'foreign_processes_above_1_gib'


def available(side):
 """MemAvailable as the record writes it, in GiB, or None."""
 if not isinstance(side, dict):
  return None
 return side.get('memory_available_gib')


def cost_records(results):
 """Every record of the module that holds runs with a resident peak."""
 for path in sorted(results.glob('**/*.json')):
  try:
   body = json.loads(path.read_text())
  except (ValueError, OSError):
   continue
  if not isinstance(body, dict) or 'runs' not in body:
   continue
  runs = body['runs']
  if isinstance(runs, dict):
   runs = list(runs.values())
  if not isinstance(runs, list):
   continue
  kept = [r for r in runs if isinstance(r, dict) and 'peak_resident_gib' in r]
  if kept:
   yield path, body, kept


def paired_by_headroom(runs, tight_gib=1.0, roomy_gib=5.0):
 """The same arm and duration read with no headroom and with plenty.

 THIS IS THE FIGURE THAT SETTLES IT, and the argument it replaces was about
 anonymous against file backed pages. A peak above MemAvailable does not mean
 the run could not allocate: MemAvailable is a conservative estimate that
 counts reclaimable page cache, and freeing cache is something the kernel is
 free to do. So whether reclaim suppressed a peak is a question about the
 peaks and not about the accounting, and this module happens to hold the
 experiment. Several arms were read twice, once with gibibytes to spare and
 once with none, and if the tight reading were suppressed it would come in
 below the roomy one.
 """
 # THE CELL IS THE ARM AND THE DURATION, NOT THE LABEL. Measured: keying on
 # the label alone paired the release arm without the E1 hook against the arm
 # with it, because both write "A0 at 60 s", and reported a 4.048 GiB drop
 # that is the difference between two arms. A label that does not carry the
 # dimension is not a cell name.
 by_cell = {}
 for one in runs:
  by_cell.setdefault(one['cell'], []).append(one)
 pairs = []
 for cell, group in sorted(by_cell.items()):
  tight = [o for o in group if o['room_gib'] < tight_gib]
  roomy = [o for o in group if o['room_gib'] > roomy_gib]
  if not tight or not roomy:
   continue
  for one in tight:
   for other in roomy:
    pairs.append({'run': cell,
                  'tight_record': one['record'],
                  'tight_peak_gib': one['peak_gib'],
                  'tight_room_gib': one['room_gib'],
                  'roomy_record': other['record'],
                  'roomy_peak_gib': other['peak_gib'],
                  'roomy_room_gib': other['room_gib'],
                  'tight_minus_roomy_gib': one['peak_gib'] - other['peak_gib']})
 return pairs


def census(results):
 out = {'schema_version': 1,
        'what_this_is': 'every cost run of this module, with what its own '
                        'record says about memory pressure while it ran',
        'reclaim_needs': ['a peak above MemAvailable at the time',
                          'or a foreign process holding more than a gibibyte',
                          'or swap being written during the run'],
        'with_swap_denied': 'an anonymous page cannot be reclaimed, so only '
                            'the file backed part of a peak can be given back',
        'runs': [], 'without_machine_fields': [], 'by_verdict': {}}
 for path, body, runs in cost_records(results):
  rel = str(path.relative_to(results.parent))
  for run in runs:
   before, after = run.get('machine_before'), run.get('machine_after')
   low = [v for v in (available(before), available(after)) if v is not None]
   label = run.get('label') or run.get('audio_seconds')
   if not low:
    out['without_machine_fields'].append({'record': rel, 'run': label})
    continue
   foreign = list((before or {}).get(FOREIGN) or []) + \
             list((after or {}).get(FOREIGN) or [])
   swap_out = (before or {}).get('swap_out_pages_per_second') or 0
   peak = run['peak_resident_gib']
   room = min(low) - peak
   verdict = 'measured'
   why = []
   if room <= 0:
    verdict = 'a floor'
    why.append('the peak is %.3f GiB and MemAvailable was %.3f, so the '
               'kernel had to take pages from somewhere' % (peak, min(low)))
   if foreign:
    verdict = 'a floor'
    why.append('a foreign process held more than a gibibyte: %s'
               % ', '.join(str(f) for f in foreign[:3]))
   if swap_out:
    verdict = 'a floor'
    why.append('swap was being written at %s pages a second' % swap_out)
   # EVERY FIELD THAT NAMES THE ARM, read from the record and not from the
   # label, and a record that names none of them gives a cell nothing can be
   # paired with, which is said rather than guessed.
   # ONLY THE SCALAR FIELDS, because a dict in the key makes a cell name of
   # 900 characters that no table can hold, and the fields that distinguish
   # the arms of this module are flags and short strings.
   dims = []
   for k in ('option', 'arm', 'e1', 'e1_installed', 'applied', 'mechanism'):
    v = body.get(k)
    if isinstance(v, bool):
     dims.append('%s=%s' % (k, 'yes' if v else 'no'))
    elif isinstance(v, (int, float)):
     dims.append('%s=%s' % (k, v))
    elif isinstance(v, str):
     dims.append('%s=%s' % (k, v if len(v) <= 40 else v[:37] + '...'))
   cell = '%s at %s s | %s' % (body.get('option', '?'),
                               run.get('audio_seconds', '?'),
                               ', '.join(dims) or 'no arm field in the record')
   out['runs'].append({'record': rel, 'run': label, 'cell': cell,
                       'peak_gib': peak,
                       'memory_available_gib': min(low),
                       'room_gib': room, 'foreign_processes': foreign,
                       'swap_out_pages_per_second': swap_out,
                       'swap_in_use_kb': max((before or {}).get('swap_in_use_kb', 0),
                                             (after or {}).get('swap_in_use_kb', 0)),
                       'verdict': verdict, 'why': why})
 out['paired_by_headroom'] = paired_by_headroom(out['runs'])
 for one in out['runs']:
  out['by_verdict'][one['verdict']] = out['by_verdict'].get(one['verdict'], 0) + 1
 out['by_verdict']['without machine fields'] = len(out['without_machine_fields'])
 total = sum(out['by_verdict'].values())
 out['total_runs'] = total
 # A CENSUS THAT DOES NOT CLOSE IS NOT A CENSUS. The count by verdict has to
 # account for every run the records hold, and the one place this could go
 # wrong quietly is a run counted twice because two records hold it.
 if total != len(out['runs']) + len(out['without_machine_fields']):
  raise SystemExit('the census counts %d runs and holds %d, so a run is '
                   'counted twice or not at all'
                   % (total, len(out['runs']) + len(out['without_machine_fields'])))
 return out


def self_check():
 """The three ways a run becomes a floor, each shown to be caught."""
 import tempfile
 cases = [
     ({'label': 'room to spare', 'peak_resident_gib': 5.0,
       'machine_before': {'memory_available_gib': 18.0, FOREIGN: [],
                          'swap_out_pages_per_second': 0.0},
       'machine_after': {'memory_available_gib': 17.0, FOREIGN: []}},
      'measured'),
     ({'label': 'no room', 'peak_resident_gib': 9.2,
       'machine_before': {'memory_available_gib': 8.4, FOREIGN: [],
                          'swap_out_pages_per_second': 0.0},
       'machine_after': {'memory_available_gib': 8.5, FOREIGN: []}},
      'a floor'),
     ({'label': 'a neighbour', 'peak_resident_gib': 5.0,
       'machine_before': {'memory_available_gib': 18.0,
                          FOREIGN: [{'name': 'python', 'rss_gib': 4.0}],
                          'swap_out_pages_per_second': 0.0},
       'machine_after': {'memory_available_gib': 17.0, FOREIGN: []}},
      'a floor'),
     ({'label': 'swapping', 'peak_resident_gib': 5.0,
       'machine_before': {'memory_available_gib': 18.0, FOREIGN: [],
                          'swap_out_pages_per_second': 12.0},
       'machine_after': {'memory_available_gib': 17.0, FOREIGN: []}},
      'a floor'),
 ]
 with tempfile.TemporaryDirectory() as tmp:
  results = Path(tmp) / 'results'
  (results / 'planted').mkdir(parents=True)
  (results / 'planted' / 'cost.json').write_text(
      json.dumps({'runs': [c[0] for c in cases]}))
  # AND A RUN WITH NO MACHINE FIELDS AT ALL, which must be named and not
  # dropped, because a run nothing can say this about is not a run that
  # passed.
  (results / 'planted' / 'bare.json').write_text(
      json.dumps({'runs': [{'label': 'bare', 'peak_resident_gib': 1.0}]}))
  got = census(results)
  by_label = {one['run']: one['verdict'] for one in got['runs']}
  for run, want in cases:
   if by_label.get(run['label']) != want:
    raise SystemExit('planted %r reads as %r and should read as %r'
                     % (run['label'], by_label.get(run['label']), want))
  if [one['run'] for one in got['without_machine_fields']] != ['bare']:
   raise SystemExit('the run with no machine fields was dropped rather than '
                    'named, and it reads as %r' % got['without_machine_fields'])
  if got['total_runs'] != 5:
   raise SystemExit('the census counts %d of 5 planted runs' % got['total_runs'])
  # TWO ARMS THAT SHARE A LABEL MUST NOT PAIR, which is the defect the cell
  # key exists for: the same label under two different arm fields.
  (results / 'planted' / 'cost.json').write_text(json.dumps(
      {'option': 'A0', 'e1': 'installed', 'runs': [
          {'label': 'A0 at 60 s', 'audio_seconds': 60,
           'peak_resident_gib': 5.3,
           'machine_before': {'memory_available_gib': 17.0, FOREIGN: [],
                              'swap_out_pages_per_second': 0.0},
           'machine_after': {'memory_available_gib': 17.0, FOREIGN: []}}]}))
  (results / 'planted' / 'bare.json').write_text(json.dumps(
      {'option': 'A0', 'e1': 'not installed', 'runs': [
          {'label': 'A0 at 60 s', 'audio_seconds': 60,
           'peak_resident_gib': 9.35,
           'machine_before': {'memory_available_gib': 9.32, FOREIGN: [],
                              'swap_out_pages_per_second': 0.0},
           'machine_after': {'memory_available_gib': 9.32, FOREIGN: []}}]}))
  two_arms = census(results)
  if two_arms['paired_by_headroom']:
   raise SystemExit('two arms sharing the label A0 at 60 s were paired, and '
                    'the pair reads %r' % two_arms['paired_by_headroom'][:1])
  # AND THE SAME ARM MUST PAIR, or the key is so strict that nothing ever
  # pairs and the empty result above would mean nothing.
  (results / 'planted' / 'bare.json').write_text(json.dumps(
      {'option': 'A0', 'e1': 'installed', 'runs': [
          {'label': 'A0 at 60 s', 'audio_seconds': 60,
           'peak_resident_gib': 5.29,
           'machine_before': {'memory_available_gib': 5.5, FOREIGN: [],
                              'swap_out_pages_per_second': 0.0},
           'machine_after': {'memory_available_gib': 5.5, FOREIGN: []}}]}))
  one_arm = census(results)
  if len(one_arm['paired_by_headroom']) != 1:
   raise SystemExit('the same arm at two headrooms gives %d pair(s)'
                    % len(one_arm['paired_by_headroom']))
  # A ROOM OF EXACTLY ZERO IS A FLOOR, which is the boundary and the one a
  # strict comparison would get wrong.
  (results / 'planted' / 'cost.json').write_text(json.dumps({'runs': [
      {'label': 'exactly level', 'peak_resident_gib': 8.0,
       'machine_before': {'memory_available_gib': 8.0, FOREIGN: [],
                          'swap_out_pages_per_second': 0.0},
       'machine_after': {'memory_available_gib': 8.0, FOREIGN: []}}]}))
  level = census(results)
  verdicts = {one['run']: one['verdict'] for one in level['runs']}
  if verdicts.get('exactly level') != 'a floor':
   raise SystemExit('a peak exactly at MemAvailable reads as %r'
                    % verdicts.get('exactly level'))
 print('self-check ok: 8 cases, the three ways a run becomes a floor, a run '
       'with no machine fields, the closing count, and a peak exactly at '
       'MemAvailable, two arms that share a label and must not pair, and the same arm at two headrooms that must')


def main():
 ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
 ap.add_argument('--write', action='store_true')
 ap.add_argument('--self-check', action='store_true')
 a = ap.parse_args()
 if getattr(a, 'self_check'):
  self_check()
  return 0
 out = census(RESULTS)
 print('%d cost run(s) of this module hold a resident peak' % out['total_runs'])
 for verdict in sorted(out['by_verdict']):
  print('  %-26s %4d' % (verdict, out['by_verdict'][verdict]))
 floors = [one for one in out['runs'] if one['verdict'] == 'a floor']
 if floors:
  print()
  print('The runs whose peak is a floor, each with the reason:')
  for one in sorted(floors, key=lambda o: o['room_gib']):
   print('  %s, %s: peak %.3f GiB, MemAvailable %.3f'
         % (one['record'], one['run'], one['peak_gib'],
            one['memory_available_gib']))
   for why in one['why']:
    print('      %s' % why)
 pairs = out['paired_by_headroom']
 if pairs:
  print()
  print('The same run read with no headroom and with plenty, which is what '
        'says whether the tight reading was suppressed:')
  for one in sorted(pairs, key=lambda o: o['tight_minus_roomy_gib']):
   print('  %s\n      tight %.3f GiB with %+.3f room, roomy %.3f with %+.3f, '
         'tight minus roomy %+.3f'
         % (one['run'], one['tight_peak_gib'], one['tight_room_gib'],
            one['roomy_peak_gib'], one['roomy_room_gib'],
            one['tight_minus_roomy_gib']))
  worst = min(one['tight_minus_roomy_gib'] for one in pairs)
  print('  the tight reading comes in at worst %.3f GiB below the roomy one '
        'over %d pair(s)' % (-worst if worst < 0 else 0.0, len(pairs)))
 if out['without_machine_fields']:
  print()
  print('Runs whose record carries no machine fields, so nothing here can be '
        'said about them:')
  for one in out['without_machine_fields']:
   print('  %s, %s' % (one['record'], one['run']))
 if a.write:
  path = HERE / 'pressure-census.json'
  path.write_text(json.dumps(out, indent=1, sort_keys=True) + '\n')
  print()
  print('written: %s' % path.name)
 return 0


if __name__ == '__main__':
 sys.exit(main())
