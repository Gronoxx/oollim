#!/usr/bin/env python3
"""Check every figure of this directory's note against the reading it came from.

 python3 check_figures.py

Each figure is recomputed from segment_evaluation.json and is also required to
appear verbatim in TEST-NOTE.md. The figures this note quotes from the
development partition are checked against that partition's own record, because a
comparison table is wrong in two ways and only one of them is in this directory.

The last block attributes a figure to the wrong method on purpose, so a run that
reports no divergence has shown that it can report one.

Written 5 December 2026. Until then the development directory had a checker and
this one did not, which meant the figures a pull request would carry were the
unverified ones and the secondary figures were the verified ones.
"""
import random
import io, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
d = json.load(open(os.path.join(HERE, 'segment_evaluation.json')))
dev = json.load(open(os.path.join(
    os.path.dirname(HERE), 'development-2026-12-04', 'segment_evaluation.json')))
note = io.open(os.path.join(HERE, 'TEST-NOTE.md'), encoding='utf-8').read()
CARD = os.path.join(os.path.dirname(os.path.dirname(HERE)), 'README.md')
card = io.open(CARD, encoding='utf-8').read()
bad = []

# FIGURES THE CARD STATES THAT COME FROM SOMEWHERE OTHER THAN THE TWO RECORDS.
# The sweep below refuses every four-decimal figure of the card it cannot
# derive, so anything legitimately from elsewhere has to be named here with
# its source. Keep this list short: every entry is a figure no record backs.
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
# A DOI IS NOT A FIGURE. doi:10.1109/ICASSP43922.2022.9746743 held a match
# for 10.1109, because the look-behind blocks a word character, a dot and a
# slash and not a colon, and the sweep reported the card as stating a figure
# no record produces. A prefix of doi: and a following slash are both
# excluded, so a DOI cannot be read as a quantity either way.
FOUR_DECIMALS = r'(?<!doi:)(?<![\w./])\d+\.\d{4}(?![\d/])'

ELSEWHERE = {
 # NOT THE PARTITION'S OWN FIGURES. A phone mean of 1.8749 and a word mean of
 # 9.3211 are of two different partitions, and a correction that quotes them
 # describes a document a reader does not have,
 # so the correction told a reader about a mistake in a document they do not
 # have, and the section now states what is true and why: a phone mean and a
 # word mean are over different rows and a squared difference between them is
 # not a quantity. With the quotation gone, the two entries guarded nothing,
 # and this checker says so, which is how they were found.
}


def derivable():
 """Every four-decimal figure the two records can produce, with its name.

 A figure of the card rounded one step away from the record reads as a
 figure, and a list of figures to check does not catch it, because the list
 holds the figures somebody thought of. So this derives the whole SET the
 records can make and refuses any figure of the card outside it.
 """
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

 walk(d, 'test')
 walk(dev, 'development')
 # THE GAIN WITHIN A PHONE CLASS, which the note states for the class that
 # gains most and the class that gains least. Six classes at two readings is
 # six differences, not every pair, so the set stays small enough that the
 # measured false-pass rate below is unaffected.
 for part, record in (('test', d), ('development', dev)):
  for cls, cell in sorted(record.get('by_phone_class', {}).items()):
   try:
    gain = cell['P1_pearson'] - cell['P0_pearson']
    note_value(gain, '%s.%s gain of P1 over P0' % (part, cls))
    # A class where P1 loses is stated as a loss, so the magnitude is the
    # figure the note carries and the signed difference is not.
    note_value(abs(gain), '%s.%s size of the move between P0 and P1'
               % (part, cls))
   except (KeyError, TypeError):
    pass
 # The differences the documents name: the gain of one method over the other,
 # the gap between their intervals, and the shortfall from development to
 # test. Not every pairwise difference, which with this many numbers would
 # cover almost any four decimals and let 0.0557 through.
 for part, record in (('test', d), ('development', dev)):
  for level in ('phone_level', 'word_level'):
   for stat in ('pearson', 'spearman'):
    try:
     high = record['methods']['P1'][level][stat]
     low = record['methods']['P0'][level][stat]
    except (KeyError, TypeError):
     continue
    note_value(high - low, '%s %s %s, P1 minus P0' % (part, level, stat))
    try:
     note_value(record['methods']['P1'][level]['interval'][stat]['low']
                - record['methods']['P0'][level]['interval'][stat]['high'],
                '%s %s %s, the gap between the intervals' % (part, level, stat))
    except (KeyError, TypeError):
     pass
 for level in ('phone_level', 'word_level'):
  for method in ('P0', 'P1'):
   for stat in ('pearson', 'spearman'):
    try:
     note_value(dev['methods'][method][level][stat]
                - d['methods'][method][level][stat],
                '%s %s %s, development minus test' % (method, level, stat))
    except (KeyError, TypeError):
     pass
 # THE SHARE OF LABELLED PHONES THAT CARRY A SCORE, as a percentage, which
 # both documents state to four decimals. The records hold the two counts and
 # nothing holds the share.
 try:
  labelled = d['phones_with_a_label']
  unscored = d['phones_with_a_label_and_no_score']
  note_value(100.0 * (labelled - unscored) / labelled,
             'the labelled phones that carry a score, per cent')
  note_value(100.0 * unscored / labelled,
             'the labelled phones with no score, per cent')
 except (KeyError, TypeError, ZeroDivisionError):
  pass

 # THE IN-SAMPLE READING AGAINST THIS ONE. The card states the difference
 # between the ridge read out of fold on the phones it was fitted on and the
 # same ridge read here, which is the figure that says whether it carries a
 # fit to its own speakers. Derived, because a difference written by hand is
 # a difference nothing checks.
 for method in ('P0', 'P1'):
  try:
   here = d['methods'][method]['phone_level']['pearson']
   fitted = d['methods'][method]['fit_set_out_of_fold']['pearson']
  except (KeyError, TypeError):
   continue
  note_value(fitted - here,
             '%s, the fit set out of fold minus this partition' % method)
  note_value(abs(fitted - here),
             '%s, the size of that difference' % method)

 # THE TWO-TOKEN SHARE, from the record beside the development note rather
 # than from two literals here. The literals were 3175 and 46694, which is a
 # figure checking itself: this checker produced the number the card states
 # and then agreed with it.
 two_token = os.path.join(os.path.dirname(HERE), 'development-2026-12-04',
                          'two-token-phones.json')
 if not os.path.exists(two_token):
  bad.append('two-token-phones.json is not beside the development note, and '
             'the card states 3,175 of 46,694 and a breakdown, so the share '
             'would have no source. Run count_two_token.py --scores.')
 else:
  walk(json.load(open(two_token)), 'two_token')
  counted = json.load(open(two_token))
  note_value(100.0 * counted['share_mapping_to_two_tokens'],
             'the two-token diphthong share of the training phones')
 return out


def false_pass_rate(known, draws=4000, seed=7):
 """How often a figure that means nothing would pass the sweep.

 A sweep whose derivable set covers much of what a figure could be is not a
 check, and the only way to know is to measure. In X7 the same design read a
 table with one row per recording and the set covered 75 per cent of
 everything a figure in [0, 1) could be, so it passed its own planted figure.
 The records here hold summaries and nothing per item, which is why this is
 low, and this measures it rather than trusting that it stays true.
 """
 rng = random.Random(seed)
 return sum(1 for _ in range(draws)
            if '%.4f' % rng.random() in known) / float(draws)


def sweep():
 """Refuse every four-decimal figure of the card no record can produce."""
 known = derivable()
 loose = false_pass_rate(known)
 if loose > 0.05:
  bad.append('%d derivable value(s) cover enough of the space that %.1f per '
             'cent of meaningless figures would pass the sweep, so it is not a '
             'check. A per-item table is being read as if it were a summary'
             % (len(known), 100 * loose))
 # THE NOTE IS SWEPT TOO. The first form of this read the card alone, and the
 # note holds most of the module's figures: a figure planted in it passed. The
 # card says this program recomputes every figure, so the set of documents it
 # reads has to be the set the claim covers.
 for name, text in (('README.md', card), ('TEST-NOTE.md', note)):
  for figure in sorted(set(re.findall(FOUR_DECIMALS, text))):
   if figure in known or figure in ELSEWHERE:
    continue
   where = text.find(figure)
   bad.append('%s states %s, which neither record can produce and '
              'which ELSEWHERE does not name a source for, in: %s'
              % (name, figure, ' '.join(text[max(0, where - 90):where + 40]
                                        .split())))
 # A FIGURE NAMED HERE HAS TO BE IN ONE OF THE DOCUMENTS THE SWEEP READS,
 # or this entry is stale and is quietly excusing a figure nobody states.
 # The first form of this looked in the card alone, and the two figures the
 # dated correction quotes are in the note.
 for figure, why in sorted(ELSEWHERE.items()):
  if figure not in card and figure not in note:
   bad.append('ELSEWHERE names %s as coming from %s and the card does not '
              'state it, so that entry is stale' % (figure, why))


def self_check_count():
 """How many properties evaluate_segments.py --self-check actually reports.

 The card stated five and the program reports ten, because cases were added
 to the program and the sentence was not. A count written in prose is a
 figure like any other and has to come from the thing it counts, so this runs
 the self-check and reads the number out of what it prints.
 """
 import subprocess
 where = os.path.join(os.path.dirname(os.path.dirname(HERE)),
                      'evaluate_segments.py')
 shown = subprocess.run([sys.executable, where, '--self-check'],
                        capture_output=True, text=True)
 if shown.returncode != 0:
  raise SystemExit('evaluate_segments.py --self-check fails, and the card '
                   'states how many properties it reports:\n%s'
                   % shown.stderr[-300:])
 found = re.search(r'self-check ok: (\d+) cases', shown.stdout)
 if not found:
  raise SystemExit('evaluate_segments.py --self-check printed no case count, '
                   'so the number the card states has no source. It printed '
                   '%r' % shown.stdout[-200:])
 return int(found.group(1))


def claim(text, value, fmt='%.4f'):
 if text != fmt % value:
  bad.append('%r should be %r' % (text, fmt % value))
 if text not in note:
  bad.append('%r is not in the note' % text)


def count(text, value):
 if text.split()[0].replace(',', '') != str(value):
  bad.append('%s should be %s' % (text, value))
 if text not in note:
  bad.append('%r is not in the note' % text)


m = d['methods']

# The reading, both methods and both levels, with their intervals.
for name, ph, pl, phi, wd, wl, whi in (
        ('P0', '0.2572', '0.2130', '0.2994', '0.2541', '0.2026', '0.3008'),
        ('P1', '0.3711', '0.3274', '0.4071', '0.3458', '0.2808', '0.4018')):
 claim(ph, m[name]['phone_level']['pearson'])
 claim(pl, m[name]['phone_level']['interval']['pearson']['low'])
 claim(phi, m[name]['phone_level']['interval']['pearson']['high'])
 claim(wd, m[name]['word_level']['pearson'])
 claim(wl, m[name]['word_level']['interval']['pearson']['low'])
 claim(whi, m[name]['word_level']['interval']['pearson']['high'])
claim('0.1120', m['P1']['phone_level']['mean_squared_error'])

# The gains, and the gap the note rests its claim of separation on.
claim('0.1140', m['P1']['phone_level']['pearson'] - m['P0']['phone_level']['pearson'])
claim('0.0917', m['P1']['word_level']['pearson'] - m['P0']['word_level']['pearson'])
claim('0.0280', m['P1']['phone_level']['interval']['pearson']['low']
      - m['P0']['phone_level']['interval']['pearson']['high'])
if not (m['P1']['phone_level']['interval']['pearson']['low']
        > m['P0']['phone_level']['interval']['pearson']['high']):
 bad.append('the note says the phone level intervals do not overlap and they do')

# The fit set about itself, which the note compares to the fourth decimal.
claim('0.3712', m['P1']['fit_set_out_of_fold']['pearson'])
claim('0.1276', m['P1']['fit_set_out_of_fold']['mean_squared_error'])

# What this note quotes from the development partition, checked against that
# partition's record and not against prose.
dm = dev['methods']
claim('0.3129', dm['P0']['phone_level']['pearson'])
claim('0.3822', dm['P0']['phone_level']['interval']['pearson']['high'])
claim('0.4015', dm['P1']['phone_level']['pearson'])
claim('0.3176', dm['P1']['phone_level']['interval']['pearson']['low'])
claim('0.0885', dm['P1']['phone_level']['pearson'] - dm['P0']['phone_level']['pearson'])
claim('-0.0558', m['P0']['phone_level']['pearson'] - dm['P0']['phone_level']['pearson'],
      '%+.4f')
claim('-0.0303', m['P1']['phone_level']['pearson'] - dm['P1']['phone_level']['pearson'],
      '%+.4f')
count('25 speakers', dev['speakers'])
if dev['partition'] != 'development':
 bad.append('the development record says partition %r' % dev['partition'])

# The counts, including the ones the note tabulates as not read.
for text, value in (('43,885', d['phones']), ('15,416', m['P1']['word_level']['words']),
                    ('34,258', d['fit_phones']), ('100 speakers', d['fit_speakers']),
                    ('125 speakers', d['speakers']), ('108 columns', m['P1']['columns']),
                    ('47,053', d['phones_with_a_label']),
                    ('3,167', d['phones_with_a_label_and_no_score']),
                    ('five folds', d['folds'] and 'five' or ''),
                    ('15,690', d['by_phone_class']['vowels']['phones'])):
 if text == 'five folds':
  if d['folds'] != 5:
   bad.append('the folds are %r not 5' % d['folds'])
  if text not in note:
   bad.append('%r is not in the note' % text)
  continue
 count(text, value)
if d['penalty'] != 0.001:
 bad.append('the penalty is %r' % d['penalty'])
if '0.001' not in note:
 bad.append("'0.001' is not in the note")
if d['phones_outside_the_fit_vocabulary'] != ['ER2']:
 bad.append('the phones outside the fit vocabulary are %r'
            % d['phones_outside_the_fit_vocabulary'])
if len(d['phones_outside_the_fit_vocabulary']) != 1:
 bad.append('the note tabulates one phone outside the fit vocabulary')
if d['phones_with_a_label'] - d['phones_with_a_label_and_no_score'] - 1 != d['phones']:
 bad.append('the table of what is not read does not add up to the phones read')

# The one-directional exclusion. Until 5 December 2026 none of these four were
# in the record, so the one paragraph saying the exclusion is not neutral was
# the one paragraph a checker had to skip.
x = d['is_the_exclusion_neutral']
claim('1.8232', x['excluded']['mean_label'])
claim('1.8786', x['read']['mean_label'])
claim('3.41', x['excluded']['share_at_the_lowest_label'], '%.2f')
claim('1.88', x['read']['share_at_the_lowest_label'], '%.2f')
claim('93.3', d['phones'] / d['phones_with_a_label'] * 100.0, '%.1f')
if not (x['excluded']['share_at_the_lowest_label']
        > x['read']['share_at_the_lowest_label']):
 bad.append('the note says the excluded phones hold proportionally more of the '
            'worst rated and the record does not')
if x['excluded']['phones'] != d['phones_with_a_label_and_no_score']:
 bad.append('the exclusion block counts %d phones and the table counts %d'
            % (x['excluded']['phones'], d['phones_with_a_label_and_no_score']))
if x['read']['phones'] != d['phones']:
 bad.append('the exclusion block reads %d phones and the record reads %d'
            % (x['read']['phones'], d['phones']))

# By phone class, every row of the table.
for cls, phones, distinct, p0, p1 in (
        ('nasals', 5003, 3, '+0.5960', '+0.5935'),
        ('fricatives', 8349, 9, '+0.4115', '+0.5025'),
        ('liquids and glides', 5207, 4, '+0.3856', '+0.4109'),
        ('vowels', 15690, 28, '+0.1797', '+0.2408'),
        ('stops', 9279, 6, '+0.1526', '+0.1921'),
        ('affricates', 357, 2, '+0.0567', '+0.0576')):
 c = d['by_phone_class'][cls]
 if c['phones'] != phones:
  bad.append('%s has %d phones not %d' % (cls, c['phones'], phones))
 if c['distinct'] != distinct:
  bad.append('%s has %d distinct types not %d' % (cls, c['distinct'], distinct))
 claim(p0, c['P0_pearson'], '%+.4f')
 claim(p1, c['P1_pearson'], '%+.4f')
fr = d['by_phone_class']['fricatives']
na = d['by_phone_class']['nasals']
claim('0.0910', fr['P1_pearson'] - fr['P0_pearson'])
claim('0.0025', na['P0_pearson'] - na['P1_pearson'])
losers = [c for c, v in d['by_phone_class'].items() if v['P1_pearson'] < v['P0_pearson']]
if losers != ['nasals']:
 bad.append('the note says the nasals are the only class the ridge loses on, and '
            'the record loses on %r' % losers)
if d['by_phone_class']['vowels']['phones'] * 3 <= d['phones']:
 bad.append('the note says the vowels are more than a third of the phones read')

# The word level squared error is suppressed for both methods, which the note
# says in terms. The development record carried it until 5 December 2026.
for name in ('P0', 'P1'):
 if m[name]['word_level'].get('mean_squared_error') is not None:
  bad.append('%s still publishes a word level squared error' % name)
 if not m[name]['word_level'].get('mean_squared_error_note'):
  bad.append('%s suppresses the word level squared error without a reason' % name)
 if dev['methods'][name]['word_level'].get('mean_squared_error') is not None:
  bad.append('the development record still publishes a %s word level squared '
             'error, and this note says it is suppressed for both methods' % name)

# Housekeeping the note asserts about the run itself.
if d['partition'] != 'test':
 bad.append('the partition is %r' % d['partition'])
if (d['resamples'], d['seed']) != (2000, 42):
 bad.append('the note says 2,000 resamples at seed 42 and the record says %r at %r'
            % (d['resamples'], d['seed']))
if not d.get('exposure'):
 bad.append('the note says the rows are marked as potentially optimistic and the '
            'record carries no exposure field')
table = [r['out_of_fold_mean_squared_error'] for r in
         sorted(d['penalty_table'], key=lambda r: r['alpha'])]
if table != sorted(table):
 bad.append('the out-of-fold error does not rise monotonically with the penalty')

# THE PAIRED DIFFERENCES, each beside the level it belongs to, in both
# documents that state them. The sweep below would accept them anywhere in the
# card, since the record carries them, so a phone-level interval printed
# beside the word level would pass it.
for level, name in (('phone_level', 'phone'), ('word_level', 'word')):
 got = d['paired'][level]
 # WHITESPACE COLLAPSED on both sides. The documents wrap their lines, so an
 # interval can be split across two of them and a raw comparison reports a
 # figure that is plainly there as missing.
 for raw, label in ((note, 'the note'), (card, 'the card')):
  where = ' '.join(raw.split())
  wanted = '[%+.4f, %+.4f]' % (got['low'], got['high'])
  if wanted not in where:
   bad.append('%s does not carry the %s-level paired interval %s'
              % (label, name, wanted))
  if ('%+.4f' % got['difference'] not in where
          and '%.4f' % got['difference'] not in where):
   bad.append('%s does not carry the %s-level paired difference %+.4f'
              % (label, name, got['difference']))
 # The claim that no draw crossed zero is a figure, so it is checked both ways.
 share = got['share_of_draws_at_or_below_zero']
 said = 'no draw of 2,000 at or below zero' in ' '.join(card.split())
 if share == 0.0 and not said:
  bad.append('no draw of the %s level fell at or below zero and the card does '
             'not say so, which is the statement that replaces a p value at '
             'the floor of the bootstrap' % name)
 if share != 0.0 and said:
  bad.append('%.4f of the %s level draws fell at or below zero and the card '
             'says none did' % (share, name))

sweep()

# THE LABEL SCALES, REQUIRED BY NAME. The sweep asks whether a figure is
# derivable from SOME field, which is not the same as from the field the prose
# cites: a plant of 1.8787 in `phone_label_mean` passed the sweep, because the
# note's 1.8786 is also the mean of the kept side in `is_the_exclusion_neutral`.
# So each figure is bound to its own field here.
if 'label_scales' in d:
 scales = d['label_scales']
 flat_note = ' '.join(note.split())
 for field in ('phone_label_mean', 'word_label_mean',
               'squared_difference_of_the_means'):
  wanted = '%.4f' % scales[field]
  if wanted not in flat_note:
   bad.append('segment_evaluation.json gives label_scales.%s as %s and '
              'TEST-NOTE.md does not state it, so the paragraph that explains '
              'why no squared error is reported at the word level is not '
              'bound to the record' % (field, wanted))
 for field in ('phone_labels', 'word_labels'):
  wanted = '{:,}'.format(scales[field])
  if wanted not in flat_note:
   bad.append('segment_evaluation.json gives label_scales.%s as %s and '
              'TEST-NOTE.md does not state it' % (field, wanted))
else:
 bad.append('segment_evaluation.json holds no label_scales, and the note '
            'states two label means and the square of their difference, so '
            'those three figures would have no source. An earlier form of '
            'the note stated means of two DIFFERENT partitions and the square '
            'of that mismatch, which is what went unread.')

probe = list(bad)
claim('0.3711', m['P0']['phone_level']['pearson'])
if len(bad) == len(probe):
 bad.append('the checker did not catch a figure attributed to the wrong method')
else:
 bad = probe

# And the sweep has to be able to refuse. A figure no record can produce is
# planted in a copy of the card, because a sweep that never refuses would pass
# a card full of invented numbers.
probe = list(bad)
card = card + '\n\nA figure from nowhere: 0.4242.\n'
sweep()
if len(bad) == len(probe):
 bad.append('the sweep did not refuse a four-decimal figure that no record '
            'can produce, so it is not checking the card')
else:
 bad = probe

# THE COUNT OF UTTERANCES THE FIT READ, from the record. The prose of this
# module said "the 2,000 training utterances" in eight places, and the fit read
# 1,979: the scoring pass could not score 21 of the split's utterances and said
# so in a field nothing read. The round number is the size of the SPLIT and the
# counted one is what the fit SAW, so every sentence that names a fit size has
# to name the counted one, and the difference has to be derivable.
read = d['fit_utterances']
skipped_all = d['utterances_the_fit_scoring_pass_skipped']
skipped_fit = d['skipped_in_a_speaker_of_the_fit']
if skipped_fit > skipped_all:
 bad.append('the record says %d utterances were skipped in all and %d of them '
            'in a speaker of the fit, which cannot both be true'
            % (skipped_all, skipped_fit))
split = read + skipped_fit

# THE EVALUATION SIDE IS COUNTED FROM ITS OWN FILE. The first form of this
# read the FIT file's skipped list for both sides, so the test record carried
# the training pass's 22 under a name that reads as the partition's, and the
# test pass skipped 17 of its own. A count read from the wrong file is the
# right shape and the wrong number, which is the hardest kind to see.
ev_read = d['evaluation_utterances']
ev_skipped = d['skipped_in_a_speaker_of_the_evaluation']
ev_all = d['utterances_the_evaluation_scoring_pass_skipped']
if ev_skipped > ev_all:
 bad.append('the record says the evaluation pass skipped %d and %d of them '
            'in a speaker of this partition' % (ev_all, ev_skipped))
if ev_all == skipped_all and d['partition'] == 'test':
 bad.append('the test record says the evaluation pass skipped %d, which is '
            'exactly what the FIT pass skipped, and the two come from '
            'different files, so one of them was read from the wrong one'
            % ev_all)
ev_split = ev_read + ev_skipped
if '{:,}'.format(ev_read) not in note:
 bad.append('the record says %s utterances of this partition were read and '
            'the note does not state it' % '{:,}'.format(ev_read))
if '{:,}'.format(ev_split) not in note and ev_skipped:
 bad.append('%s were read of the %s this partition holds and the note does '
            'not say so' % ('{:,}'.format(ev_read), '{:,}'.format(ev_split)))
# EVERY FIGURE NEXT TO THE WORDS, not the presence of the right one somewhere.
# The first form of this asked whether 1,979 appeared in the note at all, and
# it appears in the sentence about ER2, so putting 2,000 back in the sentence
# about the fit passed, and so did changing the fit's figure to 1,978. A
# document can hold the right number and the wrong one at once.
TRAINING_FIGURE = re.compile(r'([\d,]+)\s+(?:more\s+)?training utterances')
allowed = {'{:,}'.format(read), '{:,}'.format(split)}
for text, where in ((note, 'the note'), (card, 'the card')):
 seen = set()
 for hit in TRAINING_FIGURE.finditer(text):
  figure = hit.group(1)
  seen.add(figure)
  if figure not in allowed:
   bad.append('%s says %s training utterances and the record gives %s, which '
              'the fit read, and %s, which the split holds'
              % (where, figure, '{:,}'.format(read), '{:,}'.format(split)))
 if seen and '{:,}'.format(read) not in seen:
  bad.append('%s names a training-utterance count and never the %s the fit '
             'read, which is the figure every result here rests on'
             % (where, '{:,}'.format(read)))
 # THE PAIR IN ONE SENTENCE. The split's size need not sit against the words
 # too, but it has to be in the same sentence as the counted figure, or the
 # reader meets 1,979 with nothing saying what it is short of.
 # ONE SENTENCE HAS TO CARRY THE PAIR, not every mention of the figure. The
 # first form of this asked it of each, and the sentence about ER2 names the
 # 1,979 to say a phone type does not occur in it, where the split's size
 # would be noise. What a reader needs is one sentence that says the fit read
 # 1,979 of the 2,000 the split holds.
 flat = text.replace('\n', ' ')
 paired = False
 for hit in TRAINING_FIGURE.finditer(flat):
  if hit.group(1) != '{:,}'.format(read):
   continue
  start = flat.rfind('.', 0, hit.start()) + 1
  stop = flat.find('.', hit.end())
  sentence = flat[start:stop if stop > 0 else len(flat)]
  if '{:,}'.format(split) in sentence:
   paired = True
 if seen and not paired:
  bad.append('%s names %s training utterances and no sentence of it says the '
             'split holds %s, so the %d the scoring pass could not score goes '
             'unsaid' % (where, '{:,}'.format(read), '{:,}'.format(split),
                         skipped_fit))

# THE TWELVE EXCLUDED TYPES, from the record and not from the prose. Every
# note of this module names them one by one, and until the record carried
# excluded_types that list was prose alone: the count 3,167 was bound and the
# names were taken on trust, so a thirteenth type appearing or one of the
# twelve going would have read the same if the total held.
excl = d['is_the_exclusion_neutral']
types = excl['excluded_types']
if excl['how_many_excluded_types'] != len(types):
 bad.append('the record says %d excluded types and lists %d'
            % (excl['how_many_excluded_types'], len(types)))
if len(set(types)) != len(types):
 bad.append('the record lists an excluded type twice: %s' % (types,))
spelled = {12: 'twelve', 11: 'eleven', 13: 'thirteen', 10: 'ten'}


def names_a_phone(text, phone):
 """A phone label as its own token, not inside a word.

 The first form of this check read the whole document for the bare string, and
 NG matched inside TRAINING, so it reported a type the note never named. A
 phone label has to stand alone to be a phone label.
 """
 return re.search(r'(?<![A-Za-z])' + phone + r'(?![A-Za-z0-9])', text)


# THE PARAGRAPH THAT LISTS THEM, not the document. A phone label appears all
# over a note of this module, in the class table and in the prose, and the
# claim being checked is the one list that says these are the excluded types.
for text, where in ((note, 'the note'), (card, 'the card')):
 blocks = [b for b in text.split('\n\n')
           if sum(1 for k in types if names_a_phone(b, k)) >= 3]
 if not blocks:
  continue
 for block in blocks:
  missing = [k for k in types if not names_a_phone(block, k)]
  if missing:
   bad.append('%s has a paragraph listing the excluded types and it does not '
              'name %s, and the record lists all %d'
              % (where, ', '.join(missing), len(types)))
  count = spelled.get(len(types), str(len(types)))
  if count not in block and str(len(types)) not in block:
   bad.append('%s lists the excluded types in a paragraph that does not say '
              'there are %s of them' % (where, count))
  for other in ('AA1', 'IY1', 'ZH', 'NG', 'AH0', 'ER1'):
   if names_a_phone(block, other) and other not in types:
    bad.append('%s lists %s among the excluded types and the record does not '
               'have it' % (where, other))

# THE TWO TIME FIGURES, read from the run log and NOT from the record.
# segment_scores.json has no seconds field, because the program set it after
# writing the record, so the note's 8,210 s and 3.284 s had no source any
# checker could reach and the sweep could not have caught a wrong one. The log
# is the source and the checker reads it there, deriving the per-utterance
# figure rather than taking it.
log_path = os.path.join(HERE, 'scores-test-partition.log')
if not os.path.exists(log_path):
 bad.append('scores-test-partition.log is not in this directory and the note '
            'states the two time figures of the scoring pass, which come from '
            'it because the record has no seconds field')
else:
 log = io.open(log_path, encoding='utf-8').read()
 timing = re.search(r'(\d+) s over (\d+) utterances, ([\d.]+) s each', log)
 if not timing:
  bad.append('scores-test-partition.log carries no timing line, so the two '
             'time figures of the note have no source')
 else:
  whole, count, each = (int(timing.group(1)), int(timing.group(2)),
                        float(timing.group(3)))
  derived = round(whole / float(count), 3)
  if abs(derived - each) > 5e-4:
   bad.append('the log says %d s over %d utterances, which is %.3f s each, '
              'and it says %.3f' % (whole, count, derived, each))
  for text, what in (('{:,}'.format(whole) + ' s', 'the whole pass'),
                     ('%.3f s each' % each, 'the per-utterance figure')):
   if text not in note:
    bad.append('the log gives %s as %s and the note does not state it'
               % (text, what))
  if 'not a cost measurement' not in note and 'shared' not in note:
   bad.append('the note states a wall-clock figure and does not say the '
              'machine is shared, which is the condition this project puts '
              'on every time figure')

# THE COUNT THE CARD STATES OF THE SELF-CHECK, from the self-check itself.
# A number in prose is a figure, and this one was five while the program
# reported ten.
cases = self_check_count()
spelled = {1: 'one', 2: 'two', 3: 'three', 4: 'four', 5: 'five', 6: 'six',
           7: 'seven', 8: 'eight', 9: 'nine', 10: 'ten', 11: 'eleven',
           12: 'twelve', 13: 'thirteen'}
wanted = 'states %d properties' % cases
alternative = 'states %s properties' % spelled.get(cases, cases)
# EVERY PLACE THAT STATES A COUNT, not one place that states the right one.
# This asked whether the right phrase appeared in the card, and the card said
# it in the How to verify section and said "states 10 properties" in a long
# paragraph further down, so it passed while contradicting itself. It is the
# same flaw this module already fixed for the training-utterance count, in
# another form: a presence check passes while a second place is wrong.
STATES = re.compile(r'states (\d+|[a-z]+) propert(?:y|ies)')
numbers_said = {v: k for k, v in spelled.items()}
seen = 0
for hit in STATES.finditer(card):
 seen += 1
 said = hit.group(1)
 got = int(said) if said.isdigit() else numbers_said.get(said)
 if got != cases:
  bad.append('the card says %r and evaluate_segments.py --self-check reports '
             '%d, and it says this in %d place(s), so every one of them has '
             'to be the reported count'
             % (hit.group(0), cases, seen))
if not seen:
 bad.append('the card states no property count and the self-check reports '
            '%d, so nothing in the card can go stale and nothing in it tells '
            'a reader what to expect' % cases)

print('divergences: %d, with the self-check reporting %d propert%s'
      % (len(bad), cases, 'y' if cases == 1 else 'ies'))
for b in bad:
 print(' -', b)
sys.exit(1 if bad else 0)
