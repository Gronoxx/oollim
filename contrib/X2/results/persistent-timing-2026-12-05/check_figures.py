#!/usr/bin/env python3
"""Check PERSISTENT-TIMING-NOTE.md against persistent-timing.json.

 python3 check_figures.py [--manifest <the X4 train-features manifest.json>]

The derived figures of the note, the rate per minute of audio and the
correlation between duration and time, are not in the record: the record carries
no audio duration. They are recomputed when the manifest is given and reported
as skipped when it is not, rather than passing silently, since the note's
argument for why that rate must not go in the ladder table rests on them.

A deliberate wrong expectation is asserted at the end, so a run that reports no
divergence has shown it can report one.
"""
import argparse, io, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
d = json.load(open(os.path.join(HERE, 'persistent-timing.json')))
note = re.sub(r'\s+', ' ', io.open(os.path.join(HERE, 'PERSISTENT-TIMING-NOTE.md'),
                                  encoding='utf-8').read())
ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
ap.add_argument('--manifest')
a = ap.parse_args()
bad, skipped = [], []
s = d['all_seconds']


def claim(text, value, fmt='%.3f'):
 if text != fmt % value:
  bad.append('%r should be %r' % (text, fmt % value))
 elif text not in note:
  bad.append('%r is right and is not in the note' % text)


# The three times of the table, recomputed from all_seconds rather than read
# from the fields beside them, so a field that disagreed with the series it is
# a summary of would show.
claim('73.147', s[0])
claim('7.534', sum(s[1:]) / len(s[1:]))
claim('10.814', sum(s) / len(s))
claim('6.584', min(s[1:]))
claim('9.544', max(s[1:]))
for field, value in (('first_utterance_seconds', s[0]),
                     ('seconds_per_utterance_after_the_first',
                      sum(s[1:]) / len(s[1:])),
                     ('seconds_per_utterance_including_the_first',
                      sum(s) / len(s))):
 if abs(d[field] - value) > 1e-9:
  bad.append('%s reads %r and the series it summarises gives %r'
             % (field, d[field], value))
if d['utterances'] != len(s) or len(s) != 20:
 bad.append('the note says 20 utterances and the record has %d times for %r'
            % (len(s), d['utterances']))
claim('65.6', s[0] - sum(s[1:]) / len(s[1:]), '%.1f')
claim('9.7', s[0] / (sum(s[1:]) / len(s[1:])), '%.1f')

# The control. The note calls the persistence record the control and a run that
# avoided no build is what the tool refuses.
r = d['persistent_record']
for text, value in (('38', r['builds_avoided']), ('2', r['builds_done']),
                    ('19', r['phonetic_builds_avoided']),
                    ('1', r['phonetic_builds_done'])):
 if text != str(value):
  bad.append('the note says %s where the record gives %r' % (text, value))
if r['builds_avoided'] != 2 * (len(s) - 1):
 bad.append('the note says every build after the first was avoided, which is '
            '%d for two encoders over %d utterances, and the record says %d'
            % (2 * (len(s) - 1), len(s), r['builds_avoided']))
if r['phonetic_builds_avoided'] != len(s) - 1:
 bad.append('the note says every phonetic build after the first was avoided and '
            'the record says %d of %d' % (r['phonetic_builds_avoided'], len(s) - 1))

# The release re-hashes on every call, which the note says is inside the figure.
if d['verify_once']['enabled']:
 bad.append('the note says the re-hash of the phonetic weights is inside the '
            'per-utterance figure and the record says verify_once was on')
if '2.2 GiB phonetic re-hash is inside' not in note:
 bad.append('the note does not say the re-hash is inside the figure')

# The machine, which the note calls part of the figure rather than a footnote.
mb, ma = d['machine_before'], d['machine_after']
def grouped(text, value):
 """A figure the note writes with a thousands separator."""
 want = format(round(value, 1), ',')
 if text != want:
  bad.append('%r should be %r' % (text, want))
 elif text not in note:
  bad.append('%r is right and is not in the note' % text)


grouped('2,214.7', mb['swap_in_use_mib'])
grouped('2,852.6', ma['swap_in_use_mib'])
claim('638', ma['swap_in_use_mib'] - mb['swap_in_use_mib'], '%.0f')
if ma['memory_available_without_us_gib'] <= mb['memory_available_without_us_gib']:
 bad.append('the note says the memory available without us rose across the run, '
            'which is what makes the paging other processes rather than ours, '
            'and it went from %.3f to %.3f'
            % (mb['memory_available_without_us_gib'],
               ma['memory_available_without_us_gib']))
claim('11.446', mb['memory_available_without_us_gib'])
claim('12.427', ma['memory_available_without_us_gib'])
if not d.get('card_was_idle_before_and_after'):
 bad.append('the note says the card was idle at both ends and the record does not')
if not d.get('times_are_for_this_host'):
 bad.append('the record does not assert that its times belong to this host, '
            'which the note relies on')
if d['threads'] != 4:
 bad.append('the note says 4 threads and the record says %r' % d['threads'])
if d.get('option', 'A0') != 'A0':
 bad.append('the note reports the release option and the record says %r'
            % d.get('option'))

# The derived figures, which are the note's reason for keeping this out of the
# ladder table. Without the manifest they are not checked and that is said.
if a.manifest:
 rows = {r['recording_id']: r for r in json.load(open(a.manifest))['rows']}
 missing = [i for i in d['recording_ids'] if i not in rows]
 if missing:
  bad.append('%d of the recording ids of this run are not in the given '
             'manifest, for example %r, so it is not the manifest that was read'
             % (len(missing), missing[:2]))
 else:
  durs = [rows[i]['duration_s'] for i in d['recording_ids']]
  claim('152.66', sum(s[1:]) / (sum(durs[1:]) / 60), '%.2f')
  claim('1.66', min(durs), '%.2f')
  claim('3.48', max(durs), '%.2f')
  n = len(durs) - 1
  x, y = durs[1:], s[1:]
  mx, my = sum(x) / n, sum(y) / n
  cov = sum((p - mx) * (q - my) for p, q in zip(x, y))
  sx = sum((p - mx) ** 2 for p in x) ** 0.5
  sy = sum((q - my) ** 2 for q in y) ** 0.5
  rho = cov / (sx * sy)
  claim('0.62', rho, '%.2f')
  claim('39', rho ** 2 * 100, '%.0f')
  claim('61', (1 - rho ** 2) * 100, '%.0f')
  if rho ** 2 > 0.5:
   bad.append('the note argues that fixed per-call work accounts for most of '
              'the variation and duration explains %.0f per cent of it'
              % (rho ** 2 * 100))
else:
 skipped.append('the rate per minute of audio, the duration range and the '
                'correlation, which need --manifest')

if 'labelled derived rather than measured' not in note:
 bad.append('the note gives a rate per minute of audio without marking it '
            'derived, and the record carries no duration at all')
if 'no option' not in note:
 bad.append('the note does not record that the tool timed the release because '
            'it installs no option, which is what is still owed')

# The replicate taken an hour later on a quiet machine, which corrected this
# file's own first-utterance figure. Its record is the authority for what this
# note may now quote, and the two readings are checked against each other here
# rather than in two places.
_rep = os.path.join(os.path.dirname(HERE),
                    'persistent-timing-a0-replicate-2026-12-05',
                    'persistent-timing.json')
_card_path = os.path.join(os.path.dirname(os.path.dirname(HERE)), 'README.md')
card = re.sub(r'\s+', ' ', io.open(_card_path, encoding='utf-8').read())
if not os.path.exists(_rep):
 bad.append('this note quotes a quiet replicate as the correction of its own '
            'first-utterance figure and that record is not at %s' % _rep)
else:
 rep = json.load(open(_rep))
 if rep['recording_ids'] != d['recording_ids']:
  bad.append('the note compares the two readings utterance for utterance and '
             'they are not the same recordings')
 if rep.get('option') != 'A0':
  bad.append('the replicate is quoted as the release and its option is %r'
             % rep.get('option'))
 # Derived and then required to appear, never written out here as well. A
 # literal expectation in a checker is a second copy of the figure: the first
 # version of this block held '46.648' and reported its own rounding as a
 # divergence in the note, the third time that happened on 5 December.
 rate_moved = (d['seconds_per_utterance_after_the_first']
               / rep['seconds_per_utterance_after_the_first'] - 1) * 100
 for value, fmt, what in (
   (rep['first_utterance_seconds'], '%.3f', 'the quiet first utterance'),
   (rep['seconds_per_utterance_after_the_first'], '%.3f', 'the quiet rate'),
   (d['first_utterance_seconds'] - rep['first_utterance_seconds'], '%.2f',
    'how much the first utterance moved'),
   (d['seconds_per_utterance_after_the_first']
    - rep['seconds_per_utterance_after_the_first'], '%.3f',
    'how much the rate moved'),
   ((d['first_utterance_seconds'] / rep['first_utterance_seconds'] - 1) * 100,
    '%.1f', 'the first utterance as a percentage'),
   (rate_moved, '%.1f', 'the rate as a percentage'),
   (rep['first_utterance_seconds']
    / rep['seconds_per_utterance_after_the_first'], '%.1f',
    'the quiet ratio of first to steady'),
   (rep['first_utterance_seconds']
    - rep['seconds_per_utterance_after_the_first'], '%.1f',
    'the most the builds can cost'),
   ((d['first_utterance_seconds'] - rep['first_utterance_seconds'])
    / d['first_utterance_seconds'] * 100, '%.0f',
    'the share of the first reading that was the machine')):
  want = fmt % value
  if want not in note:
   bad.append('%s is %s and the note does not carry it' % (what, want))
 moved = ((d['first_utterance_seconds'] - rep['first_utterance_seconds'])
          / d['first_utterance_seconds'] * 100)
 # The point of the correction: the startup cost moved by far more than the rate.
 if not abs(moved) > 10 * abs(rate_moved):
  bad.append('the note says a startup cost survives nothing where a steady rate '
             'survives a dirty machine, and the two moved by comparable amounts')
 # A FIGURE'S HOME IS ITS OWN NOTE. The README is 156 lines and carries
 # what the request asserts, which does not include this reading, so this
 # asks it for agreement where it makes the claim and nothing where it
 # does not. Where it is silent the rule still refuses the claim without
 # its qualification, so silence is not a loophole.
 body = card.split('## Changelog')[0]
 if 'first-utterance' in body and '46.65' not in body:
  bad.append('the README speaks of the first-utterance cost and does not quote '
             'the quiet figure of this reading')
 # The superseded figure may stay in the body, because the card explains the
 # correction there, but never without the correction beside it. A first version
 # of this check forbade it outright and flagged the explanation itself, the
 # same mistake made in the a1a3-redo checker on the same day.
 if '73.147' in body and '26.50 s of that' not in body:
  bad.append('the card names the superseded first-utterance figure without the '
             'sentence that says how much of it was the machine, so a reader '
             'meets the old number with nothing to correct it')

probe = list(bad)
claim('7.534', s[0])
if len(bad) == len(probe):
 bad.append('the checker did not catch the first utterance put in place of the '
            'mean of the rest')
else:
 bad = probe

for line in skipped:
 print('not checked:', line)
print('divergences: %d' % len(bad))
for b in bad:
 print(' -', b)
sys.exit(1 if bad else 0)
