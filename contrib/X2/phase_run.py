#!/usr/bin/env python3
"""The phase that sets the peak, per option and per duration.

A separate runner rather than a flag on cost_run.py, because the phase probes
reset the resident high-water mark at every boundary and that is exactly the
quantity cost_run.py reports. Mixing them would spoil the figures that module
already published. Here the overall peak is deliberately not measured: it is in
cost-with-e1.json and this file answers a different question.

Same arms as the cost measurement: the E1 hook installed and its guard reading
zero retained attention maps, the option applied by the installers that
produced the features, four threads, one option per process, warmed up once on
a discarded call so no duration pays for filling the page cache.
"""
import argparse, json, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'speech'), str(HERE)]
import options as O                                                          # noqa: E402
import phase_peaks                                                           # noqa: E402
from cost_run import (install_option, install_e1_with_guard, check_e1,        # noqa: E402
                      verify_recordings)


def suffix(a):
 """The part of the file name that says which arm this is."""
 return ('' if not a.no_e1 else '-no-e1') + ('-trim' if a.trim else '')


def main():
 ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
 ap.add_argument('--option', required=True)
 ap.add_argument('--recordings', type=Path, required=True)
 ap.add_argument('--record', type=Path, required=True)
 ap.add_argument('--resources', type=Path, required=True)
 ap.add_argument('--output', type=Path, required=True)
 ap.add_argument('--seconds', type=int, nargs='+', default=[15, 60, 120])
 ap.add_argument('--threads', type=int, default=4)
 ap.add_argument('--extractor', type=Path, default=ROOT / 'configs/extractor.json')
 ap.add_argument('--trim', action='store_true',
                 help='call malloc_trim(0) at every phase boundary and record the '
                      'resident size on both sides of the call, which is what the '
                      'trim actually returned')
 ap.add_argument('--replicates', type=int, default=1,
                 help='how many times to measure each duration. The peak question '
                      'needs more than one, because a margin smaller than the '
                      'spread it rests on is not a verdict')
 ap.add_argument('--no-e1', action='store_true',
                 help='the arm without the hook, for the contrast')
 a = ap.parse_args()

 if a.option not in O.OPTIONS:
  raise ValueError(f'{a.option} is not an option of this module')
 record = json.loads(a.record.read_text())
 checked = verify_recordings(a.recordings, record)

 import torch
 torch.set_num_threads(a.threads)
 torch.set_num_interop_threads(a.threads)

 handle, seen, applied = install_option(a.option)
 e1 = None
 if not a.no_e1:
  e1_handle, e1_guard, e1_seen = install_e1_with_guard()

 import extract_option as E
 scorer, meta = E.build_scorer(a.extractor)
 plain = [b for b in scorer.blocks if b not in ('ipa', 'phoneticxeus')]
 print(f'blocks {scorer.blocks}, phases {plain + ["phoneticxeus"]}', flush=True)

 report = {'schema_version': 'x2-phase-peaks-v1', 'option': a.option,
           'e1_installed': not a.no_e1, 'threads': a.threads,
           'environment': O.environment(), 'phase_order': plain + ['phoneticxeus'],
           'replicates_per_duration': a.replicates,
           'trim_at_every_boundary': a.trim,
           'by_duration': {}}

 # Counters read at every phase boundary, so each figure belongs to a phase.
 # The first version of this runner captured the installer's receipt and wrote
 # none of it, and had no refusal for an option that never reached the model.
 # That made the A1 and A3 rows of its table labels rather than measurements:
 # they were believable only because their numbers differed from A0, which is
 # inference and not a receipt.
 # `applied` is the reader install_option returns, not a number, and the field
 # it reads differs between the options: A1 counts patched instances and A3
 # counts replaced layers. Reading seen['patched'] directly would have returned
 # zero for every A3 run and tripped the refusal below on a correct run.
 counters = {'instances_patched_by_the_option': lambda: applied() or 0}
 if not a.no_e1:
  counters['attention_forwards'] = lambda: e1_seen.get('attention_forwards', 0)

 # Warm the page cache once, with no probes, so the first measured duration
 # does not carry the cost of reading 7.6 GiB of weights from disk.
 first = min(checked)
 warm = Path(checked[first]['path'])
 started = time.perf_counter()
 E.extract_one(scorer, warm, warm.with_suffix('.txt').read_text().strip(), a.resources)
 report['warmup_seconds_discarded'] = time.perf_counter() - started
 print(f"warmed up in {report['warmup_seconds_discarded']:.1f} s, discarded", flush=True)

 for seconds in a.seconds:
  if seconds not in checked:
   raise ValueError(f'{seconds} s is not among the verified recordings')
  wav = Path(checked[seconds]['path'])
  text = wav.with_suffix('.txt').read_text().strip()
  tables = []
  for attempt in range(a.replicates):
   state, close = phase_peaks.install(plain, counters=counters, trim=a.trim)
   try:
    E.extract_one(scorer, wav, text, a.resources)
   finally:
    tables.append(close())
  # A copy, not the object itself. Assigning the list of replicates onto
  # tables[0] put that dict inside a list it already contained, and json.dumps
  # refused with "Circular reference detected" after all three durations of all
  # three replicates had been measured. Twenty minutes of measurement went to
  # the serializer. The guard below is the real lesson: the report is now
  # proved serializable at the first duration, so the next such fault costs one
  # duration instead of a run.
  table = dict(tables[0])
  if a.replicates > 1:
   # Every replicate is kept, and the spread is reported beside the figure, so a
   # reader never has to take a single measurement for a precise one.
   table['replicates'] = tables
   peaks = [r['peak_gib'] for r in tables]
   table['peak_spread_gib'] = max(peaks) - min(peaks)
   table['peak_mean_gib'] = sum(peaks) / len(peaks)
   table['phases_that_set_the_peak'] = [r['phase_that_sets_the_peak'] for r in tables]
   if a.trim:
    returned = [r['trim']['returned_in_total_gib'] for r in tables]
    table['trim_returned_spread_gib'] = max(returned) - min(returned)
    table['trim_returned_mean_gib'] = sum(returned) / len(returned)
  report['by_duration'][str(seconds)] = table
  try:
   serialized = json.dumps(report, indent=1, sort_keys=True, default=str)
  except ValueError as exc:
   raise ValueError(
       f'the report cannot be serialized after the {seconds} s duration: {exc}. '
       f'Refusing here rather than at the end, because at the end the whole run '
       f'has been measured and is lost.') from exc
  # And written, not only proved writable. A fault anywhere after this point
  # then costs the last duration instead of the run. The final report replaces
  # this file.
  a.output.mkdir(parents=True, exist_ok=True)
  partial = a.output / f'phases-{a.option}{suffix(a)}.partial.json'
  partial.write_text(serialized + '\n')
  parts = '  '.join(f"{p} {table['phases'][p]['hwm_gib']:.3f}"
                    for p in report['phase_order'])
  held = '  '.join(f"{p} {table['phases'][p]['rss_before_gib']:.3f}"
                   for p in report['phase_order'])
  touched = '  '.join(
      f"{p} {table['phases'][p]['instances_patched_by_the_option_in_this_phase']}"
      for p in report['phase_order'])
  print(f"{seconds:3d} s  peak    {parts}   sets the peak: "
        f"{table['phase_that_sets_the_peak']}", flush=True)
  print(f"{seconds:3d} s  resident {held}", flush=True)
  print(f"{seconds:3d} s  patched  {touched}", flush=True)

 if not a.no_e1:
  e1_guard.remove(); e1_handle.remove()
  report['e1'] = check_e1(e1_seen, f'the phase run of {a.option}')
 handle.remove()
 if not report['by_duration']:
  raise ValueError('no duration produced a phase table')
 # The refusal cost_run.py has and this runner did not. An option that never
 # reached the model produces the figures of the unmodified release, and a table
 # labelled A1 or A3 that holds the release's numbers is worse than no table.
 # The installer's record goes in for every option, A0 included, where it is the
 # static statement that nothing was changed. Only the refusal below is about the
 # options that do change something.
 report['option_record'] = {k: v for k, v in seen.items()
                            if isinstance(v, (int, float, str, bool, type(None)))}
 if a.option != 'A0':
  total = sum(table['phases'][p]['instances_patched_by_the_option_in_this_phase']
              for table in report['by_duration'].values()
              for p in report['phase_order'])
  if total <= 0:
   raise ValueError(
       f'{a.option} patched no instance in any phase of any duration, so these '
       f'figures belong to the unmodified release and must not be published '
       f'under that name. Record: {seen}')
  report['instances_patched_in_total'] = total
  # The record is read here and not where the report is built. Read there it is
  # a snapshot of the installer before any encoder exists, so it came out as
  # patched 0 for A1 and layers_replaced 0 for A3 while the per-phase columns of
  # the same file read 38 and 558. A receipt that contradicts the measurement
  # beside it is worse than no receipt, because the zero is the number a reader
  # trusts.
  final = applied() or 0
  report['instances_patched_by_the_end'] = final
  if final < total:
   raise ValueError(
       f'the installer reports {final} patched by the end and the phases sum to '
       f'{total}. Both read the same counter, which only grows, so one of the two '
       f'is not reading what it claims to read')
 a.output.mkdir(parents=True, exist_ok=True)
 # These two are set where the report is built and not here. A partial file
 # written before this line reached it would not say which arm it belongs to,
 # and a partial that cannot identify itself does not serve the purpose it
 # exists for. Found by running the comparison against a partial file.
 target = a.output / f'phases-{a.option}{suffix(a)}.json'
 target.write_text(json.dumps(report, indent=1, sort_keys=True, default=str) + '\n')
 partial = a.output / f'phases-{a.option}{suffix(a)}.partial.json'
 if partial.exists():
  partial.unlink()
 print(f'\nwritten: {target}')


if __name__ == '__main__':
 main()
