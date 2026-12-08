#!/usr/bin/env python3
"""Check every figure of this directory's note against the reading it came from.

 python3 check_figures.py

Each figure is recomputed from segment_evaluation.json and is also required to
appear verbatim in DEVELOPMENT-NOTE.md, and the last block attributes a figure to
the wrong method on purpose, so a run that reports no divergence has shown that
it can report one.
"""
import io, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
d = json.load(open(os.path.join(HERE, 'segment_evaluation.json')))
note = io.open(os.path.join(HERE, 'DEVELOPMENT-NOTE.md'), encoding='utf-8').read()
# ANY NUMBER OF WHOLE DIGITS, not one. The first form of this pattern read
# \d\.\d{4}, a single digit before the point, so every figure of two whole
# digits escaped the sweep entirely: 56.8785 and 107.1234 did not match, and a
# plant in a label mean of 56.8786 passed while the same plant in a figure
# below ten was caught.
#
# The lookbehind blocks a letter and a slash as well as a digit and a point,
# because without that the first widened form read '43922.2022' out of the
# middle of doi:10.1109/ICASSP43922.2022.9746743 and refused the card for a
# figure that is part of a DOI.
FOUR_DECIMALS = r'(?<![\w./])\d+\.\d{4}(?![\d])'

bad = []
def claim(text, value, fmt='%.4f'):
 if text != fmt % value:
  bad.append('%r should be %r' % (text, fmt % value))
 if text not in note:
  bad.append('%r is not in the note' % text)

m = d['methods']
for name, pl, wl in (('P0', '0.3129', '0.2852'), ('P1', '0.4015', '0.3814')):
 claim(pl, m[name]['phone_level']['pearson'])
 claim(wl, m[name]['word_level']['pearson'])
 for side, key in (('low', 'low'), ('high', 'high')):
  claim({'P0': {'low': '0.2022', 'high': '0.3822'},
         'P1': {'low': '0.3176', 'high': '0.4465'}}[name][key],
        m[name]['phone_level']['interval']['pearson'][key])
claim('0.2163', m['P1']['phone_level']['mean_squared_error'])
claim('0.1001', m['P1']['phone_level']['interval']['mean_squared_error']['low'])
claim('0.3514', m['P1']['phone_level']['interval']['mean_squared_error']['high'])
claim('0.3712', m['P1']['fit_set_out_of_fold']['pearson'])
claim('0.1276', m['P1']['fit_set_out_of_fold']['mean_squared_error'])
claim('0.0885', m['P1']['phone_level']['pearson'] - m['P0']['phone_level']['pearson'])
claim('0.0962', m['P1']['word_level']['pearson'] - m['P0']['word_level']['pearson'])
for text, value in (('9,925', d['phones_with_a_label']), ('9,261', d['phones']),
                    ('664', d['phones_with_a_label_and_no_score']),
                    ('34,258', d['fit_phones']), ('3,220', m['P0']['word_level']['words']),
                    ('25 speakers', d['speakers']), ('108 columns', m['P1']['columns'])):
 want = text.split()[0]
 if want.replace(',', '') != str(value):
  bad.append('%s should be %s' % (text, value))
 if text not in note:
  bad.append('%r is not in the note' % text)
if d['penalty'] != 0.001:
 bad.append('the penalty is %r' % d['penalty'])
table = [r['out_of_fold_mean_squared_error'] for r in sorted(d['penalty_table'], key=lambda r: r['alpha'])]
if table != sorted(table):
 bad.append('the out-of-fold error does not rise monotonically with the penalty')
claim('0.1471', max(table))
for cls, n, p0, p1 in (('nasals', 1089, '+0.6508', '+0.6554'),
                       ('vowels', 3308, '+0.2148', '+0.2895'),
                       ('affricates', 72, '+0.2382', '+0.2297')):
 c = d['by_phone_class'][cls]
 if c['phones'] != n:
  bad.append('%s has %d phones not %d' % (cls, c['phones'], n))
 claim(p0, c['P0_pearson'], '%+.4f')
 claim(p1, c['P1_pearson'], '%+.4f')
if d['partition'] != 'development':
 bad.append('the partition is %r' % d['partition'])

# THE SWEEP. The block above checks the figures somebody thought to list, and
# a figure planted in the note passed all of it: four of four plants did. So
# this derives the whole SET of four-decimal figures the record can produce
# and refuses any figure of the note outside it. Nobody adds the figure they
# got wrong to a list of figures to check.
def derivable():
 out = {}

 def note_value(value, name):
  try:
   out.setdefault('%.4f' % float(value), []).append(name)
  except (TypeError, ValueError):
   pass

 def walk(obj, path):
  if isinstance(obj, bool):
   return
  if isinstance(obj, (int, float)):
   note_value(obj, path)
  elif isinstance(obj, dict):
   for key, value in obj.items():
    walk(value, '%s.%s' % (path, key))
  elif isinstance(obj, list):
   for index, value in enumerate(obj):
    walk(value, '%s[%d]' % (path, index))

 walk(d, 'development')
 # THE TWO-TOKEN COUNTS, from the record the counter writes. The card stated
 # 3,175 and the breakdown with no source, and the only place that held them
 # was a pair of literals inside the test directory's checker.
 two_token_path = os.path.join(HERE, 'two-token-phones.json')
 if not os.path.exists(two_token_path):
  bad.append('two-token-phones.json is not in this directory and the card '
             'states 3,175 of 46,694 and a breakdown, so those figures would '
             'have no source. Run count_two_token.py --scores.')
 else:
  walk(json.load(open(two_token_path)), 'two_token')
 # The differences the note names: one method over the other at each level,
 # and the move between P0 and P1 within a phone class, stated as a gain
 # where P1 gains and as a loss where it does not.
 for level in ('phone_level', 'word_level'):
  for stat in ('pearson', 'spearman', 'mse'):
   try:
    left = d['marginal']['P0'][level][stat]
    right = d['marginal']['P1'][level][stat]
   except (KeyError, TypeError):
    continue
   note_value(right - left, 'development.%s.%s gain' % (level, stat))
   note_value(abs(right - left), 'development.%s.%s move' % (level, stat))
 for cls, cell in sorted(d.get('by_phone_class', {}).items()):
  try:
   gain = cell['P1_pearson'] - cell['P0_pearson']
  except (KeyError, TypeError):
   continue
  note_value(gain, 'development.%s gain of P1 over P0' % cls)
  note_value(abs(gain), 'development.%s size of the move' % cls)
 return out


def false_pass_rate(known, draws=4000, seed=15):
 """How often a figure that means nothing would pass the sweep.

 A derivable set that covers much of what a four-decimal figure could be is
 not a check, and the only way to know is to measure it rather than to look
 at the list and judge.
 """
 import random
 rng = random.Random(seed)
 passed = 0
 for _ in range(draws):
  made = '%.4f' % (rng.randint(0, 19999) / 10000.0)
  if made in known:
   passed += 1
 return passed / draws


# FIGURES OF A RUN THAT WAS WITHDRAWN. The note quotes them inside a dated
# correction, saying what they were and why they went. No record of this
# directory holds them, and no record should: the run that produced them was
# discarded. Naming each one here is what keeps the sweep from either
# refusing a legitimate quotation or going quiet about a figure with no
# source, and the checker requires the note to still carry each.
WITHDRAWN = {
    '0.2760': 'P0 at the phone level over the pooled 2,500 utterances, from '
              'the reading that put the development utterances inside the fit',
    '0.3754': 'P1 at the phone level over the same pooled reading',
}

known = derivable()
loose = false_pass_rate(known)
if loose > 0.05:
 bad.append('%d derivable value(s) cover enough of the space that %.1f per '
            'cent of meaningless figures would pass the sweep, so it is not '
            'a check' % (len(known), 100 * loose))
import re
for figure in sorted(set(re.findall(FOUR_DECIMALS, note))):
 if figure in known or figure in WITHDRAWN:
  continue
 where = note.find(figure)
 bad.append('DEVELOPMENT-NOTE.md states %s, which the record cannot produce, '
            'in: %s' % (figure,
                        ' '.join(note[max(0, where - 90):where + 40].split())))
for figure, why in sorted(WITHDRAWN.items()):
 if figure not in note:
  bad.append('WITHDRAWN names %s as %s and the note does not state it, so '
             'either the correction went or this entry is stale'
             % (figure, why))
print('sweep: %d derivable value(s) and %d withdrawn, and %.2f per cent of '
      'meaningless figures would pass'
      % (len(known), len(WITHDRAWN), 100 * loose))

# THE TWO-TOKEN COUNTS, REQUIRED IN THE CARD. They are whole numbers and one
# decimal, which the four-decimal sweep does not see: a plant of 3,176 in the
# record passed both checkers of this module before this block existed.
CARD = os.path.join(os.path.dirname(os.path.dirname(HERE)), 'README.md')
card = io.open(CARD, encoding='utf-8').read()
tt_path = os.path.join(HERE, 'two-token-phones.json')
if os.path.exists(tt_path):
 tt = json.load(open(tt_path))
 wanted = [
     ('{:,}'.format(tt['phones_mapping_to_two_tokens']),
      'the phones mapping to two tokens'),
     ('{:,}'.format(tt['canonical_phones']), 'the canonical phones'),
     ('%.1f per cent' % (100.0 * tt['share_mapping_to_two_tokens']),
      'the share of them'),
 ]
 # THE SHARE IN THE FORM THE CARD WRITES IT, which is one decimal. The
 # four-decimal form was required here as well, and a card that states the
 # share once, rounded, was refused for not stating it twice. Whichever form
 # the card uses has to be the one this record derives, so both are derived
 # and one of them has to be there.
 forms = ['%.1f per cent' % (100.0 * tt['share_mapping_to_two_tokens']),
          '%.4f per cent' % (100.0 * tt['share_mapping_to_two_tokens'])]
 if not any(one in ' '.join(card.split()) for one in forms):
  bad.append('two-token-phones.json gives the share as %s and README.md '
             'states neither form' % ' or '.join(repr(one) for one in forms))
 for phone, count in sorted(tt['by_phone'].items()):
  wanted.append(('%s %s' % (phone, '{:,}'.format(count)),
                 'the %s count of the breakdown' % phone))
 for text, name in wanted:
  flat = ' '.join(card.split())
  if text not in flat:
   bad.append('two-token-phones.json gives %s as %r and README.md does not '
              'state it' % (name, text))

probe = list(bad)
claim('0.4015', m['P0']['phone_level']['pearson'])
if len(bad) == len(probe):
 bad.append('the checker did not catch a figure attributed to the wrong method')
else:
 bad = probe
print('divergences: %d' % len(bad))
for b in bad:
 print(' -', b)
sys.exit(1 if bad else 0)
