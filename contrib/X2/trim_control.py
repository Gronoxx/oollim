"""Can an explicit malloc_trim lower the resident size on this host, and when?

Fact 3 asks whether calling `malloc_trim(0)` between the phases of a scoring
call lowers the peak. A reading of zero returned is only informative if the
instrumentation could have reported something else, so this script establishes
that before the long runs, with no model involved.

Three cases, each in a process of its own so none inherits another's heap:

 large     blocks above the mmap threshold. glibc serves them with mmap and
           gives them back on free, so the trim has nothing left to do.
 small     blocks inside the arena, at the stock settings of this host.
 pinned    the same small blocks with M_TRIM_THRESHOLD and M_MMAP_THRESHOLD
           raised to 1 GiB, so glibc neither mmaps them nor trims on its own
           and the explicit call is the only thing that can return them.

The third case is the positive control. If it does not return most of what was
freed, the reading is broken and no zero from the other cases means anything.

What this file does not do is predict the model. These are bytearrays in a loop.
The model is torch, with a caching allocator and an allocation pattern of its
own, and it turned out to behave the opposite way: the trim returns gigabytes
there where it returns almost nothing here. A control establishes what the
instrument can see. It does not establish what the subject will do.
"""
import argparse
import ctypes
import gc
import json
import subprocess
import sys
from pathlib import Path

M_TRIM_THRESHOLD = -1
M_MMAP_THRESHOLD = -3
STATUS = Path('/proc/self/status')
MIB = 1024


def rss_kb():
 for line in STATUS.read_text().splitlines():
  if line.startswith('VmRSS:'):
   return int(line.split()[1])
 raise RuntimeError('VmRSS is not in /proc/self/status')


def one_case(case):
 libc = ctypes.CDLL('libc.so.6', use_errno=True)
 trim = libc.malloc_trim
 trim.argtypes = [ctypes.c_size_t]
 trim.restype = ctypes.c_int
 if case == 'pinned':
  mallopt = libc.mallopt
  mallopt.argtypes = [ctypes.c_int, ctypes.c_int]
  mallopt(M_TRIM_THRESHOLD, 1 << 30)
  mallopt(M_MMAP_THRESHOLD, 1 << 30)
 piece = 8 * 1024 * 1024 if case == 'large' else 64 * 1024
 count = 48 if case == 'large' else 6000
 base = rss_kb()
 held = [bytearray(piece) for _ in range(count)]
 peak = rss_kb()
 del held
 gc.collect()
 freed = rss_kb()
 said = int(trim(0))
 trimmed = rss_kb()
 return {'case': case, 'piece_bytes': piece, 'pieces': count,
         'base_mib': base / MIB, 'allocated_mib': peak / MIB,
         'after_free_mib': freed / MIB, 'after_trim_mib': trimmed / MIB,
         'returned_by_free_mib': (peak - freed) / MIB,
         'returned_by_trim_mib': (freed - trimmed) / MIB,
         'malloc_trim_said_released': said}


def main():
 ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
 ap.add_argument('--case', choices=['large', 'small', 'pinned'])
 ap.add_argument('--output', type=Path)
 a = ap.parse_args()
 if a.case:
  print('RESULT ' + json.dumps(one_case(a.case)))
  return
 report = {'schema_version': 'x2-trim-control-v1', 'cases': {}}
 for case in ('large', 'small', 'pinned'):
  done = subprocess.run([sys.executable, str(Path(__file__).resolve()),
                         '--case', case], capture_output=True, text=True)
  line = [ln for ln in done.stdout.splitlines() if ln.startswith('RESULT ')]
  if not line:
   raise ValueError(f'the case {case} printed no result. Exit {done.returncode}. '
                    f'stderr: {done.stderr.strip().splitlines()[-3:]}')
  entry = json.loads(line[-1][len('RESULT '):])
  report['cases'][case] = entry
  print(f"  {case:7} free devolveu {entry['returned_by_free_mib']:8.1f} MiB  "
        f"trim devolveu {entry['returned_by_trim_mib']:8.1f} MiB  "
        f"codigo {entry['malloc_trim_said_released']}", flush=True)
 control = report['cases']['pinned']
 asked = control['allocated_mib'] - control['base_mib']
 share = control['returned_by_trim_mib'] / asked if asked else 0.0
 floor = 0.5
 if share < floor:
  raise ValueError(
      f'the control returned {control["returned_by_trim_mib"]:.1f} MiB of the '
      f'{asked:.1f} MiB it held, a share of {share:.2f}, under the {floor} this '
      f'test needs. With the automatic trim pinned off the explicit call is the '
      f'only thing that can return that memory, so a low share here is a broken '
      f'reading and not a host where the trim does nothing.')
 report['control'] = {'case': 'pinned', 'share_returned': share,
                      'floor': floor, 'passed': True}
 report['reading'] = (
     'What this establishes, and only this: the call resolves, it runs, and the '
     'reading detects a return of hundreds of MiB when there is one. In the three '
     'synthetic patterns here glibc gives the memory back on free and the explicit '
     'call finds almost nothing, except where the automatic trim is pinned off.')
 report['what_it_does_not_establish'] = (
     'What the model does. These are bytearrays in a loop and the model is torch '
     'with a caching allocator and a different pattern, and the two need not '
     'behave alike. An earlier version of this file read the synthetic result as a '
     'prediction that the trim would find little inside the model. The measurement '
     'refuted it: in A0 at 15 s the trim returned 2.17 GiB at the xeus boundary '
     'and 4.80 GiB over one call, and the resident floor between phases fell from '
     'about 3.0 GiB to 0.83. The prediction was wrong and the control was not: a '
     'control says what an instrument can see, never what the subject will do.')
 if a.output:
  a.output.parent.mkdir(parents=True, exist_ok=True)
  a.output.write_text(json.dumps(report, indent=1, sort_keys=True) + '\n')
  print('written:', a.output)


if __name__ == '__main__':
 main()
