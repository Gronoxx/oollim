#!/usr/bin/env python3
"""The open item of amendment 4: the PhoneticXeus flag against its own forward.

The XEUS side of A1 is a replacement forward written here, and it was compared
with the original of the pinned ESPnet fork. The PhoneticXeus side only turns on
`use_sdpa`, so what runs is the vendored code, and that path had not been
compared with the same class running without the flag. This does it.

The comparison is on one attention layer of the vendored class, with the shapes
the encoder uses, on random inputs and with a padding mask. Anything beyond a
tolerance is a defect, because the two paths are meant to compute the same
product. The vendored sdpa branch passes the mask straight to
`scaled_dot_product_attention` while the original builds the probabilities and
multiplies, so a small numerical gap is expected and a large one is not.
"""
import argparse, json

import numpy as np
import torch


def compare(heads=8, dim=1024, time=200, seed=0, tolerance=2e-4):
 from pxeus.espnet_import.attention import MultiHeadedAttention
 torch.manual_seed(seed)
 layer = MultiHeadedAttention(heads, dim, 0.0).eval()
 x = torch.randn(1, time, dim)
 mask = torch.ones(1, 1, time, dtype=torch.bool)
 mask[:, :, int(time * 0.8):] = False

 with torch.no_grad():
  layer.use_sdpa = False
  plain = layer(x, x, x, mask)
  kept = layer.attn
  # The vendored scaled dot product branch returns without touching `attn`, so
  # the map of the previous call would still be there and the check below would
  # read it as proof that the branch was not taken. Clearing it first is what
  # makes the check mean what it says. `patch` in attention.py clears it for the
  # same reason.
  layer.attn = None
  layer.use_sdpa = True
  patched = layer(x, x, x, mask)
  after = layer.attn

 gap = float((plain - patched).abs().max())
 relative = gap / max(float(plain.abs().max()), 1e-12)
 result = {'heads': heads, 'dimension': dim, 'frames': time,
           'max_abs_difference': gap, 'relative_to_output_scale': relative,
           'original_kept_shape': list(kept.shape) if kept is not None else None,
           'flag_path_kept': None if after is None else list(after.shape),
           'tolerance': tolerance,
           'within_tolerance': gap <= tolerance}
 if kept is None:
  raise ValueError('the unflagged path kept no attention map, so there is nothing to compare')
 if after is not None:
  raise ValueError('the flagged path left an attention map behind, '
                   'so it did not take the scaled dot product branch')
 if gap > tolerance:
  raise ValueError(f'the flag path differs from the original by {gap}, above {tolerance}')
 print(f"PhoneticXeus flag check ok: max absolute difference {gap:.2e} over {time} frames, "
       f"the original kept {list(kept.shape)} and the flag path kept nothing")
 return result


def main():
 ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
 ap.add_argument('--frames', type=int, default=200)
 ap.add_argument('--dimension', type=int, default=1024)
 ap.add_argument('--tolerance', type=float, default=2e-4)
 a = ap.parse_args()
 print(json.dumps(compare(dim=a.dimension, time=a.frames, tolerance=a.tolerance),
                  indent=1, default=float))


if __name__ == '__main__':
 main()
