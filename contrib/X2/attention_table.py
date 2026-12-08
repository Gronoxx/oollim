#!/usr/bin/env python3
"""Does the scaled dot product path avoid the T by T table on this CPU?

A0 keeps a transient working table in attention that the memory module fitted
at about 131 bytes per frame squared after its fix, which is about 4.4 GiB at
120 s for 5,999 frames. A1 turns on
`torch.nn.functional.scaled_dot_product_attention`, which is meant to avoid
materializing that table, and the cost measurement shows A1 at the same peak as
A0 once E1 is installed. So either the path is not taken or it materializes the
table anyway.

The question is asked of one synthetic layer rather than of the model, so the
answer is about the kernel and the mask and not about anything else. The shapes
are the model's own, read from its config: `output_size: 1024` and
`attention_heads: 8` in `xeus_config.yaml`, so 8 heads of 128, and 19 blocks.

The mask is the shape the vendored attention passes. Its forward calls
`scaled_dot_product_attention(q, k, v, mask.unsqueeze(1) if mask is not None
else None)` and its docstring gives the incoming mask as (batch, 1, time2) or
(batch, time1, time2), so what reaches the kernel is (batch, 1, 1, time2) or
(batch, 1, time1, time2).

Nothing here changes any option of X2. It measures, and if a cheaper way of
passing the mask exists the result is a proposal, not a change.
"""
import argparse, json, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'speech'), str(HERE)]
import options as O                                                          # noqa: E402

HEADS = 8
FEATURES = 1024
BLOCKS = 19
GIB = 1024 ** 3


def one_case(q, k, v, mask, backend):
 """Peak of one attention call, with the high-water mark reset first."""
 import torch
 from torch.nn.attention import SDPBackend, sdpa_kernel

 def work():
  with torch.inference_mode():
   if backend is None:
    return torch.nn.functional.scaled_dot_product_attention(q, k, v, mask)
   with sdpa_kernel(backend):
    return torch.nn.functional.scaled_dot_product_attention(q, k, v, mask)

 out, cost = O.measure(work, audio_seconds=0, label=str(backend))
 shape = tuple(out.shape)
 del out
 return cost, shape


def main():
 ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
 ap.add_argument('--frames', type=int, default=6000)
 ap.add_argument('--output', type=Path, required=True)
 ap.add_argument('--threads', type=int, default=4)
 ap.add_argument('--case', type=int, default=None,
                 help='run only this case and print its figures as one json line. '
                      'Without it the script runs each case in a process of its '
                      'own and merges the results.')
 a = ap.parse_args()

 import torch
 from torch.nn.attention import SDPBackend
 torch.set_num_threads(a.threads)

 t = a.frames
 d = FEATURES // HEADS
 table_bytes = HEADS * t * t * 4
 report = {'schema_version': 'x2-attention-table-v1',
           'frames': t, 'heads': HEADS, 'features': FEATURES, 'head_dim': d,
           'blocks_in_the_model': BLOCKS,
           'shapes_from': 'xeus_config.yaml: output_size 1024, attention_heads 8, '
                          'num_blocks 19',
           'one_table_gib': table_bytes / GIB,
           'environment': O.environment(), 'cases': {}}

 q = torch.randn(1, HEADS, t, d)
 k = torch.randn(1, HEADS, t, d)
 v = torch.randn(1, HEADS, t, d)
 # The two shapes the vendored forward can produce after its unsqueeze(1).
 key_mask = torch.ones(1, 1, 1, t, dtype=torch.bool)
 key_mask[..., -t // 10:] = False
 full_mask = key_mask.expand(1, 1, t, t)
 float_mask = torch.zeros(1, 1, 1, t)
 float_mask[..., -t // 10:] = float('-inf')

 cases = [
     ('no mask, default backend', None, None),
     ('key padding mask (1,1,1,T) bool, default backend', key_mask, None),
     ('expanded mask (1,1,T,T) bool, default backend', full_mask, None),
     ('key padding mask as float bias, default backend', float_mask, None),
     ('no mask, math backend forced', None, SDPBackend.MATH),
     ('key padding mask (1,1,1,T) bool, math backend forced', key_mask, SDPBackend.MATH),
     ('no mask, flash backend forced', None, SDPBackend.FLASH_ATTENTION),
     ('key padding mask (1,1,1,T) bool, flash backend forced', key_mask,
      SDPBackend.FLASH_ATTENTION),
 ]
 if a.case is not None:
  # One case, in a process of its own, measured and printed for the parent.
  label, mask, backend = cases[a.case]
  try:
   cost, shape = one_case(q, k, v, mask, backend)
  except Exception as exc:
   print('RESULT ' + json.dumps({'label': label, 'failed': repr(exc)}))
   return
  peak = cost['peak_resident_gib']
  rss_before = cost['peak_before_work_kb'] / (1024 ** 2)
  grew = peak - rss_before
  print('RESULT ' + json.dumps({
      'label': label, 'peak_resident_gib': peak, 'rss_before_gib': rss_before,
      'grew_gib': grew, 'seconds': cost['seconds'], 'output_shape': list(shape),
      'tables_worth_of_growth': grew / (table_bytes / GIB)}, default=float))
  return

 # Each case in its own process. Inside one process the allocator can serve a
 # case out of what the previous case freed, and that case would read a growth
 # of zero without having avoided anything. A fresh process cannot do that, so
 # a zero here means the table was not built.
 report['one_case_per_process'] = True
 for index, (label, mask, backend) in enumerate(cases):
  done = subprocess.run(
      [sys.executable, str(Path(__file__).resolve()), '--frames', str(t),
       '--threads', str(a.threads), '--case', str(index),
       '--output', str(a.output)],
      capture_output=True, text=True)
  line = [ln for ln in done.stdout.splitlines() if ln.startswith('RESULT ')]
  if not line:
   raise ValueError(f'case {index}, {label}, printed no result. Exit '
                    f'{done.returncode}. Last stderr: '
                    f'{done.stderr.strip().splitlines()[-3:]}')
  entry = json.loads(line[-1][len('RESULT '):])
  report['cases'][label] = {k: v for k, v in entry.items() if k != 'label'}
  if 'failed' in entry:
   print(f'  {label:56s} refused: {entry["failed"][:60]}', flush=True)
  else:
   print(f'  {label:56s} grew {entry["grew_gib"]:6.3f} GiB  '
         f'({entry["tables_worth_of_growth"]:4.1f} tables worth)  '
         f'{entry["seconds"]:6.2f} s', flush=True)

 done = {k: v for k, v in report['cases'].items() if 'grew_gib' in v}
 if not done:
  raise ValueError('every case refused, so nothing was measured')
 # The positive control. The math path computes softmax(QK^T) and has to hold
 # it, so this one case has a known answer of about one table. If it reads near
 # zero the measurement is broken and no other case means anything, above all
 # not a case that reads zero and would otherwise be published as a saving.
 control = 'key padding mask (1,1,1,T) bool, math backend forced'
 if control not in done:
  raise ValueError(f'the control case, {control}, did not produce a figure, so '
                   f'nothing here is calibrated against a known answer. It '
                   f'reported: {report["cases"].get(control)}')
 floor = 0.5
 if done[control]['tables_worth_of_growth'] < floor:
  raise ValueError(
      f'the control grew {done[control]["grew_gib"]:.3f} GiB, which is '
      f'{done[control]["tables_worth_of_growth"]:.2f} of a table, under the '
      f'{floor} this test needs to believe its own readings. The math path builds '
      f'the table by construction, so a reading this low is a broken measurement '
      f'and not a cheap kernel.')
 report['control'] = {'case': control, 'floor_in_tables': floor,
                      'measured_in_tables': done[control]['tables_worth_of_growth'],
                      'passed': True}
 cheapest = min(done, key=lambda n: done[n]['grew_gib'])
 dearest = max(done, key=lambda n: done[n]['grew_gib'])
 report['cheapest'] = {'case': cheapest, 'grew_gib': done[cheapest]['grew_gib']}
 report['dearest'] = {'case': dearest, 'grew_gib': done[dearest]['grew_gib']}
 report['spread_gib'] = done[dearest]['grew_gib'] - done[cheapest]['grew_gib']
 a.output.parent.mkdir(parents=True, exist_ok=True)
 a.output.write_text(json.dumps(report, indent=1, sort_keys=True, default=float) + '\n')
 print(f'\none table at {t} frames is worth {table_bytes / GIB:.3f} GiB')
 print(f'cheapest: {cheapest} ({done[cheapest]["grew_gib"]:.3f} GiB)')
 print(f'dearest:  {dearest} ({done[dearest]["grew_gib"]:.3f} GiB)')
 print('written:', a.output)


if __name__ == '__main__':
 main()
