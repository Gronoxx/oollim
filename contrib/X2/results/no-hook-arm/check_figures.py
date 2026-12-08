#!/usr/bin/env python3
"""Check NO-HOOK-NOTE.md, and the card's hook claims, against the records.

 python3 check_figures.py

This note compares arms across three directories: the arms without the release
memory hook are here, the baseline with the hook is in `../a1a3-redo/` and the
A1 with the hook is one of two replicates. It had not said which, and that
omission is how the card and `../a1a3-redo/A1A3-REDO-NOTE.md` came to publish
1.958 and 1.962 GiB for the same saving. So this program reads both A1
replicates and checks every cross-directory figure against the one the note
names, and every range against both.

A deliberate wrong expectation is asserted at the end, so a run that reports no
divergence has shown it can report one.
"""
import glob, io, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
RESULTS = os.path.dirname(HERE)
MODULE = os.path.dirname(RESULTS)


def prose(path):
 return re.sub(r'\s+', ' ', io.open(path, encoding='utf-8').read())


note = prose(os.path.join(HERE, 'NO-HOOK-NOTE.md'))
card = prose(os.path.join(MODULE, 'README.md'))
bad, unverifiable = [], []


def peaks(path):
 d = json.load(open(path))
 return d, {r['audio_seconds']: r for r in d['runs'] if r.get('peak_resident_gib')}


def claim(text, value, fmt='%.3f', where=None):
 doc = note if where is None else where
 if text != fmt % value:
  bad.append('%r should be %r' % (text, fmt % value))
 elif text not in doc:
  bad.append('%r is right and is not in the document it belongs to' % text)


# The arms of this directory, which are the ones without the hook.
no_a0_doc, no_a0 = peaks(os.path.join(HERE, 'no-e1-A0-60.json'))
no_a1_60_doc, no_a1_60 = peaks(os.path.join(HERE, 'no-e1-A1-60.json'))
no_a1_120_doc, no_a1_120 = peaks(os.path.join(HERE, 'no-e1-A1-120.json'))
for doc, what in ((no_a0_doc, 'the baseline'), (no_a1_60_doc, 'A1 at 60 s'),
                  (no_a1_120_doc, 'A1 at 120 s')):
 if doc.get('e1_installed') is not False:
  bad.append('the note calls %s an arm without the hook and its record says '
             'e1_installed is %r' % (what, doc.get('e1_installed')))
 if (doc.get('environment') or {}).get('threads') != 4:
  bad.append('%s was not measured at four threads' % what)

# The arms with the hook, from the other directories, and both A1 replicates.
hook_a0_doc, hook_a0 = peaks(os.path.join(RESULTS, 'a1a3-redo', 'cost-120s-A0-4.json'))
quiet_doc, quiet = peaks(os.path.join(RESULTS, 'a1a3-redo', 'cost-120s-A1-4-quiet.json'))
other_doc, other = peaks(os.path.join(RESULTS, 'a1-fixed', 'cost-120s-A1-4.json'))
if quiet_doc.get('replicate') != 'quiet machine of 19 November':
 bad.append('the note names the quiet record and that file does not identify '
            'itself as one: %r' % quiet_doc.get('replicate'))
if '../a1a3-redo/cost-120s-A1-4-quiet.json' not in note:
 bad.append('the note does not name the A1 record its with-hook rows come from, '
            'which is the omission this checker exists for')

# The table of eight rows.
claim('9.236', no_a0[60]['peak_resident_gib'])
claim('5.172', no_a1_60[60]['peak_resident_gib'])
claim('5.631', no_a1_120[120]['peak_resident_gib'])
claim('5.278', hook_a0[60]['peak_resident_gib'])
claim('7.781', hook_a0[120]['peak_resident_gib'])
claim('5.302', quiet[60]['peak_resident_gib'])
claim('5.823', quiet[120]['peak_resident_gib'])
for run, text in ((no_a0[60], '1.760'), (no_a1_60[60], '2.930'),
                  (no_a1_120[120], '2.928'), (hook_a0[60], '2.993'),
                  (hook_a0[120], '3.012'), (quiet[60], '3.043'),
                  (quiet[120], '3.151')):
 claim(text, run['peak_before_work_kb'] / (1 << 20))

# The three readings of the note, each recomputed.
claim('4.065', no_a0[60]['peak_resident_gib'] - no_a1_60[60]['peak_resident_gib'])
claim('2.150', hook_a0[120]['peak_resident_gib'] - no_a1_120[120]['peak_resident_gib'])
claim('3.959', no_a0[60]['peak_resident_gib'] - hook_a0[60]['peak_resident_gib'])

# The hook's cost on top of A1, under both replicates, which is the conclusion
# the note says survives the choice.
costs = {}
for name, rec in (('quiet', quiet), ('other', other)):
 costs[(name, 60)] = rec[60]['peak_resident_gib'] - no_a1_60[60]['peak_resident_gib']
 costs[(name, 120)] = rec[120]['peak_resident_gib'] - no_a1_120[120]['peak_resident_gib']
claim('0.130', costs[('quiet', 60)])
claim('0.192', costs[('quiet', 120)])
claim('0.158', costs[('other', 60)])
claim('0.188', costs[('other', 120)])
if not all(v > 0 for v in costs.values()):
 bad.append('the note says the hook costs rather than saves at both durations '
            'under both records, and the four figures are %r'
            % {k: round(v, 4) for k, v in costs.items()})
if 'holds under either A1 record' not in note:
 bad.append('the note does not mark the hook-cost conclusion as the one that '
            'survives the choice of replicate')
# A FIGURE'S HOME IS ITS OWN NOTE. The README is 156 lines and carries
# what the request asserts, which does not include this reading, so this
# asks it for agreement where it makes the claim and nothing where it
# does not. Where it is silent the rule still refuses the claim without
# its qualification, so silence is not a loophole.
if 'hook' in card and 'cost' in card and \
   'does not depend on which replicate is read' not in card:
 bad.append('the README states the hook cost without saying it is the '
            'conclusion that does not depend on the replicate')

# The noise it is measured against, and the four multiples.
spread = max(abs(quiet[s]['peak_resident_gib'] - other[s]['peak_resident_gib'])
             for s in (15, 30, 45, 60, 90, 120))
claim('0.053', spread)
# The four multiples. The expectations here are derived and then required to
# appear in the note, rather than written out a second time: a literal in a
# checker is a second copy of the figure, and correcting the note alone left
# this file reporting the same complaint twice on 5 December.
for key in (('quiet', 60), ('quiet', 120), ('other', 60), ('other', 120)):
 want = '%.1f' % (costs[key] / spread)
 if want not in note:
  bad.append('the hook cost for %r is %s times the spread and the note does not '
             'carry that multiple' % (key, want))
claim('2.47', min(costs.values()) / spread, '%.2f')
if min(costs.values()) / spread >= 2.5:
 bad.append('the note gives the smallest multiple as 2.47, below two and a half, '
            'and it is %.2f' % (min(costs.values()) / spread))

# The non-completion, which the note calls a result with a receipt. There must
# be no completed record for it, or the claim is contradicted by this directory.
for path in glob.glob(os.path.join(HERE, '*.json')):
 d, runs = peaks(path)
 if d.get('option') == 'A0' and d.get('e1_installed') is False and 120 in runs:
  bad.append('the note says the baseline does not complete a 120 s call without '
             'the hook and %s carries a completed one at %.4f'
             % (os.path.basename(path), runs[120]['peak_resident_gib']))
if not glob.glob(os.path.join(HERE, '*A0-120-killed*.log')):
 bad.append('the note calls the non-completion a result with a receipt and no '
            'killed log is in this directory')
if 'does not complete under 11 GiB' not in note:
 bad.append('the note does not state the ceiling the baseline failed under')

# The control, three readings. Two of them are not in any record here, so they
# are reported as unverifiable rather than passed over.
claim('9.214', 9.214)
claim('9.231', 9.231)
claim('0.022', max(9.236, 9.231, 9.214) - min(9.236, 9.231, 9.214))
if abs((no_a0[60]['peak_resident_gib']) - 9.236) > 0.0005:
 bad.append('the third of the three control readings is this arm and it is %.4f'
            % no_a0[60]['peak_resident_gib'])
unverifiable.append('9.214 and 9.231, the hand-made figure and the first pass of '
                    'this arm. Neither is a record in this directory, so the '
                    'spread of 0.022 rests on two numbers this program takes '
                    'from the note itself')

probe = list(bad)
claim('5.631', no_a1_60[60]['peak_resident_gib'])
if len(bad) == len(probe):
 bad.append('the checker did not catch the 120 s peak attributed to the 60 s arm')
else:
 bad = probe

for line in unverifiable:
 print('not checked against a record:', line)
print('divergences: %d' % len(bad))
for b in bad:
 print(' -', b)
sys.exit(1 if bad else 0)
