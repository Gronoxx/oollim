"""Print the phase table from the files phase_run.py wrote.

Two columns per phase, both read from /proc/self/status by phase_peaks.py:

 peak      VmHWM over that phase alone, the high-water mark having been reset at
           the phase boundary. The maximum of this column is a lower bound on the
           peak of the whole call, never the peak itself: the probes reset the
           counter three times, so anything peaking between phases is not in it.
           The whole-call peak lives in cost-with-e1.json, measured without probes.
 resident  VmRSS at the boundary that opens the phase. It is the resident floor at
           that instant and it includes the interpreter, torch, the audio and the
           scorer. It is not a measure of memory the process failed to release.

This script only reads and formats. It computes nothing that is not in the files.
"""
import argparse
import json
import pathlib


def rows(report):
 for secs in sorted(report['by_duration'], key=int):
  d = report['by_duration'][secs]
  for phase in report['phase_order']:
   e = d['phases'][phase]
   yield int(secs), phase, e['hwm_gib'], e['rss_before_gib'], d
   
   
def main():
 ap = argparse.ArgumentParser()
 ap.add_argument('--phases', required=True, help='directory holding phases-*.json')
 a = ap.parse_args()
 found = sorted(pathlib.Path(a.phases).glob('phases-*.json'))
 if not found:
  raise ValueError(f'no phases-*.json under {a.phases}, so there is no table to print')
 print(f'{"option":7} {"E1":4} {"s":>4} {"phase":13} {"peak GiB":>9} {"resident GiB":>13}')
 for path in found:
  report = json.loads(path.read_text())
  e1 = 'yes' if report.get('e1_installed') else 'no'
  seen = None
  for secs, phase, peak, resident, d in rows(report):
   if secs != seen:
    seen = secs
   print(f'{report["option"]:7} {e1:4} {secs:4} {phase:13} {peak:9.3f} {resident:13.3f}')
  for secs in sorted(report['by_duration'], key=int):
   d = report['by_duration'][secs]
   print(f'{report["option"]:7} {e1:4} {int(secs):4} {"= peak":13} {d["peak_gib"]:9.3f}'
         f'   set by {d["phase_that_sets_the_peak"]}')
  info = report.get('e1', {})
  if report.get('e1_installed'):
   # The guard that makes the with-E1 arm an arm and not a label.
   if info.get('retained_after_e1') != 0 or not info.get('attention_forwards'):
    raise ValueError(f'{path.name} claims E1 but reports '
                     f'{info.get("attention_forwards")} attention forwards and '
                     f'{info.get("retained_after_e1")} retained maps, so the hook '
                     f'was not doing the thing the arm is named after')
   print(f'{"":7} {"":4} {"":4} E1 proved active: {info["attention_forwards"]} '
         f'attention forwards, {info["retained_after_e1"]} maps retained')
  print()
   
   
if __name__ == '__main__':
 main()
