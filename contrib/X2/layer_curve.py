#!/usr/bin/env python3
"""X2 amendment 3. The layer curve by group, on the features already saved.

XEUS alone, cut after block k for every k the extraction saved, with the
measures and the equivalence tests of amendment 3 reported in each speaker
group at every k, against the baseline and against XEUS at its last block.

The phone diagnostics need the complete PhoneticXeus pass, so the curve does
not apply to them, which is why the heads here are XEUS alone rather than the
release block set.

The curve is descriptive and chooses nothing. The choice of a single layer
belongs to option A4 and is not made here.

Two things are deliberate.

Predictions are cross-validated, never fitted and read on the same rows. The
folds are speaker-grouped and the penalty is chosen in an inner loop, so a
value at one k is comparable with the value at another.

For a given k the design is the same for all three constructs, so the release
fit is called once per fold with the targets as a matrix. The baseline keeps
the release block set, which differs by construct, so it is fitted per
construct.
"""
import argparse, hashlib, json, sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'speech'), str(HERE)]
from reproduce.train import ALPHAS, CONSTRUCTS, FIXED, weighted_fit          # noqa: E402
import metrics as M                                                          # noqa: E402

OUTER_FOLDS = 5
INNER_FOLDS = 5
CHEAP = ('spearman', 'pearson', 'mae', 'signed_error', 'smd')


def fold_of(speakers, folds):
 order = sorted(set(speakers), key=lambda s: hashlib.sha256(s.encode()).hexdigest())
 assignment = {s: i % folds for i, s in enumerate(order)}
 return np.array([assignment[s] for s in speakers])


def gain_for(widths):
 return np.concatenate([np.full(w, np.sqrt(2048 / w)) for w in widths])


def cross_validated(x, y, speakers, folds=OUTER_FOLDS):
 """Out-of-fold predictions, penalty chosen inside each training part."""
 outer = fold_of(speakers, folds)
 gain = gain_for([x.shape[1]])
 predictions = np.full(y.shape, np.nan)
 chosen = []
 for f in range(folds):
  test = outer == f
  train = ~test
  inner = fold_of([s for s, t in zip(speakers, train) if t], INNER_FOLDS)
  positions = np.flatnonzero(train)
  totals = {a: np.zeros(y.shape[1]) for a in ALPHAS}
  counted = 0
  for g in range(INNER_FOLDS):
   hold = inner == g
   if hold.sum() < 3 or (~hold).sum() < 3:
    continue
   fit_rows = positions[~hold]
   w = np.full(len(fit_rows), 1.0 / len(fit_rows))
   mean, scale, intercept, coefs = weighted_fit(x[fit_rows], y[fit_rows], w, list(ALPHAS), gain)
   z = (x[positions[hold]] - mean) / scale * gain
   for a, coef in coefs.items():
    p = z @ coef + intercept
    for j in range(y.shape[1]):
     totals[a][j] += M.spearman(y[positions[hold], j], p[:, j])
   counted += 1
  if not counted:
   raise ValueError(f'fold {f} has no usable inner fold')
  best = [max(ALPHAS, key=lambda a: totals[a][j]) for j in range(y.shape[1])]
  w = np.full(int(train.sum()), 1.0 / int(train.sum()))
  mean, scale, intercept, coefs = weighted_fit(x[train], y[train], w, list(ALPHAS), gain)
  z = (x[test] - mean) / scale * gain
  for j in range(y.shape[1]):
   predictions[test, j] = (z @ coefs[best[j]] + intercept)[:, j]
  chosen.append({'fold': f, 'alphas': best, 'n': int(test.sum())})
 if np.isnan(predictions).any():
  raise ValueError('some row has no out-of-fold prediction')
 return predictions, chosen


def group_measures(y, p, masks):
 return {g: M.point_metrics(y[m], p[m]) for g, m in masks.items() if m.sum() > 2}


def paired_difference(y, a, b, masks, draws):
 """Difference b minus a per group, with a paired bootstrap inside the group.

 The same resampled speakers are used for both options in a draw, which is what
 makes the interval paired as amendment 3 requires.
 """
 out = {}
 for g, mask in masks.items():
  rows = np.flatnonzero(mask)
  if len(rows) < 3:
   continue
  point = {k: M.point_metrics(y[rows], b[rows])[k] - M.point_metrics(y[rows], a[rows])[k]
           for k in CHEAP}
  collected = {k: np.full(len(draws), np.nan) for k in CHEAP}
  for i, draw in enumerate(draws):
   idx = draw[g]
   if len(idx) < 3:
    continue
   ma = M.point_metrics(y[idx], a[idx])
   mb = M.point_metrics(y[idx], b[idx])
   for k in CHEAP:
    collected[k][i] = mb[k] - ma[k]
  out[g] = {k: {'difference': point[k],
                **M.interval(collected[k], M.EQUIVALENCE_LEVEL),
                'verdict': M.equivalence(k if k in M.MARGINS else 'mae', point[k],
                                         *[M.interval(collected[k], M.EQUIVALENCE_LEVEL)[s]
                                           for s in ('low', 'high')]).verdict
                if k in M.MARGINS else None}
           for k in CHEAP}
 return out


def within_group_draws(speakers, masks, reps, seed):
 """One index array per group per draw, speakers resampled inside each group."""
 speakers = np.asarray(speakers)
 per_group = {}
 for g, mask in masks.items():
  names = sorted(set(speakers[mask].tolist()))
  per_group[g] = (names, [np.flatnonzero(mask & (speakers == s)) for s in names])
 rng = np.random.default_rng(seed)
 draws = []
 for _ in range(reps):
  draw = {}
  for g, (names, index) in per_group.items():
   if not names:
    draw[g] = np.zeros(0, int); continue
   pick = rng.integers(0, len(names), len(names))
   draw[g] = np.concatenate([index[i] for i in pick])
  draws.append(draw)
 return draws


def main():
 ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
 ap.add_argument('--features', type=Path, required=True)
 ap.add_argument('--corpus', type=Path, required=True)
 ap.add_argument('--output', type=Path, required=True)
 ap.add_argument('--encoder', default='xeus')
 ap.add_argument('--layers', default='', help='Comma separated subset, for a cheap run')
 ap.add_argument('--resamples', type=int, default=M.RESAMPLES)
 ap.add_argument('--limit', type=int, default=0)
 a = ap.parse_args()

 manifest = json.loads((a.features / 'manifest.json').read_text())
 store = dict(np.load(a.features / 'features.npz'))
 rows = manifest['rows']
 train = np.array([r['split'] == 'train' for r in rows])
 index = np.flatnonzero(train if not a.limit else (train & (np.arange(len(rows)) < a.limit)))
 speakers = [rows[i]['speaker_id'] for i in index]
 y = np.array([rows[i]['targets'] for i in index], float)

 age = {k: int(v) for k, v in (l.split(None, 1) for l in
        (a.corpus / 'train' / 'spk2age').read_text().splitlines() if l.strip())}
 gender = {k: v.strip() for k, v in (l.split(None, 1) for l in
           (a.corpus / 'train' / 'spk2gender').read_text().splitlines() if l.strip())}
 under = np.array([age[s] < 18 for s in speakers])
 female = np.array([gender[s] == 'f' for s in speakers])
 groups = {'age': {'under 18': under, '18 and over': ~under},
           'gender': {'f': female, 'm': ~female}}
 draws = {name: within_group_draws(speakers, masks, a.resamples, M.SEED)
          for name, masks in groups.items()}

 layers = np.load(a.features / manifest['layer_files'][a.encoder], mmap_mode='r')
 total = layers.shape[1]
 wanted = [int(v) for v in a.layers.split(',') if v.strip()] or list(range(total))

 report = {'schema_version': 'x2-layer-curve-by-group-v1', 'encoder': a.encoder,
           'features_sha256': manifest['features_sha256'], 'layers_available': int(total),
           'layers_run': wanted, 'resamples': a.resamples, 'seed': M.SEED,
           'margins': M.MARGINS, 'utterances': int(len(index)),
           'smoke_test': bool(a.limit or a.layers),
           'note': 'descriptive. The choice of a single layer belongs to option A4.',
           'baseline': {}, 'curve': []}

 # The baseline keeps the release block set, which differs by construct.
 baseline = {}
 for construct in CONSTRUCTS:
  blocks = FIXED[construct]
  x = np.concatenate([np.asarray(store[b][index], float) for b in blocks], 1)
  gain = gain_for([store[b].shape[1] for b in blocks])
  j = list(CONSTRUCTS).index(construct)
  predictions, chosen = cross_validated(x, y[:, j:j + 1], speakers)
  baseline[construct] = predictions[:, 0]
  report['baseline'][construct] = {
      'blocks': list(blocks), 'folds': chosen,
      'by_group': {name: group_measures(y[:, j], predictions[:, 0], masks)
                   for name, masks in groups.items()}}
  print(f"baseline {construct:9s} " + "  ".join(
      f"{g} rho {report['baseline'][construct]['by_group']['age'][g]['spearman']:.4f}"
      for g in ('under 18', '18 and over')), flush=True)

 last = {}
 for layer in wanted:
  x = np.asarray(layers[index, layer, :], float)
  predictions, chosen = cross_validated(x, y, speakers)
  entry = {'layer': int(layer), 'folds': chosen, 'constructs': {}}
  for j, construct in enumerate(CONSTRUCTS):
   p = predictions[:, j]
   if layer == max(wanted):
    last[construct] = p
   entry['constructs'][construct] = {
       'by_group': {name: group_measures(y[:, j], p, masks) for name, masks in groups.items()},
       'against_baseline': {name: paired_difference(y[:, j], baseline[construct], p,
                                                    masks, draws[name])
                            for name, masks in groups.items()}}
  report['curve'].append(entry)
  print(f"{a.encoder} layer {layer:2d}  " + "  ".join(
      f"{c} {entry['constructs'][c]['by_group']['age']['under 18']['spearman']:.4f}"
      f"/{entry['constructs'][c]['by_group']['age']['18 and over']['spearman']:.4f}"
      for c in CONSTRUCTS), flush=True)

 # A run that produces no row is a failure, not an empty result. A smoke run of
 # the segment module once reported the utterances it had handled and wrote a
 # file whose row list was empty, and nothing in it complained.
 if not report['curve']:
  raise ValueError('no layer produced a point, so there is no curve')
 a.output.mkdir(parents=True, exist_ok=True)
 (a.output / 'layer_curve_by_group.json').write_text(
     json.dumps(report, indent=1, sort_keys=True, default=float) + '\n')
 print(f"\nwritten: {a.output / 'layer_curve_by_group.json'}  layers {len(report['curve'])}")


if __name__ == '__main__':
 main()
