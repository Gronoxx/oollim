"""Fact 4: do the features change when the release memory hook is installed?

The hook sets `attn` to None after an attention module's forward has returned
its output, so it cannot reach the arithmetic, and the E1 card reports the four
pooled blocks and all 105 head outputs as bitwise identical before and after the
change. That is an argument and a measurement from another module. This is a
measurement of the features this module writes, which is what the question
was about.

The same three utterances through the same runner, one pass with the hook and
one without, compared bit for bit.

What each outcome means, written down before the comparison runs.

 identical      The hook does not touch the arithmetic, measured on this
                module's own features. The E1 card's claim holds here, and no
                feature already extracted needs redoing. Every feature this
                module has written was written with the hook installed, which
                is the release of this branch, so this is the outcome under
                which the existing store stands.
 not identical  The hook changes the features. That contradicts the E1 card and
                is a finding about E1 itself, to be reported before any feature
                is used for anything, and not a re-extraction order. The
                difference and the rows it falls in are reported so the size of
                it is visible rather than only its existence.
"""
import argparse
import json
from pathlib import Path

import numpy as np

TOLERANCE_FOR_PROVENANCE = 0.0


def load(path):
 store = np.load(path, allow_pickle=True)
 ids = [str(v) for v in store['recording_ids']]
 features = store['features']
 if features.ndim != 2 or not len(ids) or features.shape[0] != len(ids):
  raise ValueError(f'{path} holds {features.shape} features for {len(ids)} '
                   f'utterances, which do not line up')
 return ids, features


def main():
 ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
 ap.add_argument('--without', type=Path, required=True,
                 help='npz from the pass with no hook')
 ap.add_argument('--with-hook', type=Path, required=True)
 ap.add_argument('--output', type=Path, required=True)
 a = ap.parse_args()

 ids_one, x = load(a.without)
 ids_two, y = load(a.with_hook)
 if ids_one != ids_two:
  raise ValueError(f'the two passes cover different utterances, {ids_one} '
                   f'against {ids_two}, so nothing here is a comparison')
 if x.shape != y.shape:
  raise ValueError(f'shapes differ, {x.shape} against {y.shape}')

 # A nonfinite value would make array_equal false on a pair of identical arrays
 # and flip the verdict without saying so.
 nonfinite = [int((~np.isfinite(arr)).sum()) for arr in (x, y)]
 if any(nonfinite):
  raise ValueError(f'the features hold {nonfinite[0]} and {nonfinite[1]} '
                   f'nonfinite values. A comparison by equality is not defined '
                   f'on them and the verdict would be wrong rather than absent')

 identical = bool(np.array_equal(x, y))
 bitwise = bool(x.tobytes() == y.tobytes())
 difference = float(np.abs(x.astype(np.float64) - y.astype(np.float64)).max())
 differing_rows = int((x != y).any(axis=1).sum())
 differing_columns = int((x != y).any(axis=0).sum())

 # A comparison that cannot fail proves nothing. One flipped bit in the smallest
 # representable step has to come back as a difference on every measure the
 # verdict rests on.
 probe = x.copy()
 probe[0, 0] = np.nextafter(probe[0, 0], np.float32(np.inf))
 if probe[0, 0] == x[0, 0]:
  raise ValueError(f'nextafter did not move the value {x[0, 0]!r}, so the probe '
                   f'changed nothing and detects nothing')
 detected = {'array_equal': not np.array_equal(x, probe),
             'bitwise': probe.tobytes() != x.tobytes(),
             'rows': int((x != probe).any(axis=1).sum()) == 1}
 if not all(detected.values()):
  raise ValueError(f'the comparison does not detect a one-bit change: {detected}. '
                   f'A verdict of identical from it would mean nothing')

 report = {'schema_version': 'x2-e1-feature-identity-v2',
           'without_hook': a.without.name, 'with_hook': a.with_hook.name,
           'utterances': ids_one, 'width': int(x.shape[1]),
           'array_equal': identical, 'bitwise_equal': bitwise,
           'largest_absolute_difference': difference,
           'rows_that_differ': differing_rows,
           'columns_that_differ': differing_columns,
           'one_bit_probe_detected_on': detected,
           'verdict': (
               'identical, so the hook does not touch the arithmetic and no '
               'feature already extracted needs redoing'
               if identical and bitwise else
               'NOT identical, so the hook changes the features, which '
               'contradicts the E1 card and is a finding about E1 to report '
               'before any feature is used')}
 a.output.parent.mkdir(parents=True, exist_ok=True)
 a.output.write_text(json.dumps(report, indent=1, sort_keys=True) + '\n')
 print(f'{len(ids_one)} utterances, {x.shape[1]} features each')
 print(f'array_equal {identical}, bitwise {bitwise}, largest difference '
       f'{difference:.3e}, rows differing {differing_rows}, columns differing '
       f'{differing_columns}')
 print(f'the one-bit probe is detected by every measure: {detected}')
 print(f"\n{report['verdict']}")
 print('written:', a.output)


if __name__ == '__main__':
 main()
