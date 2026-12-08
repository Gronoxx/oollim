#!/usr/bin/env python3
"""Check every claim the card and the note make, number bound to its label.

  python3 check_figures.py
  python3 check_figures.py --self-check

WHAT THIS CHECKS, AND WHAT IT DOES NOT. Asking whether a figure appears
somewhere in a document does not check it: figures can be exchanged between
constructs, a label moved from one construct to another, or the mean and the
median head swapped, and every number is still present.

So every expectation here is a PHRASE built from the records, carrying the
number together with the construct or column it belongs to and in the order
the documents state it. Phrases are compared with whitespace collapsed,
emphasis markers dropped and case ignored, so reflowing or bolding a paragraph
is not a divergence. Exchanging two figures breaks the phrase they sit in.

This is not a check of every figure against every way of moving it. It covers
the figures that carry a construct or a column label. The permutations it is
required to catch are the ones permutations() builds, each planted by the
self-check and required to fail.
"""
import argparse, io, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
R = os.path.dirname(HERE)
CARD, NOTE = 'README.md', 'results/RATERS-NOTE.md'
BOTH = (CARD, NOTE)


def load():
 docs = {}
 for name in BOTH:
  with io.open(os.path.join(R, name), encoding='utf-8') as handle:
   docs[name] = handle.read()
 held = {}
 for name, leaf in (('raters', 'raters.json'), ('age', 'rater-age.json'),
                    ('own', 'own-column.json')):
  with io.open(os.path.join(HERE, leaf), encoding='utf-8') as handle:
   held[name] = json.load(handle)
 return docs, held


def flat(text):
 """Whitespace collapsed, emphasis markers dropped, case ignored.

 A sentence that opens a paragraph is capitalised and a figure is often bold,
 so comparing raw text reported a claim as missing when the document carried
 it, and the tempting repair is to shorten the phrase until it matches, which
 is how a check stops checking.
 """
 return ' '.join(text.replace('**', '').replace('*', '').split()).lower()


# THE SENTENCES THIS MODULE WITHDREW, which no document may assert. They live
# HERE and not in the documents, because the documents are what the data owner
# reads and the history of what this module got wrong belongs in the record,
# not in the card. Each one was asserted by an earlier reading of these
# results and is false or unsupported now.
#
# The risk of a list written by hand is that an entry stops matching anything
# and guards nothing, which is what happened when three entries were written
# from memory: "the model is harsher with the younger speakers" never matched
# a note that said "less generous to speakers under 18". So the self-check
# PLANTS EVERY ENTRY of this list and requires each to be caught. An entry
# that no longer fires fails the self-check instead of passing silently.
WITHDRAWN = (
 'the model is less generous to speakers under 18 than to speakers 18 and over',
 'a head inherits it from the rater it was fitted on',
 'the question is the model fair across ages has a different answer depending '
 'on which human it was taught to imitate',
 'almost entirely predicted by, and opposite in sign to, the age difference '
 'of the rater it learned',
 'the control this section lacked',
 'the model is harsher with the younger speakers',
 'the sign and size of a head\'s gap follow the rater rather than the head',
)


def outside_quotes(text):
 """The document with every quoted span removed, flattened.

 Checking instead whether a sentence appears inside ANY quoted span of the
 document let a document assert a withdrawn sentence anywhere as long as it
 also quoted something, somewhere, containing it. Removing the quoted spans
 and searching what is left asks the right question: does the document say
 this in its own voice.
 """
 parts = text.split('"')
 return flat(' '.join(parts[index] for index in range(0, len(parts), 2)))


def run(docs, held):
 bad = []
 flattened = dict((name, flat(body)) for name, body in docs.items())

 def phrase(text, where=(CARD,), why=''):
  wanted = flat(text)
  for name in where:
   if wanted not in flattened[name]:
    bad.append('%s does not carry %r%s'
               % (name, wanted, ' (%s)' % why if why else ''))

 unquoted = dict((name, outside_quotes(body)) for name, body in docs.items())

 def absent(text, why=''):
  """Refused where the document says it in its own voice.

  A withdrawal has to be able to name the sentence it withdraws, or a reader
  cannot tell which claim was wrong, so a quoted occurrence is allowed. The
  test is on the document with its quoted spans removed.
  """
  wanted = flat(text)
  for name in BOTH:
   if wanted in unquoted[name]:
    bad.append('%s asserts %r in its own voice%s'
               % (name, wanted, ', and ' + why if why else ''))

 raters, age, own = held['raters'], held['age'], held['own']
 rows = raters['test']
 if len(rows) != 147:
  bad.append('%d test rows' % len(rows))
 diag = dict(((r['construct'], r['head_trained_on']), r) for r in rows
             if r['head_trained_on'] == r['scored_against'])
 if len(diag) != 21:
  bad.append('%d diagonal rows' % len(diag))

 def gap(construct, head):
  found = diag.get((construct, head))
  if found is None:
   bad.append('no diagonal row for %s %s' % (construct, head))
   return None
  return found

 # 1. THE HEADLINE, bound to its construct and to the head it belongs to.
 head = gap('accuracy', 'median of the five')
 if head:
  low, high = head['age_signed_error_gap_interval']
  phrase('on accuracy is %+.4f, interval [%+.4f, %+.4f]'
         % (head['age_signed_error_gap'], low, high), BOTH,
         'the headline, with its construct beside it')
  if not (low > 0 or high < 0):
   bad.append('the headline interval does not exclude zero')

 # 1b. THE THREE ACCURACY COLUMNS THAT EXCLUDE ZERO, each gap beside its own
 #     column number. Changing one of them to -0.9999 in the note was another
 #     permutation this guards against.
 singles = [gap('accuracy', 'rater column %d' % index) for index in (0, 1, 2)]
 if all(singles):
  phrase('column 0 at %+.4f, column 1 at %+.4f and column 2 at %+.4f'
         % tuple(one['age_signed_error_gap'] for one in singles), (NOTE,),
         'the three accuracy gaps, each with its column')
  for index, row in zip((0, 1, 2), singles):
   low, high = row['age_signed_error_gap_interval']
   if not (low > 0 or high < 0):
    bad.append('accuracy column %d does not exclude zero and the note lists '
               'it among the three that do' % index)
 mean_head = gap('accuracy', 'mean of the five')
 if mean_head and head:
  low, high = mean_head['age_signed_error_gap_interval']
  phrase('the mean head gives %+.4f with an interval of %+.4f to %+.4f, the '
         'median head %+.4f from %+.4f to %+.4f'
         % (mean_head['age_signed_error_gap'], low, high,
            head['age_signed_error_gap'],
            head['age_signed_error_gap_interval'][0],
            head['age_signed_error_gap_interval'][1]), (NOTE,),
         'the mean and the median heads, each with its own figures')

 # 2. COLUMN 3, the triple in construct order. Permuting it breaks this.
 three = [gap(c, 'rater column 3') for c in ('accuracy', 'fluency',
                                             'prosody')]
 if all(three):
  phrase('%+.4f on accuracy, %+.4f on fluency and %+.4f on prosody'
         % tuple(one['age_signed_error_gap'] for one in three), (NOTE,),
         'column 3 gap per construct, in construct order')
  if not all(one['age_signed_error_gap'] > 0 for one in three):
   bad.append('column 3 is not positive in all three constructs and both '
              'documents say it is')
 positive = [key for key, row in diag.items()
             if row['age_signed_error_gap'] > 0
             and key[1].startswith('rater column')]
 in_all = sorted(set(h for h in set(k[1] for k in positive)
                     if sum(1 for k in positive if k[1] == h) == 3))
 if in_all != ['rater column 3']:
  bad.append('the heads positive in all three constructs are %s and the '
             'documents name column 3' % in_all)
 if len(positive) == 3:
  bad.append('only three positive gaps exist, so the withdrawn sentence '
             'about column 3 being the only positive one anywhere would be '
             'true and this check tests nothing')
 four = gap('fluency', 'rater column 4')
 if four:
  low, high = four['age_signed_error_gap_interval']
  # THE NOTE AND NOT THE CARD. The card states the released head and the
  # relation between the two sides, and the head by head reading is the
  # note's: an anchor in BOTH would have to be shortened to match the card,
  # which is how an expectation stops expecting.
  phrase('in fluency column 4 is also positive, %+.4f [%+.4f, %+.4f]'
         % (four['age_signed_error_gap'], low, high), (NOTE,),
         'the counter-example to the withdrawn sentence')

 # 3. THE OWN-COLUMN RESIDUAL, with its count and its extremes together.
 every = own['over_all_three']
 phrase('positive in %d of 15 cells, mean %+.4f'
        % (every['positive'], every['mean']), BOTH, 'the own-column residual')
 phrase('highest %+.4f and lowest %+.4f'
        % (every['highest'], every['lowest']), BOTH)
 if every['positive'] != 15:
  bad.append('the own-column residual is positive in %d of 15 cells'
             % every['positive'])
 if every['prefers_own'] != 7:
  bad.append('%d of 15 heads prefer their own column, not 7'
             % every['prefers_own'])
 misses = dict((c, own['by_construct'][c]['misses_prefer'])
               for c in ('accuracy', 'fluency', 'prosody'))
 if misses['prosody'] != [2]:
  bad.append('in prosody the heads that miss prefer %s' % misses['prosody'])
 if misses['fluency'] == [2]:
  bad.append('in fluency the misses prefer only column 2, so the withdrawn '
             'sentence was right and this check tests nothing')
 phrase('in prosody every head that misses prefers column 2', BOTH)
 phrase('in fluency the two that miss prefer columns %s and %s'
        % tuple(misses['fluency'][:2]), (NOTE,))

 # 4. THE RATER SIDE, each column's figure beside its own column number.
 columns = age['columns']['accuracy']
 generous = [columns['rater column %d' % i]['difference'] for i in (0, 1, 2)]
 # The CONSTRUCT is part of the phrase. Without it, moving the label from
 # accuracy to fluency while keeping accuracy's three figures was not caught,
 # which a check on the bare number does not catch.
 phrase('On accuracy, columns 0, 1 and 2 give the younger speakers higher '
        'scores than the rest by %+.4f, %+.4f and %+.4f' % tuple(generous),
        BOTH, 'the three generous columns, with their construct and in '
        'column order')
 for index in (0, 1, 2):
  if not columns['rater column %d' % index]['excludes_zero']:
   bad.append('accuracy column %d does not exclude zero' % index)
 three_c = columns['rater column 3']
 phrase('column 3 scores them lower by %+.4f [%+.4f, %+.4f]'
        % (three_c['difference'], three_c['low'], three_c['high']), BOTH,
        'column 3 with its interval, which includes zero')
 if three_c['excludes_zero']:
  bad.append('column 3 now excludes zero and the documents say it does not')

 # 5. THE DEFINITIONAL LIMIT of the -0.9643, and the statistic that replaces
 #    it. This is the correction of 6 December.
 relation = age['relation']
 phrase('gives Pearson %+.4f' % relation['pearson'], BOTH)
 phrase('a head with no age difference of its own would give exactly %+.4f'
        % relation['pearson_if_heads_had_no_age_difference'], BOTH,
        'the reason the Pearson is largely definitional')
 phrase('the same sign as its rater in %d of 15 cells, Pearson %+.4f, '
        'slope %+.4f' % (relation['own_same_sign'], relation['own_pearson'],
                         relation['own_slope']), BOTH,
        'the head\'s own difference against the rater\'s')
 phrase('from %.2f to %.2f of it' % (relation['share_lowest'],
                                     relation['share_highest']), BOTH)
 phrase('median %.2f' % relation['share_median'], BOTH)
 for sentence in WITHDRAWN:
  absent(sentence, 'a sentence this module withdrew')
 absent('almost entirely predicted by',
        'the Pearson is largely definitional')
 absent('follow the rater, not the head',
        'the head side is not zero: it is about 44 per cent of the rater')
 absent('the control this section lacked',
        'the rater side is not a control')

 # 6. THE RELEASED HEAD'S OWN DIFFERENCE, which gives the gap its direction.
 released = age['released']['accuracy']
 phrase('the humans score the younger speakers %+.4f higher [%+.4f, %+.4f] '
        'and the released head %+.4f higher'
        % (released['human_difference'], released['human_low'],
           released['human_high'], released['head_own_difference']), BOTH,
        'the direction the gap does not show on its own')
 if released['head_own_difference'] <= 0:
  bad.append('the released head\'s own difference is %+.4f, so the documents '
             'saying it leans the same way as the humans is wrong'
             % released['head_own_difference'])
 phrase('the gap of %+.4f is that shortfall' % released['head_gap'], BOTH)
 # The released head in the OTHER two constructs, each figure beside its own
 # construct, so exchanging fluency's and prosody's pair is a divergence.
 for construct in ('fluency', 'prosody'):
  other = age['released'][construct]
  phrase('On %s the humans give %+.4f [%+.4f, %+.4f] and the head %+.4f'
         % (construct, other['human_difference'], other['human_low'],
            other['human_high'], other['head_own_difference']), (NOTE,),
         'the released head on %s, with its construct' % construct)
 # WHICH construct's single column also excludes zero, and which column.
 excluding = {}
 for (construct, name), found in diag.items():
  low, high = found['age_signed_error_gap_interval']
  if low > 0 or high < 0:
   excluding.setdefault(construct, []).append(name)
 singles = dict((construct, sorted(one for one in names
                                   if one.startswith('rater column')))
                for construct, names in excluding.items())
 singles = dict((construct, names) for construct, names in singles.items()
                if names)
 if sorted(singles) != ['accuracy', 'fluency']:
  bad.append('the constructs whose single columns exclude zero are %s, and '
             'the documents name accuracy and fluency' % sorted(singles))
 if singles.get('fluency') != ['rater column 0']:
  bad.append('in fluency the single columns excluding zero are %s and the '
             'documents name column 0' % singles.get('fluency'))
 zero_one = diag.get(('fluency', 'rater column 0'))
 if zero_one:
  low, high = zero_one['age_signed_error_gap_interval']
  phrase('fluency column 0 excludes zero as well, at %+.4f [%+.4f, %+.4f]'
         % (zero_one['age_signed_error_gap'], low, high), (NOTE,),
         'the other construct with a single column excluding zero')
 # WHICH columns accuracy's misses prefer.
 misses_accuracy = own['by_construct']['accuracy']['misses_prefer']
 phrase('in accuracy the three that miss prefer columns %s'
        % ' and '.join(str(one) for one in misses_accuracy), BOTH,
        'the columns accuracy misses prefer, from the record')
 # The slope's SIGN, which a flip would otherwise pass.
 phrase('a slope of %+.4f' % relation['slope'], BOTH)
 if relation['slope'] >= 0:
  bad.append('the slope of the gap against the rater is %+.4f, so calling '
             'the relation opposite in sign is wrong' % relation['slope'])
 # The count of accuracy heads excluding zero, beside what it counts.
 phrase('%d of the seven accuracy heads have an interval excluding zero'
        % len(excluding.get('accuracy', [])), (NOTE,),
        'the count of accuracy heads excluding zero')
 absent('The age gap is established')
 absent('the only one whose gap is positive')
 absent('against a chance of 3 of 15')
 absent('closest to whatever the audio actually carries',
        'which column is easiest to predict is measured, what the audio '
        'carries is not')

 # 7. THE CAVEATS, which the figures invite a reader past.
 phrase('do not establish that any head treats younger speakers unfairly',
        (NOTE,))
 phrase('nothing here is a fairness verdict', (CARD,))
 phrase('The signed error is unconditional', BOTH)
 phrase('No interval is given for the %+.4f' % relation['pearson'], (NOTE,))
 phrase('No interval is given for the own-column residual, the %+.4f'
        % relation['pearson'], (CARD,),
        'the card naming the definitional figure among those with no '
        'interval')

 # 8. THE EXPOSURE, per construct rather than for the module.
 uses = {}
 for fit in raters['fits']:
  uses.setdefault(fit['construct'], set()).update(
   one for one in fit['blocks'] if 'phoneticxeus' in one.lower())
 carried = sorted(c for c, found in uses.items() if found)
 if not carried:
  bad.append('no head uses PhoneticXeus, so the documents naming an exposure '
             'are wrong')
 else:
  phrase('only the %s heads use PhoneticXeus' % ' and '.join(carried), BOTH,
         'the exposure named per construct, derived from the stored blocks')
  clean = sorted(c for c in uses if c not in carried)
  if clean:
   phrase('the %s heads use none of it' % ' and '.join(clean), BOTH)

 # 9. The partitions and the draws.
 if raters['test_utterances'] != 2500 or raters['training_utterances'] != 2000:
  bad.append('the partitions are %r and %r'
             % (raters['test_utterances'], raters['training_utterances']))
 for key, row in diag.items():
  if (row['age_draws_usable'] != 2000 or row['bootstrap_unit'] != 'speaker'
          or row['bootstrap_seed'] != 42):
   bad.append('%s has %r draws, unit %r, seed %r'
              % (key, row['age_draws_usable'], row['bootstrap_unit'],
                 row['bootstrap_seed']))
   break
 absent('read once on the official test partition')
 phrase('No fitting choice was made on the reserved partition', (CARD,))
 phrase('The own-column residual was adopted on 6 December, after the count '
        'of heads preferring their own column had been read on that '
        'partition', (CARD,))
 return bad


def permutations(docs, held):
 """Permutations of the documents, each of which has to be caught.

 Built on the documents with their whitespace normalised, not on the raw
 files, because a sentence the file wraps across lines cannot be found as one
 string and the permutation would silently fail to be built. The checker
 collapses whitespace anyway, so a normalised document is the same input.
 """
 docs = dict((name, ' '.join(body.split())) for name, body in docs.items())
 out = []

 def swapped(name, one, other, label):
  copy = dict(docs)
  body = copy[name]
  if one not in body or other not in body:
   return None
  body = body.replace(one, '\x00').replace(other, one).replace('\x00', other)
  copy[name] = body
  return (label, copy)

 raters = held['raters']
 diag = dict(((r['construct'], r['head_trained_on']), r) for r in raters['test']
             if r['head_trained_on'] == r['scored_against'])
 a = '%+.4f' % diag[('accuracy', 'rater column 3')]['age_signed_error_gap']
 f = '%+.4f' % diag[('fluency', 'rater column 3')]['age_signed_error_gap']
 # COLUMN 3 PER CONSTRUCT IS THE NOTE'S READING. The card states the released
 # head and the relation between the two sides, so the swap that tests the
 # card is one of the figures the card carries: the humans' own difference
 # against the head's, which exchanged makes the card say the head leans
 # further than the humans it learned from.
 released = held['age']['released']['accuracy']
 for case in (swapped(NOTE, a, f, 'column 3 accuracy swapped with fluency '
                      'in the note'),
              swapped(CARD, '%+.4f' % released['human_difference'],
                      '%+.4f' % released['head_own_difference'],
                      'the humans\' difference and the head\'s own '
                      'difference exchanged in the card')):
  if case:
   out.append(case)
 # The label moved from accuracy to fluency.
 copy = dict(docs)
 label = 'On accuracy, columns 0, 1 and 2'
 copy[CARD] = copy[CARD].replace(label, label.replace('accuracy', 'fluency'))
 if copy[CARD] != docs[CARD]:
  out.append(('the construct label moved from accuracy to fluency', copy))
 # A figure changed outright.
 copy = dict(docs)
 column = '%+.4f' % diag[('accuracy', 'rater column 1')]['age_signed_error_gap']
 copy[NOTE] = copy[NOTE].replace(column, '-0.9999')
 if copy[NOTE] != docs[NOTE]:
  out.append(('a figure in the note changed to -0.9999', copy))
 # A triple reordered.
 age = held['age']['columns']['accuracy']
 one, two, three = (age['rater column %d' % i]['difference'] for i in (0, 1, 2))
 copy = dict(docs)
 copy[CARD] = copy[CARD].replace(
     '%+.4f, %+.4f and %+.4f' % (one, two, three),
     '%+.4f, %+.4f and %+.4f' % (three, one, two))
 if copy[CARD] != docs[CARD]:
  out.append(('the rater triple reordered', copy))
 # The mean head's figure put where the median's belongs.
 copy = dict(docs)
 copy[CARD] = copy[CARD].replace(
     '%+.4f' % diag[('accuracy', 'median of the five')]['age_signed_error_gap'],
     '%+.4f' % diag[('accuracy', 'mean of the five')]['age_signed_error_gap'])
 if copy[CARD] != docs[CARD]:
  out.append(('the mean head\'s gap given as the headline', copy))
 return out


def self_check():
 docs, held = load()
 clean = run(docs, held)
 assert not clean, clean
 cases = permutations(docs, held)
 assert len(cases) >= 6, '%d permutation case(s) could be built' % len(cases)
 for label, copy in cases:
  assert run(copy, held), 'NOT CAUGHT: %s' % label
 # A reflowed paragraph is not a divergence.
 reflowed = dict(docs)
 reflowed[CARD] = ' '.join(reflowed[CARD].split())
 assert not run(reflowed, held), run(reflowed, held)
 # A withdrawn sentence coming back is caught.
 # EVERY withdrawn sentence is planted, in each document in turn, and each
 # has to be caught. An entry that guards nothing fails here.
 for sentence in WITHDRAWN:
  for name in BOTH:
   back = dict(docs)
   back[name] = back[name] + '\n\n' + sentence.capitalize() + '.\n'
   assert run(back, held), ('the withdrawn sentence %r asserted in %s passed, '
                            'so that entry guards nothing' % (sentence, name))
 # But quoting a withdrawn sentence is allowed, so that a withdrawal can name
 # what it withdraws, and that has to be tested too or the rule is untested.
 cited = dict(docs)
 cited[CARD] = (cited[CARD]
                + '\n\nThe record quotes "a head inherits it from the '
                  'rater it learned", which goes beyond the measurement.\n')
 assert not run(cited, held), run(cited, held)
 # And so is a caveat going away, in each document in the words that
 # document uses for it. Done on the normalised document, because this case
 # writes the sentence without the line break the card had at the time, the
 # replacement matched nothing once the paragraph was reflowed, and the case
 # passed by changing nothing at all.
 for name, was, now in (
   (CARD, 'nothing here is a fairness verdict',
    'so these figures are a fairness verdict'),
   (NOTE, 'do not establish that any head treats younger speakers unfairly',
    'show that heads treat younger speakers unfairly')):
  without = dict(docs)
  flat = ' '.join(without[name].split())
  gone = flat.replace(was, now)
  assert gone != flat, ('the caveat sentence %r was not found to remove in %s'
                        % (was, name))
  without[name] = gone
  assert run(without, held), 'removing the caveat of %s passed' % name
 print('self-check ok: the documents pass as they stand, each of the %d '
       'permutations is caught (column 3 swapped between constructs in the '
       'note, the humans\' difference exchanged with the head\'s own in the '
       'card, the construct label moved, a figure changed outright, a triple '
       'reordered, the mean head given as the headline), a reflowed '
       'paragraph is not a divergence, a withdrawn sentence coming back is '
       'caught and so is removing the caveat of either document'
       % len(cases))


def main():
 parser = argparse.ArgumentParser()
 parser.add_argument('--self-check', action='store_true')
 parsed = parser.parse_args()
 if parsed.self_check:
  self_check()
  return 0
 docs, held = load()
 bad = run(docs, held)
 print('documents: %d' % len(docs))
 print('divergences: %d' % len(bad))
 for one in bad:
  print(' -', one)
 return 1 if bad else 0


if __name__ == '__main__':
 sys.exit(main())
