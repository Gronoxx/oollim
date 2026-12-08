"""Every figure of NOTE.md derived from the four records and the predictions.

The expectations are derived and not written: the counts come from the records,
the largest differences from the cells, and the two prediction figures from the
committed stores of the three readings. A figure that moves and a note that is
not updated are the same event here, and both are refused.

Usage:
  python3 check_figures.py              the divergences, if any
  python3 check_figures.py --self-check the proof that it can refuse
"""
import argparse, glob, json, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
NOTE = os.path.join(HERE, 'NOTE.md')
# The runs are found on disk rather than listed, so a rule added to the table
# and not to this file cannot pass unchecked. The headline four carry no rule in
# their name and the other sixteen do.
RUNS = tuple(sorted(
    os.path.basename(p)[len('equivalence-'):-len('.json')]
    for p in glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                    'equivalence-*.json'))))
def repository_root(start):
 """The directory that holds contrib, walking up from here.

 NOT THE DIRECTORY THAT HOLDS THE WORKING TREES. This program used to count
 five levels up from itself and read wt-x4/contrib/X4/results/predictions.npz,
 which is a path that exists on one machine during one workload. Exported to a
 temporary directory, as a reader of a pull request would have it, it resolved
 to a path under /tmp and the program died with FileNotFoundError before
 checking anything. The predictions it needs are in the upstream main at
 contrib/X4/results/predictions.npz, byte for byte the same file, so the path
 relative to the root works in any checkout and in an export of one.
 """
 here = os.path.abspath(start)
 while True:
  if os.path.isdir(os.path.join(here, 'contrib')):
   return here
  up = os.path.dirname(here)
  if up == here:
   raise SystemExit('no directory above %s holds a contrib directory, so the '
                    'predictions of `contrib/X4` cannot be found. '
                    'They are at contrib/X4/results/predictions.npz of the '
                    'upstream main.' % start)
  here = up


ROOT = repository_root(HERE)
SOURCES = {'A0': os.path.join(ROOT, 'contrib', 'X4', 'results'),
           'A1': os.path.join(HERE, '..', 'a1-test-2026-12-04'),
           'A3': os.path.join(HERE, '..', 'a3-test-reading')}


def record(tag):
 with open(os.path.join(HERE, 'equivalence-%s.json' % tag), encoding='utf-8') as h:
  return json.load(h)


def cells(doc):
 """Every cell of one record, as (where, construct, measure, cell)."""
 out = []
 for construct, body in doc['by_construct'].items():
  for measure, cell in body['overall'].get('measures', {}).items():
   out.append(('overall', construct, measure, cell))
  for grouping, members in body.get('by_group', {}).items():
   for name, group in members.items():
    if isinstance(group, dict):
     for measure, cell in group.get('measures', {}).items():
      out.append(('%s/%s' % (grouping, name), construct, measure, cell))
 return out


def recorded_digest():
 """The digest stores.json records for the predictions that were read."""
 with open(os.path.join(HERE, 'stores.json'), encoding='utf-8') as h:
  stores = json.load(h)
 seen = set()
 for arms in stores['by_option'].values():
  for body in arms.values():
   if str(body.get('read_from', '')).endswith('X4/results/predictions.npz'):
    seen.add(body['read_sha256'])
 if len(seen) != 1:
  raise SystemExit('stores.json records %d distinct digest(s) for the '
                   'predictions of `contrib/X4`, %r, and this '
                   'program reads one' % (len(seen), sorted(seen)))
 return seen.pop()


def prediction_spread():
 """The largest absolute difference of each arm's predictions from A0's.

 THE DIGEST IS CHECKED HERE, which it was not when the path pointed at a
 working tree. stores.json recorded the sha256 of the file these figures were
 read from and nothing compared it with the file being opened, so the same
 program reading a different copy of predictions.npz would have produced
 different figures and said nothing about it.
 """
 import hashlib
 want = recorded_digest()
 # TWO PLACES, AND THE DIGEST DECIDES WHICH IS RIGHT. The published branch is
 # built over the upstream main, which carries contrib/X4/results/predictions.npz,
 # so the path relative to the root is there. This branch is based on an older
 # commit that does not carry it, and in a checkout of this branch the file is
 # in another checkout of this project instead. Either copy is accepted and the
 # recorded digest is what says it is the same file, so the fallback cannot
 # quietly read other predictions.
 work = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(
     os.path.dirname(HERE)))))
 candidates = [os.path.join(SOURCES['A0'], 'predictions.npz'),
               os.path.join(work, 'wt-x4', 'contrib', 'X4', 'results',
                            'predictions.npz')]
 a0, digests = None, []
 for path in candidates:
  if not os.path.exists(path):
   continue
  with open(path, 'rb') as h:
   got = hashlib.sha256(h.read()).hexdigest()
  digests.append((path, got))
  if got == want:
   a0 = path
   break
 if a0 is None:
  if digests:
   raise SystemExit('the predictions of `contrib/X4` were found at %s '
                    'and hash to %s, and the figures of this directory were '
                    'read against %s, so that is a different copy and the '
                    'comparison below would be of other predictions'
                    % (digests[0][0], digests[0][1], want))
  raise SystemExit('contrib/X4/results/predictions.npz is in neither of %r. '
                   'It is a record of `contrib/X4`, carried by the '
                   'upstream main, and the figures of this directory are a '
                   'comparison against it.' % candidates)
 SOURCES['A0'] = os.path.dirname(a0)
 loaded = {k: np.load(os.path.join(v, 'predictions.npz'), allow_pickle=False)
           for k, v in SOURCES.items()}
 keys = [k for k in loaded['A0'].files if k.count('|') == 3]
 out = {}
 for arm in ('A1', 'A3'):
  out[arm] = max(float(np.abs(loaded['A0'][k].astype('float64')
                              - loaded[arm][k].astype('float64')).max())
                 for k in keys)
 return out, len(keys)


def expectations(docs=None):
 """What the note has to say, derived from the records."""
 docs = {tag: record(tag) for tag in RUNS} if docs is None else docs
 want = {}
 worsts = {}
 for tag, doc in docs.items():
  got = cells(doc)
  want['%s failures' % tag] = str(len(doc['failures']))
  worsts[tag] = max(abs(c['difference']) for _, _, _, c in got)
  want['%s recordings' % tag] = '{:,}'.format(
   doc['by_construct']['accuracy']['overall']['baseline']['n'])
 # The note quotes a largest difference for the four headline runs and, for the
 # sixteen of the five rules, the extremes over them. Asking it for all twenty
 # would be asking it to be a table of this file rather than a reading of the
 # records, and asking it for none would check nothing, so each figure it does
 # claim is derived here and required.
 for tag in ('S2-A1', 'S1-A1', 'S2-A3', 'S1-A3'):
  if tag in worsts:
   want['%s largest difference' % tag] = '%.6g' % worsts[tag]
 ones = [v for tag, v in worsts.items() if tag.endswith('A1')]
 want['largest of A1 worst differences'] = '%.6g' % max(ones)
 want['smallest of A1 worst differences'] = '%.6g' % min(ones)
 refitted = [len(d['failures']) for tag, d in docs.items()
             if tag.endswith('A3') and tag.startswith('S2')]
 released = [len(d['failures']) for tag, d in docs.items()
             if tag.endswith('A3') and tag.startswith('S1')]
 want['fewest A3 failures refitted'] = str(min(refitted))
 want['most A3 failures refitted'] = str(max(refitted))
 want['fewest A3 failures released'] = str(min(released))
 want['most A3 failures released'] = str(max(released))
 spread, arrays = prediction_spread()
 for arm, value in spread.items():
  want['%s prediction spread' % arm] = '%.6g' % value
 want['prediction arrays'] = str(arrays)
 excluding = docs['S1-A3']['failures_excluding_zero_by_half']
 want['S1-A3 excluding zero overall'] = str(excluding['overall'])
 want['S1-A3 excluding zero group'] = str(excluding['group'])
 # The one cell the note reports as harm. Its difference and its interval are
 # required for the refitted runs, which the note quotes, and for the released
 # ones only the bounds it quotes, because there it makes a claim about the
 # interval holding zero rather than about its value. That claim is checked as
 # a property below.
 for tag, doc in sorted(docs.items()):
  if not tag.endswith('A3'):
   continue
  group = doc['by_construct']['accuracy']['by_group']['gender']['f']
  cell = group['measures']['spearman']
  want['%s female accuracy difference' % tag] = '%+.4f' % cell['difference']
  want['%s female speakers' % tag] = '{:,}'.format(group['baseline']['n'])
  if tag.startswith('S2'):
   want['%s female accuracy interval' % tag] = '[%+.4f, %+.4f]' % (
    cell['low'], cell['high'])
 return want


def properties(docs=None):
 """The claims the note makes about shape rather than value.

 A string match cannot check "the interval contains zero", and the note makes
 that claim about ten cells. Each is read from the records and the claim is
 refused if a record disagrees, which is the half of this file that a figure
 table could not do.
 """
 docs = {tag: record(tag) for tag in RUNS} if docs is None else docs
 bad = []
 for tag, doc in sorted(docs.items()):
  if not tag.endswith('A3'):
   continue
  cell = doc['by_construct']['accuracy']['by_group']['gender']['f']['measures']['spearman']
  holds_zero = cell['low'] <= 0.0 <= cell['high']
  if tag.startswith('S2') and holds_zero:
   bad.append('%s: the note says the refitted interval of accuracy for female '
              'speakers excludes zero and this one holds it, [%+.4f, %+.4f]'
              % (tag, cell['low'], cell['high']))
  if tag.startswith('S1') and not holds_zero:
   bad.append('%s: the note says the released interval of accuracy for female '
              'speakers holds zero and this one excludes it, [%+.4f, %+.4f]'
              % (tag, cell['low'], cell['high']))
 for tag, doc in sorted(docs.items()):
  if tag.endswith('A1') and doc['failures']:
   bad.append('%s: the note says A1 is equivalent in every cell of every rule '
              'and this run has %d failure(s)' % (tag, len(doc['failures'])))
  if tag.endswith('A3') and not doc['failures']:
   bad.append('%s: the note says A3 fails every rule and this run has none'
              % tag)
 return bad


def divergences(want, text):
 return [(name, value) for name, value in sorted(want.items())
         if value not in text]


def self_check():
 """A planted figure has to be caught, and the clean records have to pass."""
 docs = {tag: record(tag) for tag in RUNS}
 text = open(NOTE, encoding='utf-8').read()
 if divergences(expectations(docs), text):
  raise AssertionError('the self-check starts from a note that already '
                       'diverges, so a planted change proves nothing')
 planted = json.loads(json.dumps(docs))
 moved = 0
 for construct, body in planted['S2-A3']['by_construct'].items():
  for measure, cell in body['overall'].get('measures', {}).items():
   cell['difference'] = cell['difference'] + 0.0123
   moved += 1
 if not moved:
  raise AssertionError('no cell was planted, so the refusal below would be '
                       'about nothing')
 if not divergences(expectations(planted), text):
  raise AssertionError('the note survived %d planted cells, so a clean result '
                       'is not a reading' % moved)
 if properties(docs):
  raise AssertionError('the records already contradict a shape the note '
                       'claims, so the refusal below proves nothing: %s'
                       % properties(docs)[0])
 flipped = json.loads(json.dumps(docs))
 cell = (flipped['S2-A3']['by_construct']['accuracy']['by_group']['gender']['f']
         ['measures']['spearman'])
 cell['low'], cell['high'] = -0.004, 0.004
 if not properties(flipped):
  raise AssertionError('an interval moved to hold zero did not contradict the '
                       'note, so the shape claims are unchecked')
 print('self-check ok: the note is refused when %d cells of the A3 primary '
       'reading move by 0.0123, and the shape claims are refused when the one '
       'interval that excludes zero is moved to hold it' % moved)


def main():
 ap = argparse.ArgumentParser()
 ap.add_argument('--self-check', action='store_true')
 a = ap.parse_args()
 self_check()
 if a.self_check:
  return 0
 want = expectations()
 text = open(NOTE, encoding='utf-8').read()
 bad = divergences(want, text)
 for name, value in bad:
  print('  %s: the note does not carry %s' % (name, value))
 wrong = properties()
 for line in wrong:
  print('  ' + line)
 print('divergences: %d over %d figure(s) and %d shape claim(s), derived from '
       '%d record(s) and the predictions of %d reading(s)'
       % (len(bad) + len(wrong), len(want), 2 * len(RUNS), len(RUNS),
          len(SOURCES)))
 return 1 if bad or wrong else 0


if __name__ == '__main__':
 sys.exit(main())
