"""Whether the evaluator's predictions may stand in for the refit step's.

Why this is asked. Amendment 3 tests an option against A0 on the official test
partition, and `equivalence.py` reads a store written by `test_reading.py`, whose
file is `refit_predictions.npz`. A1 and A3 were read on that partition by the
released evaluator instead, whose file is `predictions.npz`, and the two paths
were taken for a good reason: options the baseline evaluation path cannot read need the
step, and A1 and A3 only change the features, so the evaluator reads them.

The question is whether the evaluator's output can be read into the step's shape
and tested, which would close both options with one run each, or whether the two
paths are different models, in which case pairing them would measure the fitting
procedure and not the option. A0 answers it, because A0 is the one arm that has
been through both paths on the same 2,500 recordings.

The answer is a number and not an opinion. If the two A0 prediction sets agree to
much better than amendment 3's smallest margin, 0.01 points on the 0 to 10 scale,
the bridge is sound. If they differ by more than that margin, the bridge is
unsound by its own evidence, whatever is convenient.

Usage:
  python3 bridge.py [--write <path>]      the comparison, and the record
  python3 bridge.py --self-check          the proofs that it can fail
"""
import argparse, json, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
# The work directory, five levels up: results, X2, contrib, wt-x2, work. The
# first version stopped at four and landed on the worktree, which made the
# program refuse rather than read a path that does not exist, which is the
# behaviour wanted but for the wrong reason.
WORK = os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.dirname(os.path.dirname(HERE)))))
ROOT = WORK
STORE = os.path.join(ROOT, 'x2-products/test-reading-2026-12-04/A0',
                     'refit_predictions.npz')
EVALUATOR = os.path.join(ROOT, 'wt-x4/contrib/X4/results/predictions.npz')
MARGIN = 0.01          # amendment 3, the score margin, points on the 0 to 10 scale
CONSTRUCTS = ('accuracy', 'fluency', 'prosody')


def compare(store, evaluator):
 """The two prediction sets, construct by construct.

 Refuses rather than aligns. If the recording order differs, every figure below
 would be a comparison of different recordings and would look like a result.
 """
 if not np.array_equal(store['recording_ids'], evaluator['recording_ids']):
  raise SystemExit('the two files do not hold the same recordings in the same '
                   'order, so nothing here is a paired comparison')
 if not np.array_equal(store['targets'], evaluator['targets']):
  raise SystemExit('the two files disagree about the human scores of the same '
                   'recordings, so one of them is not this partition')
 keys = [k for k in evaluator.keys() if k.startswith('S1|spearman|')]
 out = {}
 for construct in CONSTRUCTS:
  mine = store['A0|%s' % construct].astype('float64')
  theirs = None
  for key in keys:
   if key.endswith('|' + construct):
    candidate = evaluator[key].astype('float64')
    if candidate.shape == mine.shape:
     theirs = (key, candidate)
  if theirs is None:
   raise SystemExit('the evaluator file carries no prediction of %s shaped '
                    'like the store\'s, so the comparison is not attempted'
                    % construct)
  key, candidate = theirs
  difference = np.abs(mine - candidate)
  out[construct] = {
   'evaluator_key': key,
   'pearson': float(np.corrcoef(mine, candidate)[0, 1]),
   'max_absolute_difference': float(difference.max()),
   'mean_absolute_difference': float(difference.mean()),
   'times_the_margin': float(difference.max() / MARGIN),
   'identical': bool(np.array_equal(mine, candidate)),
  }
 return out


def verdict(found):
 """Sound only when every construct agrees to better than the margin."""
 worst = max(cell['max_absolute_difference'] for cell in found.values())
 return worst <= MARGIN, worst


def self_check():
 """Both corners, and the refusal, because a check that cannot fail is not one."""
 ids = np.array(['r%04d' % i for i in range(5)])
 targets = np.zeros((5, 3), dtype='float32')
 base = np.array([1., 2., 3., 4., 5.], dtype='float32')
 same = {'recording_ids': ids, 'targets': targets}
 store = dict(same, **{'A0|%s' % c: base for c in CONSTRUCTS})
 agreeing = dict(same, **{'S1|spearman|x|%s' % c: base for c in CONSTRUCTS})
 found = compare(store, agreeing)
 sound, worst = verdict(found)
 if not sound or worst != 0.0:
  raise AssertionError('two identical prediction sets read as not bridgeable')
 if not all(cell['identical'] for cell in found.values()):
  raise AssertionError('identical arrays did not read as identical')

 moved = dict(same, **{'S1|spearman|x|%s' % c: base + 0.02 for c in CONSTRUCTS})
 sound, worst = verdict(compare(store, moved))
 if sound:
  raise AssertionError('a difference of 0.02, twice the margin, read as '
                       'bridgeable, so this program cannot fail')

 shuffled = dict(store)
 shuffled['recording_ids'] = ids[::-1]
 try:
  compare(shuffled, agreeing)
 except SystemExit:
  pass
 else:
  raise AssertionError('a reversed recording order was compared anyway, so a '
                       'misaligned pair would be reported as a result')
 print('self-check ok: identical sets bridge, a difference of twice the margin '
       'does not, and a reversed order is refused instead of compared')


def main():
 ap = argparse.ArgumentParser()
 ap.add_argument('--write', default=os.path.join(HERE, 'bridge.json'))
 ap.add_argument('--self-check', action='store_true')
 a = ap.parse_args()
 if a.self_check:
  self_check()
  return 0
 self_check()
 for path in (STORE, EVALUATOR):
  if not os.path.exists(path):
   raise SystemExit('%s is not here, and the comparison needs both paths, so '
                    'nothing is written' % path)
 found = compare(np.load(STORE), np.load(EVALUATOR))
 sound, worst = verdict(found)
 for construct in CONSTRUCTS:
  cell = found[construct]
  print('%-9s r=%.6f  max|diff|=%.4f  mean|diff|=%.4f  %.0f times the margin'
        % (construct, cell['pearson'], cell['max_absolute_difference'],
           cell['mean_absolute_difference'], cell['times_the_margin']))
 print('the bridge is %s: the worst difference is %.4f against a margin of %g'
       % ('SOUND' if sound else 'UNSOUND', worst, MARGIN))
 record = {
  'schema_version': 'x2-bridge-v1',
  'what': 'whether the evaluator predictions may be read into the refit step '
          'shape and tested by equivalence.py',
  'read_on': '2026-12-05',
  'margin_points': MARGIN,
  'store': os.path.relpath(STORE, ROOT),
  'evaluator': os.path.relpath(EVALUATOR, ROOT),
  'recordings': int(np.load(STORE)['recording_ids'].shape[0]),
  'by_construct': found,
  'bridgeable': bool(sound),
  'worst_absolute_difference': worst,
 }
 with open(a.write, 'w', encoding='utf-8') as handle:
  json.dump(record, handle, indent=1, sort_keys=True)
  handle.write('\n')
 print('written: %s' % a.write)
 return 0


if __name__ == '__main__':
 sys.exit(main())
