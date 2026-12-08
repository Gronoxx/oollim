#!/usr/bin/env python3
"""Present a store written by an option pass as a feature cache of the test module.

The evaluation of the test module reads a feature cache manifest, not an option
store. The two hold the same blocks, in the same shapes, so what is missing is a
manifest that points at the option's arrays and carries their checksum.

This writes that manifest beside symbolic links to the files of the original
cache, so any path the evaluation resolves relative to the manifest still
resolves. It changes two fields, the feature file and its checksum, and copies
every other field, because the rows, the targets, the splits and the contract
belong to the partition and not to the option.

Two refusals it will not give up.

 - Rows are matched by recording identifier and never by position. The
   evaluation checks that the order of the identifiers in the array equals the
   order in the manifest, so if the store came out in another order the arrays
   are reordered here, by identifier, and the reordering is recorded.
 - The digest is the one the evaluation uses, imported from the release rather
   than reimplemented, so the checksum this writes cannot differ from the
   checksum that is verified.

`--self-check` adapts the original cache to itself and refuses unless the
evaluation's own loader then returns features identical to the ones it returns
for the untouched manifest. That is the smoke against the baseline: adapting a
cache to itself has to be a no-op in effect.

    python contrib/X2/x4_cache_adapter.py --self-check \\
        --manifest .../X4/test-features/manifest.json
    python contrib/X2/x4_cache_adapter.py \\
        --manifest .../X4/test-features/manifest.json \\
        --store .../a5-test/20/features-A5.npz --output .../a5-cache-20
"""
import argparse
import json
import shutil
import sys
from pathlib import Path

import numpy as np

# Two roots, and they are not the same root. reproduce/train.py is part of the
# release and is on every branch here, so it comes from this checkout. The
# self-check also loads contrib/X4/evaluate.py, which belongs to the test
# module and is a separate change, so it is not on this branch at all: that one
# is given, with this checkout as the default for a tree where both changes are
# applied. A written absolute path carried the machine it was written on into
# every change opened upstream, which is why neither is written out any more.
HERE = Path(__file__).resolve().parent
RELEASE = HERE.parents[1]
import os                                                                  # noqa: E402
TEST_MODULE = Path(os.environ.get('OOLLIM_X4_MODULE', RELEASE / 'contrib/X4'))
# The cache the self-check adapts to itself. It is a product and lives beside
# the worktrees rather than in one, so the default is derived from this file's
# own position the way the module above is, and it is still overridable. The
# first version of this made --manifest required, which meant the self-check
# could not be run with the other self-checks of this project and so was
# never
# run by it.
FEATURES = Path(os.environ.get(
    'OOLLIM_X4_FEATURES', RELEASE.parent / 'X4/test-features/manifest.json'))
if str(RELEASE) not in sys.path:
 sys.path.insert(0, str(RELEASE))
from reproduce.train import digest, BLOCKS


def adapt(manifest_path, store_path, output):
 manifest_path, store_path = Path(manifest_path), Path(store_path)
 output = Path(output)
 manifest = json.loads(manifest_path.read_text())
 wanted = [r['recording_id'] for r in manifest['rows']]
 with np.load(store_path, allow_pickle=False) as store:
  have = list(store['recording_ids'].astype(str))
  missing = set(wanted) - set(have)
  extra = set(have) - set(wanted)
  if missing or extra:
   raise SystemExit(
    f'the store and the manifest hold different recordings: '
    f'{sorted(missing)[:3]} only in the manifest and {sorted(extra)[:3]} only '
    f'in the store. Adapting them would compare one recording against another')
  absent = [b for b in BLOCKS if b not in store.files]
  if absent:
   raise SystemExit(f'the store has no {absent}, and the evaluation reads '
                    f'{list(BLOCKS)}')
  reordered = have != wanted
  order = {rid: i for i, rid in enumerate(have)}
  take = np.array([order[rid] for rid in wanted])
  arrays = {b: np.asarray(store[b])[take] for b in BLOCKS}
 output.mkdir(parents=True, exist_ok=True)
 features = output / 'features.npz'
 np.savez(features, recording_ids=np.array(wanted), **arrays)
 # Everything the evaluation may resolve next to the manifest, linked rather
 # than copied, since these files are large and unchanged by the option.
 for name in manifest_path.parent.iterdir():
  if name.name in ('manifest.json', 'features.npz'):
   continue
  link = output / name.name
  if not link.exists():
   try:
    link.symlink_to(name)
   except OSError:
    shutil.copy(name, link) if name.is_file() else None
 manifest['features'] = 'features.npz'
 manifest['features_sha256'] = digest(features)
 manifest['adapted_from'] = str(store_path)
 manifest['adapted_rows_reordered_by_recording_id'] = reordered
 (output / 'manifest.json').write_text(json.dumps(manifest) + '\n')
 return {'output': output, 'rows': len(wanted), 'reordered': reordered,
         'blocks': list(BLOCKS), 'features_sha256': manifest['features_sha256']}


def self_check(manifest_path):
 """Adapting a cache to itself must change nothing the evaluation sees."""
 import tempfile
 if not (TEST_MODULE / 'evaluate.py').exists():
  raise SystemExit(f'{TEST_MODULE} does not hold evaluate.py. The self-check '
                   f'reads the store back through the loader of the test '
                   f'module rather than a second loader written here, so give '
                   f'its directory in OOLLIM_X4_MODULE, or apply that change '
                   f'in this tree first.')
 sys.path.insert(0, str(TEST_MODULE))
 from importlib import util as importutil
 spec = importutil.spec_from_file_location(
  'x4eval', TEST_MODULE / 'evaluate.py')
 x4 = importutil.module_from_spec(spec)
 spec.loader.exec_module(x4)
 original = x4.load_test(manifest_path)
 with tempfile.TemporaryDirectory() as box:
  out = adapt(manifest_path, Path(manifest_path).parent / 'features.npz',
              Path(box) / 'same')
  adapted = x4.load_test(out['output'] / 'manifest.json')
  if [r['recording_id'] for r in original['rows']] != \
     [r['recording_id'] for r in adapted['rows']]:
   raise SystemExit('the adapted manifest changed the row order')
  for block in BLOCKS:
   if not np.array_equal(original['features'][block], adapted['features'][block]):
    worst = np.abs(original['features'][block]
                   - adapted['features'][block]).max()
    raise SystemExit(f'adapting the cache to itself changed {block}, largest '
                     f'absolute difference {worst:.3e}. The adapter is not a '
                     f'no-op and cannot be trusted on an option store')
  if not np.array_equal(original['targets'], adapted['targets']):
   raise SystemExit('the targets changed, which belong to the partition')
  # And the refusal has to work: a store missing a recording must be refused.
  short = Path(box) / 'short.npz'
  with np.load(Path(manifest_path).parent / 'features.npz',
               allow_pickle=False) as f:
   np.savez(short, recording_ids=f['recording_ids'][:-1],
            **{b: f[b][:-1] for b in BLOCKS})
  try:
   adapt(manifest_path, short, Path(box) / 'refused')
   raise SystemExit('a store missing a recording was not refused')
  except SystemExit as problem:
   if 'different recordings' not in str(problem):
    raise
 print(f'self-check ok: adapting the cache to itself leaves every block, the '
       f'row order and the targets identical through the evaluation\'s own '
       f'loader, and a store missing a recording is refused')


def main():
 ap = argparse.ArgumentParser(description=__doc__,
                              formatter_class=argparse.RawDescriptionHelpFormatter)
 ap.add_argument('--manifest', default=None,
                 help='the cache to adapt. Defaults to the test features of '
                      'the X4 reading, which is what --self-check needs')
 ap.add_argument('--store')
 ap.add_argument('--output')
 ap.add_argument('--self-check', action='store_true')
 a = ap.parse_args()
 manifest = Path(a.manifest) if a.manifest else FEATURES
 if a.self_check:
  if not manifest.exists():
   raise SystemExit('%s is not here, and the self-check adapts a real cache to '
                    'itself rather than a fixture, so give one with --manifest '
                    'or in OOLLIM_X4_FEATURES' % manifest)
  self_check(manifest)
  return
 if not a.store or not a.output:
  ap.error('--store and --output are needed unless --self-check is passed')
 out = adapt(manifest, a.store, a.output)
 print(f'{out["rows"]} rows, blocks {out["blocks"]}, '
       f'reordered by identifier: {out["reordered"]}')
 print(f'written: {out["output"] / "manifest.json"}')


if __name__ == '__main__':
 main()
