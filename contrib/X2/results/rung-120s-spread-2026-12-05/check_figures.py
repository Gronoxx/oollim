#!/usr/bin/env python3
"""Check RUNG-SPREAD-NOTE.md against census.json, and the census against the records.

 python3 check_figures.py

Two layers, because this note's whole content is a census and a census that drifts
from the records it summarises is worse than no census:

- the census is rebuilt from the records in memory and compared with the stored
  file, so a record added or changed later makes this fail rather than pass on a
  stale summary;
- every figure of the note is derived from the census and required to appear in
  the prose, with no literal expectation written here.

A deliberate wrong expectation is asserted at the end, so a run that reports no
divergence has shown it can report one.
"""
import glob, importlib.util, io, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
RESULTS = os.path.dirname(HERE)
MODULE = os.path.dirname(RESULTS)
TARGET = 8.0          # the memory target of this module, in GiB
bad = []


def prose(path):
 return re.sub(r'\s+', ' ', io.open(path, encoding='utf-8').read())


def optional_prose(path, what):
 """A document this tree may not carry.

 NOT EVERY TREE CARRIES EVERY DOCUMENT. A program that opens one by name dies
 with FileNotFoundError on a tree without it, before checking anything. It is
 read when it is there and its absence is reported, because a figure that only
 that document states goes unchecked when it is gone, and that is a fact about
 the run and not a pass.
 """
 if not os.path.exists(path):
  print('note: %s is not in this tree, so a figure stated only there is '
        'unchecked by this run' % what)
  return ''
 return prose(path)


note = prose(os.path.join(HERE, 'RUNG-SPREAD-NOTE.md'))
# The text of the request itself is not in every tree, so its path is given
# as an argument. Without one the two rules that read it say they did not run.
DRAFT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(MODULE, 'absent.md')
draft = optional_prose(DRAFT, 'the text of the request')
card = prose(os.path.join(MODULE, 'README.md'))
stored = json.load(open(os.path.join(HERE, 'census.json')))

# Layer one: the census against the records, by running the builder again. THE
# RECORDS ARE NOT ALL ON THE PUBLISHED BRANCH. This census is built by reading
# every json file under results/, three hundred of them, and the published
# branch carries the directories the card names rather than every run the
# module ever took. census.json is committed beside this program and holds what
# those files said, including how many were scanned. Where they are all there
# the census is rebuilt and required to agree, so a stale census is a refusal.
# Where they are not, the census is the answer and this run says so, which is
# the difference between a figure a reader cannot rebuild and a figure nobody
# can.
here_now = len(glob.glob(os.path.join(os.path.dirname(HERE), '**', '*.json'),
                         recursive=True))
expected = stored.get('records_read')
if expected is None:
 bad.append('census.json holds no records_read, so there is no way to tell a '
            'tree that cannot rebuild it from a tree whose records went '
            'missing. Rebuild it with build_census.py.')
elif here_now >= expected:
 spec = importlib.util.spec_from_file_location('build_census',
                                               os.path.join(HERE, 'build_census.py'))
 builder = importlib.util.module_from_spec(spec)
 spec.loader.exec_module(builder)
 import contextlib
 buf = io.StringIO()
 with contextlib.redirect_stdout(buf):
  builder.main()
 fresh = json.loads(buf.getvalue())
 if fresh['by_option'] != stored['by_option']:
  bad.append('census.json no longer matches the records: stored %r against %r'
             % (stored['by_option'], fresh['by_option']))
 if len(fresh['readings']) != len(stored['readings']):
  bad.append('the census holds %d readings and the records now give %d'
             % (len(stored['readings']), len(fresh['readings'])))
 # THE COUNTS BY MACHINE, REBUILT WHERE THE MACHINE CAN BE READ. They are the
 # two fields of the census that depend on the host the builder runs on, and
 # until this comparison they were the one part of the census a rebuild never
 # checked. On a machine with no /proc/cpuinfo the builder writes them as null
 # with the reason, this run prints that reason and skips this comparison
 # alone, and the figures of the note are still required to match the committed
 # census below.
 if fresh['hosts_in_the_headline_tier'] is None:
  print('note: %s' % fresh['what_the_host_counts_mean'])
 else:
  for field in ('hosts_in_the_headline_tier', 'hosts_in_that_wider_tier'):
   if fresh[field] != stored[field]:
    bad.append('the census %s is %r and the records now give %r'
               % (field, stored[field], fresh[field]))
else:
 print('note: this tree holds %d of the %d json records this census was built '
       'from, so it was not rebuilt here and census.json is what the figures '
       'below are checked against. The records are on the evidence branch of '
       'this module.' % (here_now, expected))
if not stored['all_readings_use_the_same_recording']:
 bad.append('the note rests on every reading using the same 120 s recording and '
            'the census says they do not')

summary = stored['by_option']


def shown(value, fmt, what, where=None):
 want = fmt % value
 if want not in (note if where is None else where):
  bad.append('%s is %s and the document does not carry it' % (what, want))


# Layer two: the note's table and claims, all derived.
for option in ('A0', 'A1', 'A3'):
 s = summary[option]
 shown(s['readings'], '%d', '%s reading count' % option)
 shown(s['lowest'], '%.3f', '%s lowest' % option)
 shown(s['highest'], '%.3f', '%s highest' % option)
 shown(s['spread'], '%.3f', '%s spread' % option)
# Which arm has the widest spread is derived and the note has to name it. The
# first version asserted A3 > A0 > A1, which was the ordering of the census as it
# stood on the morning of 5 December and stopped being true when three readings
# taken with swap permitted were dropped from it.
widest = max(summary, key=lambda k: summary[k]['spread'])
if '%s has the widest spread of the three' % widest not in note:
 bad.append('%s has the widest spread, %.3f, and the note does not say "%s has '
            'the widest spread of the three"'
            % (widest, summary[widest]['spread'], widest))

# The rung is confined: the two A0 ladders agree elsewhere and differ here.
def ladder(name):
 d = json.load(open(os.path.join(RESULTS, name)))
 return {r['audio_seconds']: r['peak_resident_gib'] for r in d['runs']
         if r.get('peak_resident_gib')}


nov = ladder('a1a3-redo/cost-120s-A0-4.json')
dec = ladder('retake-2026-12-05/cost-A0.json')
short = [abs(nov[s] - dec[s]) for s in (15, 30, 45, 60, 90)]
shown(max(short), '%.3f', 'the largest disagreement away from the 120 s rung')
shown(abs(nov[120] - dec[120]), '%.3f', 'the disagreement at the 120 s rung')
if not abs(nov[120] - dec[120]) > 10 * max(short):
 bad.append('the note says the rung moves by many times what the others do and '
            'it moves by %.3f against %.3f' % (abs(nov[120] - dec[120]), max(short)))

# The draft's claim, and whether the note states its replacement correctly.
a0 = [r['peak_resident_gib'] for r in stored['readings'] if r['option'] == 'A0']
below = [v for v in a0 if v < TARGET]
shown(len(a0) - len(below), '%d', 'the readings above the target')
shown(len(a0), '%d', 'the readings in all')
if below:
 wanted = '%d of the %d swap-denied readings of the release are below the target' \
          % (len(below), len(a0))
else:
 wanted = ('none of the %d swap-denied readings of the release is below the '
           'target' % len(a0))
if wanted not in note:
 bad.append('the note must carry %r' % wanted)
margins = [v - TARGET for v in a0 if v > TARGET]
shown(min(margins), '%.3f', 'the smallest margin above the target')
shown(max(margins), '%.3f', 'the largest margin above the target')
shown(max(margins) / summary['A0']['spread'], '%.1f',
      'the largest margin as a multiple of the real spread')
# The draft's own figure, which must still be in the draft for the note to be
# correcting something that exists. ONLY WHEN THE DRAFT IS HERE: the published
# branch is built without it, so these two rules asked whether a document that
# the build removes still says something, and refused on the one tree a
# maintainer reads. A rule about a document that is gone is not a rule that
# failed, and saying which rules did not run is the difference between that
# and a pass.
if not draft:
 print('note: the two rules about what the draft still quotes did not run, '
       'because the draft is not in this tree')
else:
 if '0.033' not in draft:
  bad.append('the note corrects a spread of 0.033 GiB quoted in the draft and '
             'the draft no longer carries it')
 if '6.9 to 7.9' not in draft:
  bad.append("the note corrects the draft's multiple of the spread and the "
             'draft no longer carries it')
gap = abs(summary['A0']['spread'] - 0.033)
if gap >= 0.005:
 shown(summary['A0']['spread'] / 0.033, '%.1f',
       "how many times the real spread exceeds the draft's")
elif 'agree to within a thousandth' not in note:
 bad.append("the census spread is %.3f against the draft's 0.033, a difference "
            'of %.3f, and the note does not say they agree to within a '
            'thousandth' % (summary['A0']['spread'], gap))

# The saving, across every possible pair, which is what the card's figure is one of.
a1 = [r['peak_resident_gib'] for r in stored['readings'] if r['option'] == 'A1']
shown(min(a0) - max(a1), '%.2f', 'the smallest possible saving')
shown(max(a0) - min(a1), '%.2f', 'the largest possible saving')
shown(len(a0) * len(a1), '%d', 'the number of pairs')

# The headline tier's host, and the wider tier's two. A spread is a spread over
# whatever hosts its readings came from, and the note has to say which.
counts = stored['hosts_in_the_headline_tier']['A0']
if counts['with this digest'] != summary['A0']['readings']:
 bad.append('the note says every kept reading of the release carries this '
            "host's digest and the count is %r" % counts)
wider = stored['hosts_in_that_wider_tier']['A0']
elsewhere = wider['with another'] + wider['no host block, and above this host']
if elsewhere:
 for want in ('%d carry another' % wider['with another'],
              'three of its six readings are'):
  if want not in note:
   bad.append('%d of the wider tier of the release are not of this host and '
              'the note does not carry %r' % (elsewhere, want))

# Amendment 14 rule 7: a document quoting the interval names the census it comes
# from. A document carrying both endpoints is quoting the interval, which is a
# safer trigger than either endpoint alone, since a lone two-decimal number can
# be anything. The rule exists because the card and results/a1a3-redo each
# paired the records beside them and published figures that disagreed by more
# than the precision they were given to.
low, high = '%.2f' % (min(a0) - max(a1)), '%.2f' % (max(a0) - min(a1))
mine = os.path.basename(HERE)
for base, dirs, files in os.walk(MODULE):
 dirs[:] = [d for d in dirs if d not in ('.git', '__pycache__')]
 for name in sorted(files):
  if not name.endswith('.md'):
   continue
  path = os.path.join(base, name)
  with open(path, encoding='utf-8') as f:
   text = re.sub(r'\s+', ' ', f.read())
  if base == HERE:
   continue  # a document inside the census directory does not cite itself
  if low in text and high in text and mine not in text:
   bad.append('%s quotes the interval %s to %s and does not name %s, and '
              'amendment 14 rule 7 asks a document quoting a difference to name '
              'the census it comes from'
              % (os.path.relpath(path, MODULE), low, high, mine))

# And the amendment that fixes the rule has to carry the figures it governs.
fourteen = prose(os.path.join(MODULE, 'AMENDMENT-14.md'))
for want, what in ((low, 'the low end of the saving'),
                   (high, 'the high end of the saving'),
                   ('%d pairs' % (len(a0) * len(a1)), 'the number of pairs')):
 if want not in fourteen:
  bad.append('amendment 14 states the rule for quoting a difference and does not '
             'carry %s, %s' % (what, want))
shown(sorted(a0)[1] - sorted(a0)[0], '%.3f',
      'how far the lowest A0 reading sits below the next one')
# A FIGURE'S HOME IS ITS OWN NOTE. The README is 156 lines and carries
# what the request asserts, which does not include this reading, so this
# asks it for agreement where it makes the claim and nothing where it
# does not. Where it is silent the rule still refuses the claim without
# its qualification, so silence is not a loophole.
# THE SENTENCE IS THE UNIT. A first version of this asked the document whether
# 2.0 was in it anywhere, and the README states 2.0 and 2.2 GiB in a sentence
# about the retake, so a planted sentence saying A1 sits a long way under the
# target passed on the strength of the other one. The rule reads the sentence
# that makes the claim.
import re as _re
_flat = ' '.join(card.split())
for _one in _re.split(r'(?<=[.!?])\s+', _flat):
 if 'A1 sits' not in _one:
  continue
 if not _re.search(r'\b(?:1\.96|2\.0|2\.2)\b', _one):
  bad.append('the README states A1\'s margin under the target without a '
             'figure, so a reader cannot tell how far under or from which '
             'measurement: %r' % _one[:120])
 elif 'replicate' not in _one and 'this reading' not in _one:
  bad.append('the README gives A1\'s margin without saying which measurement '
             'it comes from, and the two differ: %r' % _one[:120])
if 'A1 is eligible' in note and 'untouched' not in note:
 bad.append("the note must say plainly that A1's eligibility is untouched")
for text, what in (("A1's eligibility is untouched", 'the limit of this finding'),
                   ('What is still owed is still owed',
                    'that the replicates are not bought by this correction')):
 if text not in note:
  bad.append('%s is not stated in the note' % what)

# Amendment 9's band, and the reading that now lands inside it. The boundary is
# computed from the two units and not quoted, because a boundary written here as
# a literal would be a second copy of a figure the amendment already carries.
a3 = [r['peak_resident_gib'] for r in stored['readings'] if r['option'] == 'A3']
BYTES_IN_GIB = 2 ** 30
band_low = 8 * 10 ** 9 / BYTES_IN_GIB
shown(band_low, '%.4f', 'the lower boundary of the band, in GiB')
shown(TARGET, '%.4f', 'the upper boundary of the band, in GiB')
in_band = [v for v in a0 if band_low <= v < TARGET]
shown(len(in_band), '%d', 'the number of release readings inside the band')
if not in_band:
 for text in ('no reading of this census', 'sits in the band'):
  if text not in note:
   bad.append('no reading of the census is inside the band and the note does not '
              'say so, missing %r' % text)
elif len(in_band) != 1:
 bad.append('the note is written for one reading inside the band and %d are'
            % len(in_band))
else:
 shown(in_band[0], '%.4f', 'the reading inside the band, in GiB')
 shown(in_band[0] * BYTES_IN_GIB / 10 ** 9, '%.4f',
       'the reading inside the band, in units of 10^9 bytes')
shown(band_low - max(a1), '%.1f', 'how far the highest A1 reading sits below the '
                                  'tighter boundary')
if not all(v < band_low for v in a1):
 bad.append('the note says every A1 reading is inside both readings of the target '
            'and the highest is %.4f against a boundary of %.4f'
            % (max(a1), band_low))
if not all(v >= TARGET for v in a3):
 bad.append('the note says every A3 reading is outside both readings of the target '
            'and the lowest is %.4f' % min(a3))
amendment = prose(os.path.join(MODULE, 'AMENDMENT-9.md'))
if 'none sits in the band' not in amendment:
 bad.append('the note supersedes a recital of amendment 9 and the amendment does '
            'not carry it, so there is nothing to supersede')
if 'the unit is 8 GiB' not in note:
 bad.append('the note must say which reading decides, because a band with a figure '
            'in it is only readable with the unit beside it')

# The probe. The first version required the A0 spread of the draft, which the
# draft did not carry when this was written and carries now that the finding is
# flagged there, so the probe stopped being able to fail and this checker said
# so rather than passing. The probe now plants the one mistake that would
# quietly widen the census: folding in the reading taken with swap permitted,
# which is a lower bound and not a peak, and which build_census.py excludes by
# name. If that figure ever appears in the note, the exclusion has been undone.
permitted = [json.load(open(os.path.join(RESULTS, e['record'])))
             for e in stored['excluded'] if e.get('swap_state') == 'permitted']
lower_bounds = [r['peak_resident_gib'] for d in permitted
                for r in d['runs']
                if r.get('audio_seconds') == 120 and r.get('peak_resident_gib')
                and d.get('option') == 'A0']
if not lower_bounds:
 bad.append('the census excludes no swap-permitted reading of the release at '
            '120 s, so this probe has nothing to plant and cannot fail')
else:
 probe = list(bad)
 shown(max(a0) - min(lower_bounds), '%.3f',
       'the spread the census would show if the swap-permitted lower bound were '
       'folded in')
 if len(bad) == len(probe):
  bad.append('the note carries the spread that includes the swap-permitted '
             'reading, so the exclusion that makes this census a census of '
             'peaks has been undone somewhere')
 else:
  bad = probe

print('divergences: %d' % len(bad))
for b in bad:
 print(' -', b)
sys.exit(1 if bad else 0)
