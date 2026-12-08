#!/usr/bin/env python3
"""The confirmation reading of the official test partition, for A0, A2 and A4.

Amendment 3 asks every option to be evaluated once on the test partition, with
the same equivalence tests, as confirmation, and says a test result does not
change the choice. `refit.py` is the training-partition step and says so in its
own docstring. This is the separate step it points at, for the options that need
no new pass over the corpus.

Amendment 12 fixes the method before any figure of it exists, because the
partition is read once and a method chosen after a figure is not a method. What
it fixes, and what this therefore does:

 - the quantity is heads fitted on the 2,000 training utterances and applied to
   the test partition, which is what reading_store.py names as primary
 - the alpha of each construct is chosen by the inner cross-validation over
   training rows only, run once over all of them, and is recorded
 - A4 keeps the layer already chosen on the 500 development utterances and does
   not re-choose it here. The indices are read out of a committed refit record
 - A2 keeps A2_BLOCKS
 - A0 is read in the same run, because the equivalence test is paired

The arithmetic is refit.py's. This file chooses the rows and the alpha and
writes the stores. It deliberately holds no second copy of fit_all, design_for
or fold_of, so the two partitions cannot drift apart in how they are fitted.

The refusals, each with a case in the self-check:

 - a recording that appears in both partitions, which would make the test
   reading partly a reading of the training rows
 - a test design whose width differs from the training design, which would fit
   a head of one shape and apply it to another
 - an A4 layer index outside the layer file
 - an alpha chosen on anything but training rows, which is checked by reading
   the partition twice with different test targets and requiring the same alpha

    python contrib/X2/test_reading.py --self-check
    python contrib/X2/test_reading.py \
        --train-features .../X4/train-features \
        --test-features .../X4/test-features \
        --corpus .../corpus --a4-layers .../refit-A4.json \
        --output .../test-reading
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'speech'), str(HERE)]
import metrics as M                                                      # noqa: E402
import refit as R                                                        # noqa: E402

CONSTRUCTS = R.CONSTRUCTS
ENCODERS = ('xeus', 'xlsr', 'phoneticxeus')


def alpha_on_training(x, y, speakers, folds=R.INNER_FOLDS):
 """One alpha, chosen by inner cross-validation over training rows only.

 This takes no test argument at all. That is the point of amendment 12 and it
 is a property of the signature rather than of the body, which is why the
 self-check reads the partition twice with different test targets instead of
 trusting the comment.
 """
 inner = R.fold_of(speakers, folds)
 gain = R.gain_for([x.shape[1]])
 totals = {a: 0.0 for a in R.ALPHAS}
 counted = 0
 for g in range(folds):
  hold = inner == g
  if hold.sum() < 3 or (~hold).sum() < 3:
   continue
  for alpha, p in R.fit_all(x[~hold], y[~hold], x[hold], gain).items():
   totals[alpha] += M.spearman(y[hold, 0], p[:, 0])
  counted += 1
 if not counted:
  raise ValueError('no inner fold of the training rows was usable, so no alpha '
                   'can be chosen without reading the test partition')
 best = max(R.ALPHAS, key=lambda alpha: totals[alpha])
 return best, {str(k): float(v) for k, v in totals.items()}, counted


def refuse_overlap(train_ids, test_ids):
 """A recording in both partitions would make this partly a training reading."""
 both = sorted(set(train_ids) & set(test_ids))
 if both:
  raise SystemExit(
      f'{len(both)} recordings are in both partitions, for example {both[:3]}. '
      f'A reading of the test partition that includes training rows is not a '
      f'confirmation of anything, and amendment 3 spends this reading once')


def read_layers(path, store_layers):
 """The A4 layer of each encoder and construct, as already chosen and committed.

 Read rather than recomputed, because amendment 12 fixes the layer as the one
 chosen on the 500 development utterances. Recomputing it here would be a
 second choice, and on the training rows rather than the development ones.
 """
 record = json.loads(Path(path).read_text())
 chosen = record.get('a4_layers')
 if not chosen:
  raise SystemExit(f'{path} holds no a4_layers, so the layer A4 was fitted with '
                   f'cannot be read and would have to be chosen again here')
 for encoder, by_construct in chosen.items():
  depth = store_layers[encoder].shape[1] if encoder in store_layers else None
  for construct, held in by_construct.items():
   layer = int(held['layer'])
   if depth is not None and not 0 <= layer < depth:
    raise SystemExit(
        f'{encoder} {construct} was fitted on layer {layer} and the layer file '
        f'of this partition holds {depth} layers, so the two partitions were '
        f'not encoded with the same depth and the layer does not mean the same '
        f'thing in both')
 return chosen


def partition(features, corpus_side, want_split=None):
 """A store, its manifest rows, its targets and its speakers."""
 manifest = json.loads((Path(features) / 'manifest.json').read_text())
 store = dict(np.load(Path(features) / 'features.npz'))
 rows = manifest['rows']
 keep = np.array([want_split is None or r['split'] == want_split for r in rows])
 index = np.flatnonzero(keep)
 layers = {}
 for encoder in ENCODERS:
  name = manifest.get('layer_files', {}).get(encoder)
  if name:
   layers[encoder] = np.load(Path(features) / name, mmap_mode='r')
 return {'manifest': manifest, 'store': store, 'rows': rows, 'index': index,
         'ids': [str(rows[i]['recording_id']) for i in index],
         'speakers': [str(rows[i]['speaker_id']) for i in index],
         'targets': np.array([rows[i]['targets'] for i in index], float),
         'layers': layers,
         'features_sha256': manifest.get('features_sha256')}


def read_one(option, train, test, chosen_layers):
 """One option: alpha on training rows, heads on all of them, predict test."""
 out = {'by_construct': {}}
 predictions = {}
 for j, construct in enumerate(CONSTRUCTS):
  x_train, widths, names = R.design_for(
      option, construct, train['store'], train['layers'], train['index'],
      chosen_layers)
  x_test, widths_test, names_test = R.design_for(
      option, construct, test['store'], test['layers'], test['index'],
      chosen_layers)
  if x_train.shape[1] != x_test.shape[1] or names != names_test:
   raise SystemExit(
       f'{option} {construct} builds {x_train.shape[1]} columns from '
       f'{names} on the training partition and {x_test.shape[1]} from '
       f'{names_test} on the test partition. A head fitted on one shape cannot '
       f'be applied to the other, and matching them by position would apply a '
       f'coefficient of one block to another')
  y_train = train['targets'][:, j:j + 1]
  alpha, totals, counted = alpha_on_training(x_train, y_train, train['speakers'])
  gain = R.gain_for([x_train.shape[1]])
  fitted = R.fit_all(x_train, y_train, x_test, gain)
  predictions[construct] = fitted[alpha][:, 0]
  out['by_construct'][construct] = {
      'blocks': names, 'columns': int(x_train.shape[1]),
      'alpha': float(alpha), 'alpha_chosen_on': 'training rows only',
      'inner_folds_used': counted, 'inner_spearman_totals': totals,
      'training_rows': int(x_train.shape[0]),
      'test_rows': int(x_test.shape[0])}
 return out, predictions


def write_store(directory, option, test, predictions):
 directory = Path(directory)
 directory.mkdir(parents=True, exist_ok=True)
 np.savez_compressed(
     directory / 'refit_predictions.npz',
     recording_ids=np.array(test['ids']), speakers=np.array(test['speakers']),
     targets=test['targets'].astype(np.float32),
     **{f'{option}|{c}': predictions[c].astype(np.float32) for c in CONSTRUCTS})
 return str(directory / 'refit_predictions.npz')


def fake(n, speakers, seed, width=24, depth=3, noise=0.5):
 """A partition made here, for the self-check.

 The width and the noise are not arbitrary. The first version used five columns
 and a noise of 0.01, which made every alpha score within 2e-4 of every other:
 the alpha choice was a near tie, so the case that requires the chosen alpha to
 be unchanged when the test targets move could pass on a choice that carried no
 information. At this width and noise the alphas separate by about 0.10, the
 chosen one is 10.0 rather than the smallest on offer, and the planted signal
 is still recovered, so the check has something to be wrong about.
 """
 rng = np.random.default_rng(seed)
 base = rng.standard_normal((n, width))
 rows = [{'recording_id': f'r{seed}-{i}', 'speaker_id': speakers[i % len(speakers)],
          'split': 'train',
          'targets': [float(base[i, 0] * 2), float(base[i, 1]),
                      float(base[i, 2])]} for i in range(n)]
 store = {b: base + rng.standard_normal((n, width)) * noise
          for b in ('xeus', 'xlsr', 'phoneticxeus', 'ipa')}
 layers = {e: np.repeat(base[:, None, :], depth, axis=1) for e in ENCODERS}
 return {'manifest': {}, 'store': store, 'rows': rows,
         'index': np.arange(n), 'ids': [r['recording_id'] for r in rows],
         'speakers': [r['speaker_id'] for r in rows],
         'targets': np.array([r['targets'] for r in rows], float),
         'layers': layers, 'features_sha256': None}


def self_check():
 cases = 0
 speakers = [f's{i}' for i in range(12)]
 layers = {e: {c: {'layer': 1} for c in CONSTRUCTS} for e in ENCODERS}
 train = fake(240, speakers, 1)
 test = fake(120, [f't{i}' for i in range(8)], 2)

 # The reading runs and recovers a planted signal, or a clean result is empty.
 out, pred = read_one('A0', train, test, layers)
 got = M.spearman(test['targets'][:, 0], pred['accuracy'])
 assert got > 0.8, f'a planted signal was not recovered, spearman {got:.3f}'
 cases += 1

 # The alpha may not depend on a test target. The partition is read twice with
 # the test targets moved and the chosen alpha has to be the same, which is a
 # check of the behaviour rather than of the signature.
 moved = dict(test)
 moved['targets'] = test['targets'] + 7.0
 again, _ = read_one('A0', train, moved, layers)
 for construct in CONSTRUCTS:
  first = out['by_construct'][construct]['alpha']
  second = again['by_construct'][construct]['alpha']
  assert first == second, (f'{construct} chose alpha {first} and then {second} '
                           f'when only the test targets moved, so the choice '
                           f'reads the test partition')
 cases += 1

 # A2 and A4 build the designs amendment 12 fixes.
 a2, _ = read_one('A2', train, test, layers)
 assert a2['by_construct']['fluency']['blocks'] == ['xeus'], a2['by_construct']['fluency']
 assert a2['by_construct']['accuracy']['blocks'] == ['xeus', 'ipa']
 a4, _ = read_one('A4', train, test, layers)
 assert any('@layer1' in b for b in a4['by_construct']['prosody']['blocks']), \
     a4['by_construct']['prosody']['blocks']
 cases += 2

 # A recording in both partitions is refused.
 try:
  refuse_overlap(train['ids'], train['ids'][:3] + test['ids'])
 except SystemExit:
  cases += 1
 else:
  raise AssertionError('an overlap between the partitions passed')
 refuse_overlap(train['ids'], test['ids'])

 # A test design of another width is refused rather than matched by position.
 narrow = dict(test)
 narrow['store'] = {b: v[:, :3] for b, v in test['store'].items()}
 try:
  read_one('A0', train, narrow, layers)
 except SystemExit:
  cases += 1
 else:
  raise AssertionError('a test design of another width passed')

 # A layer outside the layer file is refused.
 import tempfile
 with tempfile.TemporaryDirectory() as tmp:
  path = Path(tmp) / 'refit-A4.json'
  path.write_text(json.dumps({'a4_layers': {
      'xeus': {c: {'layer': 99} for c in CONSTRUCTS}}}))
  try:
   read_layers(path, test['layers'])
  except SystemExit:
   cases += 1
  else:
   raise AssertionError('a layer outside the layer file passed')
  path.write_text(json.dumps({'a4_layers': {
      'xeus': {c: {'layer': 1} for c in CONSTRUCTS}}}))
  assert read_layers(path, test['layers'])['xeus']['accuracy']['layer'] == 1
  cases += 1
  # A record with no layers at all is refused rather than read as no A4.
  path.write_text(json.dumps({'schema_version': 'x2-refit-v1'}))
  try:
   read_layers(path, test['layers'])
  except SystemExit:
   cases += 1
  else:
   raise AssertionError('a record with no a4_layers passed')

 totals = out['by_construct']['accuracy']['inner_spearman_totals']
 spread = max(totals.values()) - min(totals.values())
 if spread < 0.01:
  raise AssertionError(
      f'the alphas scored within {spread:.2e} of each other, so requiring the '
      f'chosen alpha to be unchanged is a check that cannot fail. The fixture '
      f'has to separate them before the case means anything')
 print(f'self-check ok: {cases} cases. A planted signal is recovered at '
       f'spearman {got:.3f}, the alphas separate by {spread:.4f} so the choice '
       f'carries information, and it is chosen as '
       f"{out['by_construct']['accuracy']['alpha']:g} whether or not the test "
       f'targets are moved')


def main():
 ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
 ap.add_argument('--train-features', type=Path)
 ap.add_argument('--test-features', type=Path)
 ap.add_argument('--a4-layers', type=Path,
                 help='a committed refit.json holding a4_layers, so the layer '
                      'is the one chosen on development and not chosen again')
 ap.add_argument('--options', default='A0,A2,A4')
 ap.add_argument('--output', type=Path)
 ap.add_argument('--reason', default='',
                 help='why this run exists, for the record. A reading of the '
                      'test partition is spent once')
 ap.add_argument('--self-check', action='store_true')
 a = ap.parse_args()
 if a.self_check:
  self_check()
  return 0
 self_check()
 for need in ('train_features', 'test_features', 'output'):
  if getattr(a, need) is None:
   ap.error(f'--{need.replace("_", "-")} is required unless --self-check')

 wanted = [o.strip() for o in a.options.split(',') if o.strip()]
 for option in wanted:
  if option not in R.OPTIONS:
   raise SystemExit(f'{option} is not an option of this module')
  if R.OPTIONS[option].needs_extraction:
   raise SystemExit(
       f'{option} needs a pass over the corpus, so its test reading is a store '
       f'carried through the baseline evaluation path and not this step. This step is '
       f'for the options that change a block set or a layer')

 train = partition(a.train_features, 'train', want_split='train')
 test = partition(a.test_features, 'test')
 refuse_overlap(train['ids'], test['ids'])
 print(f"training rows {len(train['ids'])}, test rows {len(test['ids'])}, "
       f'no recording in both', flush=True)

 chosen_layers = {}
 if 'A4' in wanted:
  if not a.a4_layers:
   raise SystemExit('A4 needs --a4-layers, because its layer was chosen on the '
                    'development split and this step does not choose it again')
  chosen_layers = read_layers(a.a4_layers, test['layers'])
  print('A4 layers read from ' + str(a.a4_layers) + ': ' + ', '.join(
      f"{e} " + '/'.join(str(chosen_layers[e][c]['layer']) for c in CONSTRUCTS)
      for e in chosen_layers), flush=True)

 report = {'schema_version': 'x2-test-reading-v1',
           'what': 'the confirmation reading of the official test partition',
           'method': 'amendment 12',
           'reason': a.reason,
           'options': wanted,
           'training_rows': len(train['ids']),
           'test_rows': len(test['ids']),
           'train_features_sha256': train['features_sha256'],
           'test_features_sha256': test['features_sha256'],
           'a4_layers_read_from': str(a.a4_layers) if chosen_layers else None,
           'a4_layer_chosen_here': False,
           'alpha_chosen_on': 'training rows only, by inner cross-validation',
           'a_test_result_does_not_change_the_choice': True,
           'by_option': {}}

 for option in wanted:
  out, predictions = read_one(option, train, test, chosen_layers)
  out['store'] = write_store(Path(a.output) / option, option, test, predictions)
  report['by_option'][option] = out
  shown = ', '.join(f"{c} alpha {out['by_construct'][c]['alpha']:g}"
                    for c in CONSTRUCTS)
  print(f'{option}: {shown}', flush=True)

 Path(a.output).mkdir(parents=True, exist_ok=True)
 (Path(a.output) / 'test-reading.json').write_text(
     json.dumps(report, indent=1, sort_keys=True, default=float) + '\n')
 print(f"\nwritten: {Path(a.output) / 'test-reading.json'}")
 return 0


if __name__ == '__main__':
 raise SystemExit(main())
