#!/usr/bin/env python3
"""Checks the counts amendment 13 rests on against the records that hold them.

THE COUNTS THIS PROGRAM VERIFIES ARE WITHDRAWN. The records it reads chose the
reference group inside every bootstrap draw, which makes an interval hold zero
whatever it measures, so "none excluding zero" was true of those files and
false of the quantity. It passes, and what it establishes is only that
amendment 13 described the files it had correctly. It establishes NOTHING about
the age CSD coefficient. The corrected reading is in
`results/csd-family-2026-12-06/NOTE.md`, under the dated correction, and it has
38 of 126 cells excluding zero and four rejections.

This program is kept rather than deleted because the argument it checks is a
dated record, and a reader asking whether that argument was honest about its
own inputs is asking something this answers. A reader asking what the
coefficient does must not read it at all.

Amendment 13 fixes the family that amendment 2's confirmatory test is adjusted
over, and it fixes it when some of the family's members have already been read.
That is only legitimate because the choice cannot change an outcome already
reported, and the reason it cannot is a fact about the records rather than an
argument: every age ΔCSD interval read so far includes zero, and a Holm
adjustment only widens an interval.

A fact that an amendment rests on has to be checkable, or the amendment rests on
a sentence. So this program derives from the records:

- how many age ΔCSD cells have been read on the test partition, and how they
  split between the options;
- how many of their unadjusted intervals exclude zero, which has to be none;
- the largest movement among them and its interval;
- the size of each construct's family once A3 is read, under the rule amendment
  13 fixes.

Each figure is then required to appear in the amendment. None is written here as
a literal, because a literal in a checker is a second copy of a figure.

What this does not do, stated so it is not discovered later:

- It does not compute a Holm adjustment. The family is not complete until A3 is
  read, and computing an adjustment over an incomplete family is the thing
  amendment 13 forbids.
- It reads the age grouping, which is the grouping amendment 2 names for the
  confirmatory test. The gender grouping is part of amendment 3's equivalence
  intersection and is not in this family.
- It says nothing about whether A3 should be read. That is amendment 3's clause.
"""
import glob, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
RESULTS = os.path.dirname(HERE)
MODULE = os.path.dirname(RESULTS)
GROUPING = 'age'
UNREAD = ('A3',)
bad = []


def prose(path):
 with open(path, encoding='utf-8') as f:
  return re.sub(r'\s+', ' ', f.read())


def cells():
 """Every age ΔCSD cell of the test partition, with the option it belongs to.

 The option is taken from the report's own label and not from the directory
 name, so a report filed in the wrong place is still counted under the option it
 says it is for.
 """
 out = []
 paths = sorted(glob.glob(os.path.join(HERE, 'equivalence-A*.json')))
 paths += sorted(glob.glob(os.path.join(RESULTS, 'a5-test-equivalence', '*',
                                        'equivalence.json')))
 for path in paths:
  with open(path) as f:
   report = json.load(f)
  label = report['label']
  option = label.split('-')[0].split()[0]
  if not re.fullmatch(r'A\d', option):
   bad.append('%s has the label %r and no option can be read from it'
              % (os.path.relpath(path, MODULE), label))
   continue
  primary = 'S1' not in label.split(', ')
  for construct, per in report['by_construct'].items():
   change = per['by_group'][GROUPING].get('csd_change')
   if change is None:
    bad.append('%s has no %s csd_change for %s, so the family cannot be counted'
               % (os.path.relpath(path, MODULE), GROUPING, construct))
    continue
   out.append({'option': option, 'label': label, 'construct': construct,
               'primary': primary, 'difference': change['difference'],
               'low': change['low'], 'high': change['high']})
 return out


def main():
 read = cells()
 if not read:
  raise SystemExit('no age csd_change cell was found, so there is nothing to '
                   'check and the amendment rests on nothing')
 amendment = prose(os.path.join(MODULE, 'AMENDMENT-13.md'))

 def claim(value, what):
  if value not in amendment:
   bad.append('%s is %s and amendment 13 does not carry it' % (what, value))

 claim('%d age' % len(read), 'the number of age cells read')
 by_option = {}
 for cell in read:
  by_option.setdefault(cell['option'], []).append(cell)
 for option in sorted(by_option):
  claim('%d for %s' % (len(by_option[option]), option),
        'the cells read for %s' % option)

 # The load bearing fact: not one of them excludes zero.
 excluding = [c for c in read if not c['low'] <= 0 <= c['high']]
 if excluding:
  bad.append('%d of the %d cells read exclude zero, first %s %s, so fixing the '
             'family after reading them can change an outcome and amendment 13 '
             'may not rest on this'
             % (len(excluding), len(read), excluding[0]['label'],
                excluding[0]['construct']))

 widest = max(read, key=lambda c: abs(c['difference']))
 claim('%.4f' % abs(widest['difference']), 'the largest movement read')
 claim('%.4f' % abs(widest['low']), 'the low end of its interval')
 claim('%.4f' % widest['high'], 'the high end of its interval')
 if widest['option'] not in amendment:
  bad.append('the largest movement belongs to %s and the amendment does not name '
             'it there' % widest['option'])

 # The family size the amendment fixes: per construct, the primary cells of the
 # options read, plus one cell for each option still unread.
 constructs = sorted({c['construct'] for c in read})
 sizes = set()
 for construct in constructs:
  mine = [c for c in read if c['construct'] == construct and c['primary']]
  sizes.add(len(mine) + len(UNREAD))
 if len(sizes) != 1:
  bad.append('the three constructs would give families of %r, and a rule that '
             'gives a different size per construct is not the rule the amendment '
             'states' % sorted(sizes))
 else:
  claim('%d tests' % sizes.pop(), 'the size of each family once A3 is read')

 # The sensitivity arm must be excluded, and that exclusion has to bite.
 sensitivity = [c for c in read if not c['primary']]
 if not sensitivity:
  bad.append('no cell was classified as the declared sensitivity arm, so the '
             'exclusion amendment 13 fixes cannot be doing anything and the '
             'classification is probably wrong')

 for line in bad:
  print('  ' + line)
 print('THESE COUNTS ARE WITHDRAWN: the records read here chose the reference '
       'group inside each bootstrap draw. See the dated correction in '
       'results/csd-family-2026-12-06/NOTE.md for the result.')
 print('%d divergence(s): %d age cells read over %d option(s), %d excluding zero, '
       '%d sensitivity cell(s) excluded'
       % (len(bad), len(read), len(by_option), len(excluding), len(sensitivity)))
 return 1 if bad else 0


def self_check():
 """A planted interval that excludes zero has to be caught.

 The check that matters here reports none, and a program that reported none
 whatever the records said would be worth nothing.
 """
 rows = [{'low': -0.1, 'high': 0.1}, {'low': 0.02, 'high': 0.09}]
 excluding = [c for c in rows if not c['low'] <= 0 <= c['high']]
 if len(excluding) != 1:
  raise AssertionError('the test for an interval excluding zero found %d of a '
                       'planted 1' % len(excluding))
 touching = [c for c in [{'low': 0.0, 'high': 0.3}] if not c['low'] <= 0 <= c['high']]
 if touching:
  raise AssertionError('an interval whose low end is exactly zero was read as '
                       'excluding zero, and an endpoint at zero includes it')
 print('self-check ok: a planted interval excluding zero is caught and an '
       'endpoint at zero is not')


if __name__ == '__main__':
 self_check()
 raise SystemExit(main())
