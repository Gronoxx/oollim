#!/usr/bin/env python3
"""Recomputes every figure of the X4 card from the record and the predictions.

Every figure of the card is recomputed here from `metrics.json`,
`predictions.npz` and `prefixed-reading.json`, and required where the card
states it. A difference is derived from the record and never from two values a
table has already rounded.

What this derives rather than reads:

- the construct each column of `predictions.npz` holds. It is not stored
  anywhere in the record, so it is derived: the column that reproduces the
  recorded correlation of every record of a construct, refused unless exactly
  one column does and unless it beats every other column by a factor of a
  thousand.
- every T-all Pearson correlation of all the records, recomputed from the
  predictions and required to agree with the stored value. The agreement is
  close and not bitwise: the archive stores float32 while the evaluation
  computed in float64, so the recomputation lands about 5e-09 away, and that
  figure is printed rather than assumed.
- the best correlation per construct with and without the blocks the card's
  exposure section names, the system, the rule and the block set each belongs
  to, and the difference between the two.
- the range the released heads reach across their selection rules.
- the coverage, the resample count and the seed.
- that the two forms of `fast_pearson`, before and after the flatten, return
  bitwise identical values on every prediction array, and how many such arrays
  there are.

Every figure derived here has to appear in the card. The expectation is never
written as a literal in this file, because a literal is a second copy of the
figure and a second copy is what goes stale.

What this does not do, stated so it is not discovered later:

- It reads T-all. The card's table is T-all and the T-cov figures live in
  `tables.md`, which this program does not read.
- It cannot check a figure no record carries. There are none in the card,
  and the one that was there, a count of prediction arrays, is now derived.
- Passing says the card agrees with the record. Whether the record is right
  about the world is the protocol's question and not this program's.
"""
import io, json, os, pathlib, re, sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
CARD = HERE.parent / 'README.md'
# How the card states the two sided p of the paired difference. It is the floor
# of the bootstrap, 2 / 2001, so it is stated as what was observed and not as
# a p value small enough to quote: no draw of 2,000 fell at or below zero.
PAIRED_P = 'and no draw of 2,000 fell at or below zero'


def flat(text):
 """Whitespace normalized, so a figure broken across a line still reads."""
 return re.sub(r'\s+', ' ', text)


def before_changelog(text):
 """The body, which is everything above the changelog.

 A correction has to be nameable where it is recorded. A prohibition on a
 superseded figure that covered the whole file would flag the very line that
 says what the figure used to be.
 """
 marker = '## Changelog'
 return text[:text.index(marker)] if marker in text else text


def changelog(text):
 marker = '## Changelog'
 return text[text.index(marker):] if marker in text else ''


def correlation(a, b, flatten):
 """`fast_pearson`, with the flatten under a switch so both forms can be run.

 The body is the function of `evaluate.py` and the float64 accumulation is
 deliberate there, so it is kept here. Without the flatten a column of shape
 (n,1) against a vector of shape (n,) broadcasts to an n by n outer difference
 and the result comes back near zero while raising nothing.
 """
 a = np.asarray(a, float)
 b = np.asarray(b, float)
 if flatten:
  a = a.ravel()
  b = b.ravel()
 a = a - a.mean()
 b = b - b.mean()
 d = np.sqrt(float((a * a).sum()) * float((b * b).sum()))
 return float((a * b).sum() / d) if d > 0 else float('nan')


def permutation_check():
 """Plant a falsification in a COPY of the card and require each to be caught.

 WHAT THIS DOES NOT CLAIM. Reordering two COMPLETE markdown rows is not
 caught, and is not a falsification: a row carries its own label, so swapping
 two whole rows changes the visual order of the table and not what it says
 about either construct. The falsification is a figure moved while its label
 stays, and that is what is planted here.

 NOTHING IS WRITTEN TO DISK. Writing the altered card over the versioned
 README.md and restoring it afterwards leaves the card adulterated if the
 process is killed between the two, so the cases run against
 main(card_text=...) in memory.

 AND THE CASES ARE DERIVED from metrics.json, not written here. A case written
 by hand names a figure the card may no longer state, and then it tests
 nothing. A case that cannot find its line is reported as a failure and not
 skipped.
 """
 record = json.loads((HERE / 'metrics.json').read_text())
 by_key = dict((one['key'], one) for one in record['records'])
 reading = json.loads((HERE / 'prefixed-reading.json').read_text())

 def released_row(construct):
  found = reading['released'][construct]
  kept = by_key['%s|%s|%s' % (reading['rule'], found['blocks'], construct)]
  coverage = kept['coverage']['T-all']
  return ('| %s | `%s` | %.4f | [%.4f, %.4f] |'
          % (construct, found['blocks'], coverage['pearson'],
             coverage['interval']['pearson']['low'],
             coverage['interval']['pearson']['high']),
          '%.4f' % coverage['pearson'],
          '[%.4f, %.4f]' % (coverage['interval']['pearson']['low'],
                            coverage['interval']['pearson']['high']))

 rows = dict((one, released_row(one))
             for one in ('accuracy', 'fluency', 'prosody'))
 exposure = reading['exposure']['accuracy']
 paired_line = ('| difference, paired | **%+.4f [%+.4f, %+.4f]**, %s |'
                % (exposure['difference'], exposure['low'],
                   exposure['high'], PAIRED_P))
 cases = [
  ('fluency and prosody figures exchanged, labels in place',
   [(rows['fluency'][0],
     rows['fluency'][0].replace(rows['fluency'][1], rows['prosody'][1])
                       .replace(rows['fluency'][2], rows['prosody'][2])),
    (rows['prosody'][0],
     rows['prosody'][0].replace(rows['prosody'][1], rows['fluency'][1])
                       .replace(rows['prosody'][2], rows['fluency'][2]))]),
  ("accuracy given prosody's interval",
   [(rows['accuracy'][0],
     rows['accuracy'][0].replace(rows['accuracy'][2], rows['prosody'][2]))]),
  ('the two arms of the exposure exchanged',
   [('| `%s`, the released set | %.4f |'
     % (exposure['with_exposed'], exposure['with_pearson']),
     '| `%s`, the released set | %.4f |'
     % (exposure['with_exposed'], exposure['without_pearson'])),
    ('| `%s`, the same set without the exposed blocks | %.4f |'
     % (exposure['without_exposed'], exposure['without_pearson']),
     '| `%s`, the same set without the exposed blocks | %.4f |'
     % (exposure['without_exposed'], exposure['with_pearson']))]),
  ('the paired difference given the lower end of its own interval',
   [(paired_line,
     '| difference, paired | **%+.4f [%+.4f, %+.4f]**, %s |'
     % (exposure['low'], exposure['low'], exposure['high'], PAIRED_P))]),
  ('the ends of the paired interval exchanged',
   [(paired_line,
     '| difference, paired | **%+.4f [%+.4f, %+.4f]**, %s |'
     % (exposure['difference'], exposure['high'], exposure['low'],
        PAIRED_P))]),
  ('the whole paired row replaced by one claiming no draw crossed zero',
   [(paired_line,
     '| difference, paired | **%+.4f [%+.4f, %+.4f]**, and every draw of '
     '2,000 is above zero |'
     % (exposure['difference'], exposure['low'], exposure['high']))]),
 ]
 original = CARD.read_text()
 missed = []
 for label, pairs in cases:
  text = original
  for old_line, new_line in pairs:
   if text.count(old_line) != 1:
    missed.append('%s: the card holds %d copies of %r, so this case tests '
                  'nothing' % (label, text.count(old_line), old_line))
    text = None
    break
   text = text.replace(old_line, new_line)
  if text is None:
   continue
  if main(card_text=text, quiet=True) == 0:
   missed.append('NOT CAUGHT: %s' % label)
 if missed:
  raise SystemExit('the permutation check failed:\n  '
                   + '\n  '.join(missed))
 return len(cases)


def self_check():
 """The two forms have to disagree where the defect bites, or the check is empty.

 A program that compared the flattened form with itself would report bitwise
 agreement on any input at all, which is the shape of a check that cannot fail.
 """
 rng = np.random.default_rng(0)
 y = rng.standard_normal(500)
 x = y * 0.9 + rng.standard_normal(500) * 0.1
 real = correlation(x, y, True)
 if not real > 0.9:
  raise AssertionError('the planted pair correlates at %.4f and it was built to '
                       'correlate above 0.9' % real)
 column = x.reshape(-1, 1)
 broken = correlation(column, y, False)
 if abs(broken) > 1e-3:
  raise AssertionError('an unflattened column against a vector returned %.6f, and '
                       'the defect this checks for returns a value near zero' % broken)
 fixed = correlation(column, y, True)
 if fixed.hex() != real.hex():
  raise AssertionError('the flatten changed the value of a one dimensional input')
 count = permutation_check()
 print('permutation check ok: %d falsification(s) planted in a copy of the '
       'card, each caught. Reordering two complete rows is not caught and is '
       'not a falsification, since a row carries its own label' % count)
 print('self-check ok: a column against a vector reads %.6f unflattened and %.4f '
       'flattened, and the flatten is the identity on a vector' % (broken, real))


def main(card_text=None, quiet=False):
 divergences = []

 def claim(value, where, what):
  """A derived figure has to be in the card, as the card would print it."""
  if value not in flat(where):
   divergences.append('%s: the card does not carry %r' % (what, value))

 def row(cells, where, what):
  """A whole table ROW, so a figure cannot be read without its label.

  claim() above asks only whether a number appears somewhere in the card, so
  swapping fluency's and prosody's rows, or moving a block set from one
  construct to another, passes it with no divergence. A row carries the
  construct, the block set, the figure and the interval together, in order.
  """
  wanted = flat('| %s |' % ' | '.join(cells))
  if wanted not in flat(where):
   divergences.append('%s: the card does not carry the row %r'
                      % (what, wanted))

 card = CARD.read_text() if card_text is None else card_text
 body = before_changelog(card)
 tail = changelog(card)

 record = json.loads((HERE / 'metrics.json').read_text())
 run = record['run']
 records = record['records']
 if run['schema_version'] != 'x4-test-evaluation-v1':
  raise SystemExit('this program reads x4-test-evaluation-v1 and the record says %r'
                   % run['schema_version'])

 held = np.load(HERE / 'predictions.npz')
 targets = held['targets']
 keys = {r['key'] for r in records}
 predictions = [n for n in held.files if n in keys]
 if len(predictions) != len(records):
  divergences.append('the record holds %d results and the archive holds %d arrays '
                     'named by one of their keys' % (len(records), len(predictions)))

 # The construct of each target column, derived. Nothing in the record says it.
 # The right column lands within the float32 round trip, about 5e-9, and the
 # next best column is off by between 0.009 and 0.09 depending on the
 # construct, so the two are separated by six orders of magnitude or more and
 # the margin is required rather than hoped for.
 column_of = {}
 margins = []
 for construct in sorted({r['construct'] for r in records}):
  mine = [r for r in records if r['construct'] == construct]
  per_column = [max(abs(correlation(held[r['key']], targets[:, j], True)
                        - r['coverage']['T-all']['pearson']) for r in mine)
                for j in range(targets.shape[1])]
  ranked = sorted(range(targets.shape[1]), key=lambda j: per_column[j])
  best, second = ranked[0], ranked[1]
  if per_column[best] > 1e-6:
   raise SystemExit('no target column reproduces %s: the closest is column %d, off '
                    'by %.3e, and the mapping has to be exactly one column or no '
                    'figure below means anything'
                    % (construct, best, per_column[best]))
  if per_column[second] < per_column[best] * 1000:
   raise SystemExit('%s is reproduced by column %d to %.3e and by column %d to '
                    '%.3e, which is not a decided mapping'
                    % (construct, best, per_column[best], second, per_column[second]))
  column_of[construct] = best
  margins.append((construct, per_column[best], per_column[second]))
 if len(set(column_of.values())) != len(column_of):
  raise SystemExit('two constructs were derived to the same column, %r' % column_of)

 # Every stored correlation, recomputed. The card's ranking is of the stored
 # values, so the stored values are what the figures below are derived from and
 # the recomputation is what says they can be trusted.
 worst = 0.0
 for r in records:
  value = correlation(held[r['key']], targets[:, column_of[r['construct']]], True)
  worst = max(worst, abs(value - r['coverage']['T-all']['pearson']))
 if worst >= 1e-7:
  divergences.append('a stored T-all correlation and its recomputation differ by '
                     '%.3e, which is more than the float32 round trip explains, and '
                     'nothing below can be trusted while that is true' % worst)
 stored = {r['key']: r['coverage']['T-all']['pearson'] for r in records}

 standing = body

 # THE RELEASED READING AND THE EXPOSURE, from prefixed-reading.json. Every
 # figure of the card's results comes from that record, which is written by a
 # program that derives the rule and the block set from the stored keys, so no
 # figure here is a maximum over arms.
 reading = HERE / 'prefixed-reading.json'
 if not reading.exists():
  divergences.append('%s is missing, so the card\'s results section cannot '
                     'be checked' % reading)
 else:
  with io.open(str(reading), encoding='utf-8') as handle:
   found = json.load(handle)
  if found.get('rule') != 'S1|spearman':
   divergences.append('the released reading is under %r and the card says S1 '
                      'with the spearman rule' % found.get('rule'))
  for construct in ('accuracy', 'fluency', 'prosody'):
   cell = found['released'][construct]
   claim('%.4f' % cell['pearson'], body,
         '%s, the released head on T-all' % construct)
   claim('%.4f' % cell['low'], body,
         '%s, the low end of the released interval' % construct)
   claim('%.4f' % cell['high'], body,
         '%s, the high end of the released interval' % construct)
   claim(cell['blocks'], body, '%s, the released block set' % construct)
   row([construct, '`%s`' % cell['blocks'], '%.4f' % cell['pearson'],
        '[%.4f, %.4f]' % (cell['low'], cell['high'])], body,
       '%s, the released row' % construct)
   # The released figure has to be the one the archive holds for that exact
   # rule and block set, so a wrong released set cannot pass by agreeing
   # with itself.
   key = 'S1|spearman|%s|%s' % (cell['blocks'], construct)
   matching = [r for r in records if r['key'] == key]
   if len(matching) != 1:
    divergences.append('%s matches %d archive record(s), so the released '
                       'reading does not name a stored arm'
                       % (key, len(matching)))
   elif abs(stored[key] - cell['pearson']) > 1e-6:
    divergences.append('%s is %.6f in the archive and %.6f in the released '
                       'reading' % (key, stored[key], cell['pearson']))

  # The exposure. Only accuracy has one, because the released fluency and
  # prosody sets hold no exposed block, and THAT is checked rather than
  # assumed: a released set that gained one would make the card's sentence
  # false and has to be reported.
  exposed = set(run['exposed_blocks'])
  for construct in ('fluency', 'prosody'):
   blocks = set(found['released'][construct]['blocks'].split('+'))
   if blocks & exposed:
    divergences.append('the released %s set now holds the exposed block(s) '
                       '%r, and the card says fluency and prosody hold none'
                       % (construct, sorted(blocks & exposed)))
   if 'difference' in found['exposure'].get(construct, {}):
    divergences.append('%s now has an exposure comparison and the card says '
                       'there is none to make' % construct)
  gap = found['exposure'].get('accuracy', {})
  if 'difference' not in gap:
   divergences.append('accuracy has no exposure comparison and the card '
                      'reports one')
  else:
   if not set(gap['with_exposed'].split('+')) & exposed:
    divergences.append('the arm with the exposed blocks, %r, holds none of '
                       '%r' % (gap['with_exposed'], sorted(exposed)))
   if set(gap['without_exposed'].split('+')) & exposed:
    divergences.append('the arm without the exposed blocks, %r, still holds '
                       'one' % gap['without_exposed'])
   claim('%.4f' % gap['with_pearson'], body,
         'accuracy with the exposed blocks')
   claim('%.4f' % gap['without_pearson'], body,
         'accuracy without the exposed blocks')
   claim(gap['without_exposed'], body,
         'the block set of the arm without the exposed blocks')
   claim(gap['rule'], body, 'the rule both arms of the comparison use')
   row(['`%s`, the released set' % gap['with_exposed'],
        '%.4f' % gap['with_pearson']], body,
       'the exposure row with the exposed blocks')
   row(['`%s`, the same set without the exposed blocks'
        % gap['without_exposed'], '%.4f' % gap['without_pearson']], body,
       'the exposure row without the exposed blocks')
   # The difference from the record, never the difference of the two rounded
   # values of the card's own table.
   derived = '%+.4f' % gap['difference']
   rounded = '%+.4f' % (round(gap['with_pearson'], 4)
                        - round(gap['without_pearson'], 4))
   claim(derived, body, 'the paired difference')
   if rounded != derived and rounded in flat(body):
    divergences.append('the card carries %s, which is the difference between '
                       'the two rounded values of its own table, and the '
                       'record gives %s' % (rounded, derived))
   # THE WHOLE ROW, not the three figures separately. Asking for each figure
   # on its own passed a row with the interval ends exchanged, since both
   # ends are present either way, and passed a row whose claim about the p
   # had been replaced with a different claim, since the figures were intact.
   # The row is built from the record, ends in order, with the sentence the
   # card uses for the p.
   paired = ('| difference, paired | **%+.4f [%+.4f, %+.4f]**, %s |'
             % (gap['difference'], gap['low'], gap['high'], PAIRED_P))
   if flat(paired) not in flat(body):
    divergences.append('the card does not carry the paired row as the record '
                       'gives it, %r' % paired)
   # And the p is the floor of the bootstrap, so a card that quotes it as a
   # p value is quoting a bound as a measurement.
   floor = 2.0 / (run['resamples'] + 1)
   if abs(gap['p'] - floor) < 1e-12 and 'p = ' in flat(body):
    divergences.append('the paired p is the floor of the bootstrap, %.6f = 2 '
                       'over %d, and the card states a p value, which quotes '
                       'a bound as a measurement' % (floor, run['resamples'] + 1))
   if gap['draws_usable'] != run['resamples']:
    divergences.append('the paired interval used %d draws and the run '
                       'declares %d' % (gap['draws_usable'],
                                        run['resamples']))

  # NO MAXIMUM OVER ARMS MAY APPEAR IN THE CARD. The card states that nothing
  # in its tables is a maximum, so every per construct maximum over block sets
  # and selection rules, read on T-all, is recomputed and REFUSED wherever it
  # appears.
  for construct in ('accuracy', 'fluency', 'prosody'):
   for with_exposed in (False, True):
    pool = [r for r in records if r['construct'] == construct
            and bool(set(r['blocks']) & exposed) == with_exposed]
    if not pool:
     continue
    top = max(pool, key=lambda r: stored[r['key']])
    peak = '%.4f' % stored[top['key']]
    if peak in flat(body):
     divergences.append('the card carries %s, which is the best %s the '
                        'exposed blocks over %d arms on T-all, so it is a '
                        'maximum read on the reserved partition and the card '
                        'says it holds none'
                        % (peak, 'with' if with_exposed else 'without',
                           len(pool)))

 # The coverage, the resamples and the seed.
 for name, value in sorted(run['coverage'].items()):
  claim('%s %d' % (name, value), body, 'the coverage of %s' % name)
 claim(str(run['resamples']), body, 'the resample count')
 claim(str(run['seed']), body, 'the seed')

 # The two forms of fast_pearson on every prediction array. The claim the card
 # makes is that they agree bitwise, and the count of arrays it agrees over.
 disagreeing = []
 for name in predictions:
  array = held[name]
  if array.ndim != 1:
   disagreeing.append('%s has shape %r' % (name, array.shape))
   continue
  construct = name.rsplit('|', 1)[-1]
  y = targets[:, column_of[construct]]
  if correlation(array, y, False).hex() != correlation(array, y, True).hex():
   disagreeing.append(name)
 if disagreeing:
  divergences.append('the two forms of fast_pearson disagree on %d array(s), first '
                     '%s' % (len(disagreeing), disagreeing[0]))
 claim('%d prediction arrays' % len(predictions), tail,
       'the number of prediction arrays the changelog agrees over')
 # What the file holds besides them: every array except the recording
 # identifiers, which is the count a document must not call predictions.
 not_predictions = [n for n in held.files if n not in keys]
 stale = '%d prediction arrays' % (len(held.files) - 1)
 if len(not_predictions) > 1 and stale in flat(before_changelog(card) + tail):
  divergences.append('a document still calls %d the number of prediction arrays, '
                     'and that is every array of the file except %r, of which %d '
                     'are not predictions'
                     % (len(held.files) - 1, 'recording_ids', len(not_predictions) - 1))


 if quiet:
  return 1 if divergences else 0
 for line in divergences:
  print('  ' + line)
 for construct, mine, other in margins:
  print('  %s reads column %d to %.3e, and the next column to %.3e'
        % (construct, column_of[construct], mine, other))
 print('every stored T-all correlation recomputes to within %.3e, which is the '
       'float32 the archive stores against the float64 the evaluation computed'
       % worst)
 print('%d divergence(s) over %d results, %d prediction arrays and %d derived '
       'construct column(s)'
       % (len(divergences), len(records), len(predictions), len(column_of)))
 return 1 if divergences else 0


if __name__ == '__main__':
 self_check()
 raise SystemExit(main())
