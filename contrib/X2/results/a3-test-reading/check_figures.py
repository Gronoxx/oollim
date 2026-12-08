"""Every figure of A3-TEST-READING-NOTE.md against the two readings it compares.

The note states three correlations with their intervals, three difference
summaries over 105 keys, three counts of where A3 is ahead, and two differences
it refuses to call a verdict. All of them are derived here from metrics.json and
from the A1 reading, and the note has to say each one. The A1 reading lives in
the work directory, so this program is given its path and refuses without it
rather than passing on a comparison it did not make.

Usage:
  python3 check_figures.py [--a1 <path to the A1 reading metrics.json>]
"""
import argparse, json, os, re, statistics, sys

HERE = os.path.dirname(os.path.abspath(__file__))
NOTE = os.path.join(HERE, 'A3-TEST-READING-NOTE.md')
A1_DEFAULT = os.path.join(os.path.dirname(HERE), 'a1-test-2026-12-04',
                          'metrics.json')


def records(path):
 with open(path, encoding='utf-8') as handle:
  return {row['key']: row for row in json.load(handle)['records']}


def differences(a1, a3):
 found = []
 for key in sorted(a3):
  if key not in a1:
   continue
  for measure in ('pearson', 'spearman', 'mae'):
   here = a3[key]['coverage']['T-all'].get(measure)
   there = a1[key]['coverage']['T-all'].get(measure)
   if here is not None and there is not None:
    found.append((key, measure, there, here, here - there))
 return found


def expectations(a1, a3):
 """Each figure the note must carry, derived from the records."""
 rows = differences(a1, a3)
 wanted = {}
 for key in sorted(a3):
  if not key.startswith('S1|spearman|'):
   continue
  cell = a3[key]['coverage']['T-all']
  interval = cell['interval']['spearman']
  name = key.split('|')[-1]
  wanted['%s rho' % name] = '%+.4f' % cell['spearman']
  wanted['%s interval low' % name] = '%+.4f' % interval['low']
  wanted['%s interval high' % name] = '%+.4f' % interval['high']
  wanted['%s difference' % name] = '%+.4f' % (
   cell['spearman'] - a1[key]['coverage']['T-all']['spearman'])
 for measure in ('pearson', 'spearman', 'mae'):
  sub = [row[4] for row in rows if row[1] == measure]
  wanted['%s median' % measure] = '%+.4f' % statistics.median(sub)
  wanted['%s ahead' % measure] = str(sum(
   1 for value in sub if (value < 0 if measure == 'mae' else value > 0)))
 wanted['keys'] = str(len(a3))
 return wanted


def check(note, wanted):
 return ['%s: the records give %s and the note does not say it' % (name, text)
         for name, text in wanted.items()
         if text not in note and text.lstrip('+') not in note]


def self_check(a1, a3):
 """A planted shift has to break the note, or this program proves nothing."""
 note = open(NOTE, encoding='utf-8').read()
 if check(note, expectations(a1, a3)):
  raise AssertionError('the note does not match its own records, so planting '
                       'below would prove nothing')
 planted = json.loads(json.dumps(a3))
 for key in planted:
  if key.startswith('S1|spearman|'):
   planted[key]['coverage']['T-all']['spearman'] += 0.0123
 if not check(note, expectations(a1, planted)):
  raise AssertionError('the note was accepted against records whose S1 '
                       'correlations all moved by 0.0123, so this checker '
                       'cannot fail and is not a check')
 print('self-check ok: the note is refused when the S1 correlations move by '
       '0.0123, so a clean result below is a reading')


def main():
 parser = argparse.ArgumentParser()
 parser.add_argument('--a1', default=A1_DEFAULT)
 arguments = parser.parse_args()
 if not os.path.exists(arguments.a1):
  raise SystemExit('the A1 reading is not at %s, and every difference in the '
                   'note is against it, so this run would check only half the '
                   'figures. Give --a1.' % arguments.a1)
 a3 = records(os.path.join(HERE, 'metrics.json'))
 a1 = records(arguments.a1)
 self_check(a1, a3)
 missing = check(open(NOTE, encoding='utf-8').read(), expectations(a1, a3))
 for line in missing:
  print('  ' + line)
 print('divergences: %d over %d figure(s) derived from the records'
       % (len(missing), len(expectations(a1, a3))))
 return 1 if missing else 0


if __name__ == '__main__':
 sys.exit(main())
