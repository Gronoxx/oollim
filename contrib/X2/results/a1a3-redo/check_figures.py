#!/usr/bin/env python3
"""Check A1A3-REDO-NOTE.md, and the card's claims about A1, against the records.

 python3 check_figures.py

Written on 5 December 2026 because the card and this note reported different
figures for the same comparison, 1.958 GiB against 1.962, and neither named the
record it had read. They had read two different A1 replicates. So this program
checks two things rather than one:

- every figure of the note against the records, including which record each
  column of the ladder comes from, since the A1 column is in another directory;
- that neither document quotes the 120 s saving to three decimals any more. The
  two A1 replicates differ by up to 0.053 GiB, which is larger than the third
  decimal, so a figure given to three decimals claims a resolution this
  instrument does not have, whichever replicate it came from.

A deliberate wrong expectation is asserted at the end, so a run that reports no
divergence has shown it can report one.
"""
import io, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
RESULTS = os.path.dirname(HERE)
MODULE = os.path.dirname(RESULTS)


def prose(path):
 return re.sub(r'\s+', ' ', io.open(path, encoding='utf-8').read())


note = prose(os.path.join(HERE, 'A1A3-REDO-NOTE.md'))
card = prose(os.path.join(MODULE, 'README.md'))
bad = []
MARGIN = 0.01          # the acceptance margin of the protocol, 0 to 10 scale
DURATIONS = (15, 30, 45, 60, 90, 120)


def ladder(path):
 d = json.load(open(path))
 return d, {r['audio_seconds']: r for r in d['runs'] if r.get('peak_resident_gib')}


# The three columns of the table, each named. The A1 one is deliberately read
# from the other directory, because that is where the note says it is and a
# checker that read the local A1 would reproduce the discrepancy instead of
# catching it.
a0_doc, a0 = ladder(os.path.join(HERE, 'cost-120s-A0-4.json'))
a3_doc, a3 = ladder(os.path.join(HERE, 'cost-120s-A3-4.json'))
a1_doc, a1 = ladder(os.path.join(RESULTS, 'a1-fixed', 'cost-120s-A1-4.json'))
q_doc, a1q = ladder(os.path.join(HERE, 'cost-120s-A1-4-quiet.json'))
for doc, want, what in ((a0_doc, 'A0', 'the A0 column'), (a3_doc, 'A3', 'the A3 column'),
                        (a1_doc, 'A1', 'the A1 column'), (q_doc, 'A1', 'the quiet A1')):
 if doc.get('option') != want:
  bad.append('%s was read from a record whose option is %r' % (what, doc.get('option')))
for doc, what in ((a0_doc, 'A0'), (a3_doc, 'A3'), (a1_doc, 'A1'), (q_doc, 'the quiet A1')):
 threads = (doc.get('environment') or {}).get('threads')
 if threads != 4:
  bad.append('the note says four threads and the %s record says %r' % (what, threads))
if q_doc.get('replicate') != 'quiet machine of 19 November':
 bad.append('the second A1 ladder of this directory does not identify itself as '
            'the quiet one, and the note names it that way: %r'
            % q_doc.get('replicate'))
if not note.count('../a1-fixed/cost-120s-A1-4.json'):
 bad.append('the note does not name the record its A1 column comes from, which '
            'is the gap that let the card and the note disagree')


def claim(text, value, fmt='%.3f', where=None):
 doc = note if where is None else where
 if text != fmt % value:
  bad.append('%r should be %r' % (text, fmt % value))
 elif text not in doc:
  bad.append('%r is right and is not in the document it belongs to' % text)


# The ladder, all twenty-four figures.
for s in DURATIONS:
 p0, p1, p3 = (a0[s]['peak_resident_gib'], a1[s]['peak_resident_gib'],
               a3[s]['peak_resident_gib'])
 claim('%.3f' % p0, p0)
 claim('%.3f' % p1, p1)
 claim('%.3f' % p3, p3)
 claim('%+.3f' % (p1 - p0), p1 - p0, '%+.3f')
 claim('%+.3f' % (p3 - p0), p3 - p0, '%+.3f')
 claim('%+.1f' % ((p1 - p0) / p0 * 100), (p1 - p0) / p0 * 100, '%+.1f')
 claim('%+.1f' % ((p3 - p0) / p0 * 100), (p3 - p0) / p0 * 100, '%+.1f')

# A3 raises the peak at every duration, which is the note's headline for it.
if not all(a3[s]['peak_resident_gib'] > a0[s]['peak_resident_gib'] for s in DURATIONS):
 bad.append('the note says A3 raises the peak at every duration measured and it '
            'does not')
# A1 costs more up to 60 s and saves at 90 and 120, the shape the note corrects
# the module's earlier claim to.
if not all(a1[s]['peak_resident_gib'] > a0[s]['peak_resident_gib'] for s in (15, 30, 45, 60)):
 bad.append('the note says A1 costs more at every duration up to 60 s and it '
            'does not')
if not all(a1[s]['peak_resident_gib'] < a0[s]['peak_resident_gib'] for s in (90, 120)):
 bad.append('the note says the gain appears at 90 s and is large at 120 and it '
            'does not')

# The two A1 replicates, which are the reason the third decimal is not real.
spread = {s: abs(a1[s]['peak_resident_gib'] - a1q[s]['peak_resident_gib'])
          for s in DURATIONS}
claim('0.053', max(spread.values()))
if max(spread, key=spread.get) != 30:
 bad.append('the note puts the largest replicate spread at 30 s and it is at '
            '%d s' % max(spread, key=spread.get))
signs = {s > 0 for s in (a1[d]['peak_resident_gib'] - a1q[d]['peak_resident_gib']
                         for d in DURATIONS)}
if len(signs) != 2:
 bad.append('the note says the difference between the two A1 replicates changes '
            'sign with the duration, so it is not a condition of one record, and '
            'every duration has the same sign')
# Both readings of the 120 s saving, each against its own replicate.
claim('1.962', a0[120]['peak_resident_gib'] - a1[120]['peak_resident_gib'])
claim('1.958', a0[120]['peak_resident_gib'] - a1q[120]['peak_resident_gib'])
short_fixed = [a1[s]['peak_resident_gib'] - a0[s]['peak_resident_gib']
               for s in (15, 30, 45, 60)]
short_quiet = [a1q[s]['peak_resident_gib'] - a0[s]['peak_resident_gib']
               for s in (15, 30, 45, 60)]
claim('0.034', min(short_fixed))
claim('0.053', max(short_fixed))
claim('0.009', -min(short_quiet))
claim('0.024', max(short_quiet))
# The claim the note now makes, which is per duration rather than max against
# max. The first version of this check compared the largest short difference to
# the largest spread anywhere and reported a tie it should not have treated as
# one: 0.05254 against 0.05252, nineteen kibibytes apart at different durations.
inside_quiet = [s for s in (15, 30, 45, 60)
                if abs(a1q[s]['peak_resident_gib'] - a0[s]['peak_resident_gib'])
                <= spread[s]]
inside_fixed = [s for s in (15, 30, 45, 60)
                if abs(a1[s]['peak_resident_gib'] - a0[s]['peak_resident_gib'])
                <= spread[s]]
if len(inside_quiet) != 4:
 bad.append('the note says all four short durations are inside the spread '
            'against the quiet replicate and %r are' % inside_quiet)
if len(inside_fixed) != 1 or inside_fixed != [30]:
 bad.append('the note says three of the four are outside the spread against the '
            'tabulated replicate, leaving 30 s alone inside, and %r are inside'
            % inside_fixed)
# The ranges the note gives for the two sides of its weaker claim.
both = [abs(a1q[s]['peak_resident_gib'] - a0[s]['peak_resident_gib'])
        for s in (15, 30, 45, 60)] + short_fixed
claim('0.002', min(abs(x) for x in both))
claim('0.053', max(abs(x) for x in both))
claim('0.004', min(spread.values()))
if 'two replicates cannot bound that noise' not in note:
 bad.append('the note gives a resolution argument from two replicates without '
            'saying that two cannot bound the noise they estimate')
# A FIGURE'S HOME IS ITS OWN NOTE, and the README is only bound where it speaks.
# These rules read as though the README had to carry this directory's figures.
# It is 156 lines now and carries what the request asserts, which does not
# include the short durations of this redo, so each rule below asks the README
# for agreement where it makes the claim and asks nothing of it where it does
# not. Silence is not a loophole: where the README is silent, the rule still
# refuses the unqualified claim, because what it forbids is the claim without
# its qualification.
def says(text, *needles):
 return all(one in text for one in needles)


if says(card, 'A1 is indistinguishable') and \
   'can no longer say A1 is indistinguishable' not in card:
 bad.append('the README asserts indistinguishability at the short durations '
            'without saying it held only under one replicate')

# Neither document may quote the saving to three decimals as its figure. The
# prohibition stops at the changelog, which is a history and has to be able to
# name the figure it replaced: the first version of this check flagged the
# changelog entry that records this very correction.
def body(text, *stop_at):
 for marker in stop_at:
  if marker in text:
   return text[:text.index(marker)]
 return text


for where, name in ((body(note, '## What this supersedes'), 'the note'),
                    (body(card, '## Changelog'), 'the card')):
 for wrong in ('1.958 GiB off', '1.962 GiB off', 'takes 1.958', 'takes 1.962'):
  if wrong in where:
   bad.append('%s quotes the saving as %r outside its changelog, and the two '
              'replicates differ by more than that decimal' % (name, wrong))
# AND SOME DOCUMENT OF THE MODULE MUST NAME THE OLD FIGURE, or a reader who
# had the published number cannot tell that it changed. Any document counts and
# the check names the ones it found, so this does not depend on which file of
# the module carries the history.
telling = []
for here, _, leaves in os.walk(MODULE):
 for leaf in sorted(leaves):
  if not leaf.endswith('.md'):
   continue
  spot = os.path.join(here, leaf)
  if '1.958' in io.open(spot, encoding='utf-8').read():
   telling.append(os.path.relpath(spot, MODULE))
if not telling:
 bad.append('no document of this module names the figure that was corrected, '
            'so the correction is invisible to a reader who had the old one')
else:
 print('the correction from 1.958 is recorded in %d document(s): %s'
       % (len(telling), ', '.join(telling[:4])))
if '1.96 GiB' in card or '25.2 per cent' in card:
 for wanted, why in (('1.96 GiB', 'the saving to two decimals'),
                     ('25.2 per cent', 'the percentage that survives the '
                                       'correction')):
  if wanted not in card:
   bad.append('the README quotes one of this redo\'s two figures and not %s, '
              'so a reader gets half of a corrected pair' % why)
pc = (a0[120]['peak_resident_gib'] - a1[120]['peak_resident_gib']) / a0[120]['peak_resident_gib'] * 100
pcq = (a0[120]['peak_resident_gib'] - a1q[120]['peak_resident_gib']) / a0[120]['peak_resident_gib'] * 100
if round(pc, 1) != 25.2 or round(pcq, 1) != 25.2:
 bad.append('the card keeps 25.2 per cent on the grounds that both replicates '
            'give it, and they give %.2f and %.2f' % (pc, pcq))

# The machine states, the note's second reason for two decimals.
swaps = {}
for name, doc in (('A0', a0_doc), ('quiet A1', q_doc), ('tabulated A1', a1_doc)):
 swaps[name] = doc['runs'][0]['machine_before']['swap_in_use_mib']
claim('297', swaps['A0'], '%.0f')
claim('972', swaps['quiet A1'], '%.0f')
if format(round(swaps['tabulated A1']), ',') != '2,037':
 bad.append('the note says 2,037 MiB of swap for the tabulated A1 and the record '
            'says %s' % format(round(swaps['tabulated A1']), ','))
elif '2,037' not in note:
 bad.append("'2,037' is not in the note")
if not swaps['tabulated A1'] > swaps['quiet A1'] > swaps['A0']:
 bad.append('the note orders the three records by swap in use, A0 cleanest and '
            'the tabulated A1 dirtiest, and the records give %r'
            % {k: round(v) for k, v in swaps.items()})

# The score half, both options, read from the worst construct by max difference.
for option, inside, worst_construct in (('A1', 3, 'accuracy'), ('A3', 0, 'fluency')):
 d = json.load(open(os.path.join(HERE, 'score-check-%s.json' % option)))
 heads = d['by_head']
 if len(heads) != 3:
  bad.append('the note says three heads for %s and the record has %d'
             % (option, len(heads)))
 worst = max(heads, key=lambda h: h['max_abs_difference'])
 if worst['construct'] != worst_construct:
  bad.append('the note names %s as the worst construct of %s and the record '
             'gives %s' % (worst_construct, option, worst['construct']))
 n_inside = sum(1 for h in heads if h['max_abs_difference'] <= MARGIN)
 if n_inside != inside:
  bad.append('the note says %d of 3 heads inside the margin for %s and the '
             'record gives %d' % (inside, option, n_inside))
 if d['spearman_condition_measured']:
  bad.append('the note says this run answers the score half only and the %s '
             'record says the Spearman condition was measured' % option)
 if d['utterances'] != 50:
  bad.append('the %s score check reads %r utterances and the note says 50'
             % (option, d['utterances']))
 claim('%.4e' % worst['max_abs_difference'],
       worst['max_abs_difference'], '%.4e')
 claim('%.2e' % worst['mean_abs_difference'],
       worst['mean_abs_difference'], '%.2e')
 claim('%.1e' % worst['difference_over_spread'],
       worst['difference_over_spread'], '%.1e')

# A3 misses by between 35 and 49 margins on all three, which is the rejection.
a3_heads = json.load(open(os.path.join(HERE, 'score-check-A3.json')))['by_head']
multiples = [h['max_abs_difference'] / MARGIN for h in a3_heads]
if not all(35 <= m <= 49 for m in multiples):
 bad.append('the note says A3 misses by between 35 and 49 times the margin on '
            'all three and the record gives %r' % [round(m, 1) for m in multiples])
if 'between 35 and 49' not in note:
 bad.append('the note of this reading does not give the range of margins A3 '
            'misses by, and it is the reading that measured it')
if ('A3' in card and 'misses' in card) and 'between 35 and 49' not in card:
 bad.append('the README says A3 misses the target and does not give the range '
            'of margins, which is the size of the rejection')

probe = list(bad)
claim('1.958', a0[120]['peak_resident_gib'] - a1[120]['peak_resident_gib'])
if len(bad) == len(probe):
 bad.append('the checker did not catch the two A1 replicates swapped, which is '
            'the error it was written for')
else:
 bad = probe

print('divergences: %d' % len(bad))
for b in bad:
 print(' -', b)
sys.exit(1 if bad else 0)
