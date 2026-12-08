#!/usr/bin/env python3
"""Is a feature store whose vectors were encoded on two hosts one store.

The released attention pass over the 2,500 training recordings was interrupted
by a card swap. 2403 vectors were encoded on the host with an RTX 5060 Ti and
23.37 GiB of memory, and the remaining 97 on the host with a GTX 1660 SUPER and
15.52 GiB, which is the host every other figure in this project comes from. The
processor is the same i5-10400F in both, the pass is CPU float32, and the card
was not used, so the vectors should not depend on which host produced them.

Should not is not does not. The comparison this store exists for attributes a
difference to the attention implementation, and a store assembled on two hosts
could carry a difference that came from the host instead. So a handful of the
recordings encoded on the first host are encoded again on the second and the two
vectors are compared bit for bit.

What a pass means:

- identical bits: the store is one store, and the split costs nothing. The
  comparison it feeds can attribute a difference to the implementation.
- a difference: the store is two stores and the comparison is contaminated. The
  2403 vectors have to be encoded again on this host before anything is read
  from them.

What this does not do, stated so it is not discovered later:

- It tests the recordings it is given and no others. A difference that appears
  only for long recordings, or only for one encoder block, would need a sample
  chosen for that. The six used here are the first six of the pass, which are
  short.
- It cannot tell a host difference from a torch nondeterminism. If the bits
  differ, the next question is whether a second pass on this same host
  reproduces its own bits, and that question is not asked here.
"""
import argparse, pathlib, sys

import numpy as np


def vectors_of(cache, names):
 """The vector of each named recording, with the audio digest it was made from."""
 out = {}
 for name in names:
  path = pathlib.Path(cache) / f'{name}.npz'
  if not path.exists():
   raise SystemExit(f'{path} does not exist, so there is nothing to compare for '
                    f'{name}. A probe cache holds only what the probe encoded')
  with np.load(path) as held:
   out[name] = (np.array(held['vector']), str(held['audio_sha256']))
 return out


def compare(first, second):
 """Bit for bit, and the largest difference when they are not."""
 rows = []
 for name in sorted(first):
  a, sha_a = first[name]
  b, sha_b = second[name]
  if sha_a != sha_b:
   raise SystemExit(f'{name} was encoded from different audio on the two hosts, '
                    f'{sha_a[:12]} against {sha_b[:12]}, so a difference between '
                    f'the vectors would be the corpus and not the host')
  if a.shape != b.shape:
   rows.append((name, False, float('nan'), f'{a.shape} against {b.shape}'))
   continue
  same = bool(np.array_equal(a, b))
  largest = float(np.max(np.abs(a - b))) if not same else 0.0
  rows.append((name, same, largest, ''))
 return rows


def self_check():
 """A planted difference has to be reported, or a clean result means nothing."""
 rng = np.random.default_rng(0)
 v = rng.standard_normal(6161)
 first = {'r': (v.copy(), 'abc')}
 second = {'r': (v.copy(), 'abc')}
 rows = compare(first, second)
 if not rows[0][1]:
  raise AssertionError('two copies of one vector were read as different')
 # One bit of one value, which is the smallest difference that exists. A check
 # that only catches a visible difference would pass a store that drifted.
 moved = v.copy()
 moved[17] = np.nextafter(moved[17], np.inf)
 rows = compare(first, {'r': (moved, 'abc')})
 if rows[0][1]:
  raise AssertionError('a one bit difference passed as identical')
 if not rows[0][2] > 0:
  raise AssertionError('the largest difference of a one bit change read as zero')
 # Different audio has to refuse rather than report a difference, because then
 # the difference is not the host.
 try:
  compare(first, {'r': (v.copy(), 'def')})
 except SystemExit:
  pass
 else:
  raise AssertionError('two different recordings were compared as one')
 print(f'self-check ok: 4 cases, a one bit difference reads '
       f'{rows[0][2]:.3e} and refuses')


def main():
 ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
 ap.add_argument('--first', help='the cache written on the first host')
 ap.add_argument('--second', help='the cache written by the probe on this host')
 ap.add_argument('--recordings', help='comma separated recording identifiers')
 ap.add_argument('--what', default='hosts',
                 help='what the two caches differ in, for the output to say. The '
                      'check is about whether two caches hold the same bits, and '
                      'the question has been the host and then the runner version, '
                      'so a fixed sentence would describe the wrong comparison')
 ap.add_argument('--self-check', action='store_true')
 a = ap.parse_args()
 if a.self_check:
  self_check()
  return 0
 self_check()
 if not (a.first and a.second and a.recordings):
  raise SystemExit('--first, --second and --recordings are all needed')
 names = [n for n in a.recordings.split(',') if n]
 rows = compare(vectors_of(a.first, names), vectors_of(a.second, names))
 differ = [r for r in rows if not r[1]]
 for name, same, largest, note in rows:
  state = 'identical' if same else f'DIFFERS by {largest:.6e} {note}'
  print(f'  {name}  {state}')
 print(f'{len(rows)} recording(s) encoded on both {a.what}, {len(differ)} differing')
 if differ:
  raise SystemExit(
      f'{len(differ)} of {len(rows)} vectors differ between the two {a.what}, so '
      f'the store is two stores. Every vector encoded on the other one has to be '
      f'encoded again before anything is read from this store')
 print(f'the two {a.what} produce the same bits, so the store is one store')
 return 0


if __name__ == '__main__':
 raise SystemExit(main())
