#!/usr/bin/env python3
"""Check every figure of RETAKE-NOTE.md against the records it came from.

 python3 check_figures.py

`verdict.json` already applies the seven predictions. This is a different
question: whether the prose of the note, which is what a reader reads, says what
the records say. Those are not the same check, and on 5 December 2026 the same
kind of program found three wrong figures in another test note on its first run,
each a difference taken between two already rounded values.

Each figure is recomputed from the retake records and their configuration 2
counterparts, and is also required to appear verbatim in the note. The last
block attributes a peak to the wrong arm on purpose, so a run that reports no
divergence has shown it can report one.

What this cannot check, stated so that a reader does not take silence for
verification:

- the 2.627 GiB the machine held in swap when the no-ceiling arm ended, and the
  5.473 GiB of mapped weights. Neither is in any record. The first was read from
  `/proc/meminfo` during the window and is in `WINDOW-DIARY.md`, the second
  belongs to an earlier measurement of this module.
- the wall clock of each arm, which is in `retake.log` as timestamps rather than
  in the records.
"""
import io, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
RESULTS = os.path.dirname(HERE)
note = io.open(os.path.join(HERE, 'RETAKE-NOTE.md'), encoding='utf-8').read()
verdict = json.load(open(os.path.join(HERE, 'verdict.json')))
bad = []

# Each arm beside the configuration 2 record it is a retake of. The pairing is by
# option and replicate, never by option alone: an aggregate grouped by option and
# duration pools the arm without E1 with the arms that have it.
PAIRS = {
    ('A0', ''): ('cost-A0.json', 'a0-baseline-2026-12-02/cost-A0.json'),
    ('A0', 'b'): ('cost-A0-b.json', 'a0-baseline-2026-12-02/cost-A0-b.json'),
    ('A0', 'no-e1'): ('cost-A0-no-e1.json', 'ladders-2026-12-02/cost-A0-no-e1.json'),
    ('A0', 'no-ceiling'): ('cost-A0-no-ceiling.json',
                           'a0-baseline-2026-12-02/cost-A0-no-ceiling.json'),
    ('A1', ''): ('cost-A1.json', 'ladders-2026-12-02/cost-A1.json'),
    ('A1', 'b'): ('cost-A1-b.json', 'ladders-2026-12-02/cost-A1-b.json'),
    ('A3', ''): ('cost-A3.json', 'ladders-2026-12-02/cost-A3.json'),
    ('A3', 'b'): ('cost-A3-b.json', 'ladders-2026-12-02/cost-A3-b.json'),
}


def load(path, base):
 return json.load(open(os.path.join(base, path)))


def ladder(record):
 """Each completed duration of one record, by its seconds."""
 out = {}
 for run in record['runs']:
  if run.get('peak_resident_gib') is not None and run.get('audio_seconds'):
   out[run['audio_seconds']] = run
 return out


new = {k: ladder(load(v[0], HERE)) for k, v in PAIRS.items()}
old = {k: ladder(load(v[1], RESULTS)) for k, v in PAIRS.items()}
env = {k: load(v[0], HERE).get('environment', {}) for k, v in PAIRS.items()}
swap_denied = load('cost-A0-no-ceiling-swap-denied.json', HERE)
redo = load('cost-A0-no-ceiling-swap-denied-30s-redo.json', HERE)


def claim(text, value, fmt='%.3f'):
 if text != fmt % value:
  bad.append('%r should be %r' % (text, fmt % value))
 if text not in note:
  bad.append('%r is not in the note' % text)


def peak(side, arm, seconds):
 return (new if side == 'new' else old)[arm][seconds]['peak_resident_gib']


def rate(side, arm, seconds):
 return (new if side == 'new' else old)[arm][seconds]['seconds_per_minute_of_audio']


# Prediction 1, the one everything else rests on, read from the verdict and
# recounted from the records rather than taken from it.
digests = 0
for arm in PAIRS:
 for secs, run in new[arm].items():
  if secs in old[arm]:
   if run.get('vector_sha256') != old[arm][secs].get('vector_sha256'):
    bad.append('the %r arm differs at %d s, so prediction 1 does not hold'
               % (arm, secs))
   digests += 1
if digests != 46:
 bad.append('46 paired durations were compared in the note and there are %d' % digests)
if '46 of 46' not in note:
 bad.append("'46 of 46' is not in the note")

# The release arm at 120 s, both hosts, which carries the eligibility verdict.
for text, side, arm in (('8.228', 'new', ('A0', '')), ('8.240', 'new', ('A0', 'b')),
                        ('8.257', 'old', ('A0', '')), ('8.225', 'old', ('A0', 'b')),
                        ('8.241', 'old', ('A0', 'no-ceiling'))):
 claim(text, peak(side, arm, 120))
claim('8.209', swap_denied['runs'][-1]['peak_resident_gib'])
if swap_denied['runs'][-1]['audio_seconds'] != 120:
 bad.append('the last duration of the swap-denied arm is %r and not 120 s'
            % swap_denied['runs'][-1]['audio_seconds'])
for arm, text in ((('A0', ''), '8.228'), (('A0', 'b'), '8.240')):
 if peak('new', arm, 120) <= 8.0:
  bad.append('the note says the release arm stays above 8.0000 GiB and %r reads '
             '%s' % (arm, text))

# The arm closest to the ceiling, where the note rests its claim of reproduction.
claim('9.351', peak('new', ('A0', 'no-e1'), 60))
claim('9.354', peak('old', ('A0', 'no-e1'), 60))
ceiling = int(env[('A0', '')]['cgroup_memory_max']) / (1 << 30)
claim('85', peak('new', ('A0', 'no-e1'), 60) / ceiling * 100, '%.0f')

# A3 and A1 at 120 s, the two eligibility verdicts.
for text, side, arm in (('8.996', 'new', ('A3', '')), ('9.160', 'new', ('A3', 'b')),
                        ('9.010', 'old', ('A3', '')), ('9.014', 'old', ('A3', 'b')),
                        ('5.805', 'new', ('A1', '')), ('6.001', 'new', ('A1', 'b')),
                        ('5.850', 'old', ('A1', '')), ('6.042', 'old', ('A1', 'b'))):
 claim(text, peak(side, arm, 120))
for arm in (('A3', ''), ('A3', 'b')):
 if peak('new', arm, 120) <= 8.0:
  bad.append('the note says A3 stays above 8.0000 GiB and %r does not' % (arm,))
for arm in (('A1', ''), ('A1', 'b')):
 if peak('new', arm, 120) >= 7.4506:
  bad.append('the note says A1 stays under 7.4506 GiB and %r does not' % (arm,))

# The arm the protocol under-specified, and the deltas that diagnose it.
claim('7.708', peak('new', ('A0', 'no-ceiling'), 120))
if peak('new', ('A0', 'no-ceiling'), 120) >= 8.0:
 bad.append('the note says that arm read below 8.0000 GiB and it did not')
claim('0.032', peak('old', ('A0', 'no-ceiling'), 120)
      - swap_denied['runs'][-1]['peak_resident_gib'])


def work(run):
 return (run['peak_resident_kb'] - run['peak_before_work_kb']) / (1 << 20)


claim('5.181', work(old[('A0', 'no-ceiling')][120]))
claim('5.062', work(old[('A0', 'b')][120]))
claim('5.115', work(new[('A0', 'b')][120]))
claim('4.403', work(new[('A0', 'no-ceiling')][120]))
low = work(new[('A0', 'no-ceiling')][120])
claim('0.66', min(spread_work := [work(old[('A0', 'no-ceiling')][120]),
                                  work(old[('A0', 'b')][120]),
                                  work(new[('A0', 'b')][120])]) - low, '%.2f')
claim('0.78', max(spread_work) - low, '%.2f')
claim('0.12', max(spread_work) - min(spread_work), '%.2f')
claim('6.086', peak('new', ('A0', 'no-ceiling'), 90))
gap = abs(peak('new', ('A0', 'no-ceiling'), 90) - peak('old', ('A0', 'no-ceiling'), 90))
if gap > 1e-4:
 bad.append('the note says the 90 s peaks agree to within 0.0001 GiB and they '
            'differ by %.6f' % gap)
if gap == 0:
 bad.append('the note says the 90 s peaks agree to within 0.0001 GiB rather than '
            'exactly, and they are exactly equal, so the note understates it')
# The swap condition of each arm, which is the whole point of the section.
if env[('A0', 'no-ceiling')].get('cgroup_memory_swap_max') != 'max':
 bad.append('the note says swap was permitted in that arm and the record says %r'
            % env[('A0', 'no-ceiling')].get('cgroup_memory_swap_max'))
if swap_denied['environment'].get('cgroup_memory_swap_max') != '0':
 bad.append('the note says swap was denied in the added arm and the record says %r'
            % swap_denied['environment'].get('cgroup_memory_swap_max'))
if swap_denied['environment'].get('cgroup_memory_max') != 'max':
 bad.append('the added arm is supposed to have no memory ceiling and the record '
            'says %r' % swap_denied['environment'].get('cgroup_memory_max'))
for arm in (('A0', ''), ('A0', 'b'), ('A1', ''), ('A1', 'b'), ('A3', ''), ('A3', 'b')):
 if env[arm].get('cgroup_memory_swap_max') != '0':
  bad.append('%r was measured with swap %r and the note says denied'
             % (arm, env[arm].get('cgroup_memory_swap_max')))
# And the counterparts carry no swap field at all, which is why the note says the
# condition had to be read from prose.
for arm, (_, oldpath) in PAIRS.items():
 if 'cgroup_memory_swap_max' in load(oldpath, RESULTS).get('environment', {}):
  bad.append('the note says no configuration 2 record carries the swap cap and '
             '%s does' % oldpath)

# Prediction 5, the two failures and the spread the note puts beside them.
claim('0.284', peak('new', ('A3', ''), 90) - peak('old', ('A3', ''), 90))
claim('0.146', peak('new', ('A3', 'b'), 120) - peak('old', ('A3', 'b'), 120))
claim('7.247', peak('new', ('A3', ''), 90))
claim('6.964', peak('old', ('A3', ''), 90))
claim('0.098', abs(peak('old', ('A3', 'b'), 90) - peak('old', ('A3', ''), 90)))
claim('0.131', abs(peak('new', ('A3', 'b'), 90) - peak('new', ('A3', ''), 90)))
higher = [(arm, secs) for arm in PAIRS for secs in new[arm]
          if secs in old[arm] and peak('new', arm, secs) - peak('old', arm, secs) > 0.1]
if sorted(higher) != sorted([(('A3', ''), 90), (('A3', 'b'), 120)]):
 bad.append('the note says 2 of 46 pairs read higher by more than 0.1 GiB and the '
            'records give %r' % sorted(higher))
if 'Forty four of the 46 pairs hold' not in note:
 bad.append('the note does not say that 44 of the 46 pairs hold')

# Prediction 6, where the note's claim is about direction and not only count.
outside = []
for arm in PAIRS:
 for secs in new[arm]:
  if secs in old[arm]:
   change = (rate('new', arm, secs) / rate('old', arm, secs) - 1) * 100
   if abs(change) > 10:
    outside.append(change)
if len(outside) != 23:
 bad.append('the note says 23 of 46 rates fall outside the band and the records '
            'give %d' % len(outside))
negative = [x for x in outside if x < 0]
if len(negative) != 22:
 bad.append('the note says 22 of the 23 are negative and %d are' % len(negative))
claim('-10.2', max(negative), '%+.1f')
claim('-19.4', min(negative), '%+.1f')
claim('+13.1', max(outside), '%+.1f')
if len([x for x in outside if x > 0]) != 1:
 bad.append('the note says one of the 23 is positive and %d are'
            % len([x for x in outside if x > 0]))

# The cold page cache, read in the order the arms ran rather than by name.
fifteens = re.findall(r'^\d\d:\d\d:\d\d A\d\s+15 s\s+peak [\d.]+ GiB\s+[\d.]+ s\s+([\d.]+)',
                      io.open(os.path.join(HERE, 'retake.log'), encoding='utf-8').read(),
                      re.M)
if [float(x) for x in fifteens[:3]] != [158.7, 159.0, 131.5]:
 bad.append('the note gives the first 15 s rates of the log as 158.7, 159.0 and '
            '131.5 and the log gives %r' % fifteens[:3])
for text in ('187.4', '163.2', '158.7', '159.0', '131.5'):
 if text not in note:
  bad.append('%r is not in the note' % text)

# The memory of the two hosts, which the note states as a difference.
claim('7.85', 23.37 - 15.52, '%.2f')

# The redone duration, and the honesty of calling it not comparable.
claim('5.364', redo['runs'][0]['peak_resident_gib'])
claim('5.169', [r for r in swap_denied['runs'] if r.get('audio_seconds') == 30
                ][0]['peak_resident_gib'])
if redo['runs'][0]['audio_seconds'] != 30 or len(redo['runs']) != 1:
 bad.append('the redo is supposed to be one duration of 30 s and the record has '
            '%d run(s)' % len(redo['runs']))
if not redo.get('durations_missing', {}).get('reason'):
 bad.append('the redo record carries no reason for its missing durations, which '
            'the completeness guard requires')
if sorted(redo['durations_missing']['durations']) != [15, 45, 60, 90, 120]:
 bad.append('the redo declares %r missing and it measured only 30 s'
            % redo['durations_missing']['durations'])
durations = sum(len(new[arm]) for arm in PAIRS) + len(swap_denied['runs']) + 1
if durations != 53:
 bad.append('the note says 53 measured durations and the records hold %d' % durations)
confirmation = load('cost-A0-not-a-measurement.json', HERE)
if len(confirmation['runs']) != 1:
 bad.append('the confirmation pass is supposed to be one duration and has %d'
            % len(confirmation['runs']))
if 'not-a-measurement' not in str(confirmation.get('replicate', '')):
 bad.append('the confirmation pass does not say in its own replicate that it is '
            'not a measurement')

# The verdict file and the note have to agree on which predictions failed.
failed = sorted(verdict['failed'])
if failed != [4, 5, 6]:
 bad.append('verdict.json says predictions %r failed and the note says 4, 5 and 6'
            % failed)
held = sum(1 for p in verdict['predictions'] if p['held'])
if held != 4:
 bad.append('verdict.json holds %d predictions and the note says four' % held)
for n in failed:
 if '| %d |' % n not in note:
  bad.append('prediction %d is not in the table of the note' % n)

probe = list(bad)
claim('8.228', peak('new', ('A0', 'b'), 120))
if len(bad) == len(probe):
 bad.append('the checker did not catch a peak attributed to the wrong replicate')
else:
 bad = probe

print('divergences: %d' % len(bad))
for b in bad:
 print(' -', b)
sys.exit(1 if bad else 0)
