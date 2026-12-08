#!/usr/bin/env python3
"""The requirement of amendment 2: the fairness measures against RSMTool.

Amendment 2 says the OSA, OSD and CSD values come from RSMTool itself or from an
implementation checked against it on the same data. `metrics.py` carries the
implementation and records `rsmtool_checked` as false until this runs.

It runs in a separate environment, because RSMTool pins versions of its own, and
imports `metrics.py` by path so nothing has to be installed from this repository.

The call and the output shape were read from the installed package, not from the
paper. Two things were wrong in the first version of this script and are worth
recording, because both would have been silent:

`get_fairness_analyses(df, group, system_score_column, human_score_column)`
takes the system column third and the human column fourth. The first version
passed them the other way round, which would have compared the reverse
regression and still produced numbers.

The function returns a pair, and the models are the first element. The first
version took the second element, a DataContainer, and asked it for a model.

On a disagreement this prints both sets of numbers and exits non-zero. It does
not adjust the implementation to match, because which one is right is a
decision, not a detail.
"""
import argparse, importlib.util, json, sys
from pathlib import Path

import numpy as np
import pandas as pd

TOLERANCE = 1e-8


def load_metrics(path):
 spec = importlib.util.spec_from_file_location('x2metrics', path)
 module = importlib.util.module_from_spec(spec)
 spec.loader.exec_module(module)
 return module


def sample(seed=0, n=800):
 rng = np.random.default_rng(seed)
 human = rng.integers(0, 11, n).astype(float)
 group = np.where(rng.random(n) < 0.45, 'under 18', '18 and over')
 shift = np.where(group == 'under 18', -0.8, 0.1)
 prediction = np.clip(human + shift + rng.normal(0, 1.1, n), 0, 10)
 return human, prediction, group


def group_coefficient(result, label):
 """The coefficient of the group contrast, whatever the level is called."""
 keys = [k for k in result.params.index if k.startswith('group[')]
 if len(keys) != 1:
  raise ValueError(f'{label} has {len(keys)} group contrasts: {keys}')
 return float(result.params[keys[0]]), keys[0]


def main():
 ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
 ap.add_argument('--metrics', type=Path,
                 default=Path(__file__).resolve().parent / 'metrics.py')
 ap.add_argument('--tolerance', type=float, default=TOLERANCE)
 a = ap.parse_args()

 metrics = load_metrics(a.metrics)
 human, prediction, group = sample()
 # The reference group is handed in, fixed on the whole sample. RSMTool's
 # own default is the largest group, which is what this reproduces, but the
 # choice is made here and once rather than inside the measurement.
 reference = max(sorted(set(group)), key=lambda g: (list(group).count(g), g))
 mine = metrics.fairness(human, prediction, group, reference)

 from rsmtool.fairness_utils import get_fairness_analyses
 frame = pd.DataFrame({'sc1': human, 'raw': prediction, 'group': group})
 models, container = get_fairness_analyses(frame, 'group', 'raw', 'sc1')

 reported = container['fairness_metrics_by_group']
 base = str(reported.loc['R2', 'base_category'])

 rows, worst = [], 0.0
 for key in ('osa', 'osd', 'csd'):
  theirs, contrast = group_coefficient(models[key], key)
  level = contrast[len('group[T.'):-1]
  ours = mine[key]['coefficients'].get(level)
  if ours is None:
   raise ValueError(f'our {key} has no coefficient for the level {level!r}, '
                    f'only {sorted(mine[key]["coefficients"])}')
  gap = abs(ours - theirs)
  worst = max(worst, gap)
  rows.append({'measure': key, 'level': level, 'ours': ours, 'rsmtool': theirs,
               'absolute_difference': gap})

 r2 = {'osa': float(models['osa'].rsquared_adj), 'osd': float(models['osd'].rsquared_adj),
       'csd': float(reported.loc['R2', 'Conditional score difference'])}
 ours_r2 = {'osa': mine['osa']['adjusted_r2'], 'osd': mine['osd']['adjusted_r2'],
            'csd': mine['csd']['adjusted_r2_gain']}
 r2_rows = [{'measure': k, 'ours': ours_r2[k], 'rsmtool': r2[k],
             'absolute_difference': abs(ours_r2[k] - r2[k])} for k in r2]
 worst_r2 = max(r['absolute_difference'] for r in r2_rows)

 report = {'rsmtool_base_category': base, 'our_reference_group': mine['reference_group'],
           'coefficients': rows, 'worst_coefficient_difference': worst,
           'r2': r2_rows, 'worst_r2_difference': worst_r2,
           'tolerance': a.tolerance}
 print(json.dumps(report, indent=1, default=float))

 if base != mine['reference_group']:
  print(f"\nThe reference groups differ: RSMTool uses {base!r} and we use "
        f"{mine['reference_group']!r}. The coefficients are not comparable "
        f"until that is settled.")
  sys.exit(1)
 if worst > a.tolerance or worst_r2 > a.tolerance:
  print(f"\nDisagreement above the tolerance. Coefficients differ by up to {worst:.3e} "
        f"and the adjusted figures by up to {worst_r2:.3e}. Both sets of numbers are "
        f"above. The implementation is not adjusted to match by this script.")
  sys.exit(1)
 print(f"\nRSMTool check ok: the group coefficients agree to {worst:.2e} and the adjusted "
       f"figures to {worst_r2:.2e}, with the same reference group {base!r}.")


if __name__ == '__main__':
 main()
