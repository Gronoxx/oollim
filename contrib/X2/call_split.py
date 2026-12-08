"""Where does a scoring call spend its time? Build, forward, or the rest?

The choice between three ways of walking the corpus turns on this one number.
If the fixed cost of a call is almost all encoder construction, then holding the
encoders, or walking the corpus once per encoder, removes almost all of it. If a
large part is the audio, the dictionary and the checksum checks, then walking
once per encoder pays that part three times and may lose to holding all three.

Measured by timing the release's own steps in place, with no change to what it
computes. `build_encoder` and `PhoneticXeus` are wrapped to time construction,
`read_audio` to time the decode, `text_to_phones` to time the reference, and
`sha256` to time the checksum checks. Everything that is not one of those is
the remainder, which is the forwards and the pooling.

The ratio is what this is for, and a ratio survives contention better than the
times do: another project's work slows every part. The absolute times are
reported and are not a measurement of anything.
"""
import argparse
import json
import sys
import time
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'speech'), str(HERE)]
import machine                                                              # noqa: E402
import options as O                                                         # noqa: E402


def install(totals, counts):
 """Time the named steps of the release call, in place."""
 import pronunciation.encoders as encoders
 import pronunciation.fusion as fusion
 import pronunciation.phonetic as phonetic
 import pronunciation.audio as audio
 import pronunciation.text_reference as text_reference
 import pronunciation.scoring as scoring

 # (module, attribute, original) triples, so closing is a loop over what was
 # changed and not a lookup that has to rediscover it. A close that resolves
 # modules by name can silently leave the release patched for the next run.
 restore = []

 # Exclusive time, not inclusive. sha256 is called from inside build_encoder,
 # through verify_file, so timing both inclusively counted those seconds twice
 # and the named steps summed to 187.6 s of a 139.4 s call. The refusal at the
 # end caught that rather than publishing shares adding to 135 per cent. Each
 # frame now subtracts the time its nested wrapped calls consumed.
 nested = []

 def timed(name, function):
  def wrapper(*args, **kwargs):
   started = time.perf_counter()
   nested.append(0.0)
   try:
    return function(*args, **kwargs)
   finally:
    elapsed = time.perf_counter() - started
    children = nested.pop()
    totals[name] += elapsed - children
    counts[name] += 1
    if nested:
     nested[-1] += elapsed
  return wrapper

 if encoders.build_encoder is not fusion.build_encoder:
  raise ValueError('the two bindings of build_encoder already differ, so one of '
                   'them is someone else\'s patch')

 # One wrapper for build_encoder, set on both bindings, so the two bindings do
 # not time the same construction twice. The others are imported by name into
 # the modules that call them, so each binding is wrapped where it is read.
 shared = timed('build_encoder', encoders.build_encoder)
 for module, attribute, wrapper in (
         (encoders, 'build_encoder', shared),
         (fusion, 'build_encoder', shared),
         (phonetic, 'PhoneticXeus',
          timed('build_phoneticxeus', phonetic.PhoneticXeus)),
         (audio, 'read_audio', None),
         (fusion, 'read_audio', None),
         (encoders, 'sha256', None),
         (fusion, 'sha256', None),
         (text_reference, 'text_to_phones', None),
         (fusion, 'text_to_phones', None),
         # Called on every call, at fusion.py line 101, inside the argument list
         # of text_to_phones, so it parses the 126,052 entry dictionary once per
         # recording and its cost hid inside "the rest".
         (text_reference, 'load_dictionary', None),
         (fusion, 'load_dictionary', None),
         (scoring, 'masked_pool', None),
         (fusion, 'masked_pool', None)):
  if not hasattr(module, attribute):
   continue
  original = getattr(module, attribute)
  restore.append((module, attribute, original))
  setattr(module, attribute, wrapper or timed(attribute, original))

 def close():
  for module, attribute, original in reversed(restore):
   setattr(module, attribute, original)
  left = [f'{m.__name__}.{k}' for m, k, v in restore
          if getattr(m, k) is not v]
  if left:
   raise ValueError(f'these bindings were not restored: {left}. The release is '
                    f'still wrapped and the next run in this process would be '
                    f'timing through it.')
  if not counts['build_encoder']:
   raise ValueError('build_encoder was never called, so nothing was timed and '
                    'the split would be a table of zeros')
 return close


def main():
 ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
 ap.add_argument('--manifest', type=Path, required=True)
 ap.add_argument('--resources', type=Path, required=True)
 ap.add_argument('--output', type=Path, required=True)
 ap.add_argument('--limit', type=int, default=5)
 ap.add_argument('--threads', type=int, default=4)
 ap.add_argument('--extractor', type=Path, default=ROOT / 'configs/extractor.json')
 a = ap.parse_args()

 machine.refuse_if_our_work_is_running('the call split')

 import torch
 torch.set_num_threads(a.threads)
 torch.set_num_interop_threads(a.threads)
 import extract_option as E

 rows = json.loads(a.manifest.read_text())['rows'][:a.limit]
 scorer, meta = E.build_scorer(a.extractor)
 totals, counts = defaultdict(float), defaultdict(int)
 close = install(totals, counts)
 wall = 0.0
 try:
  for row in rows:
   started = time.perf_counter()
   E.extract_one(scorer, row['audio_path'], row['reference_text'], a.resources)
   wall += time.perf_counter() - started
 finally:
  close()

 named = sum(totals.values())
 report = {'schema_version': 'x2-call-split-v1', 'recordings': len(rows),
           'threads': a.threads,
           'seconds_in_the_calls': wall,
           'seconds_per_call': wall / len(rows),
           'by_step': {k: {'seconds_exclusive': v, 'calls': counts[k],
                           'share_of_the_call': v / wall}
                       for k, v in sorted(totals.items())},
           'times_are_exclusive': 'each step excludes the time of the wrapped '
                                  'steps it calls, so the shares partition the '
                                  'call instead of overlapping',
           'the_rest': {'seconds': wall - named,
                        'share_of_the_call': (wall - named) / wall,
                        'what_it_is': 'the forwards and the pooling, which is '
                                      'everything not named above'},
           'timings_are_not_a_measurement': True,
           'note': 'the ratio is the figure this is for. The absolute times share '
                   'the machine with other work and are not a measurement.',
           'machine': machine.conditions(), 'environment': O.environment()}
 if named > wall:
  raise ValueError(f'the named steps sum to {named:.1f} s and the calls took '
                   f'{wall:.1f} s. A step is being counted inside another, so '
                   f'the shares do not partition the call.')
 a.output.parent.mkdir(parents=True, exist_ok=True)
 a.output.write_text(json.dumps(report, indent=1, sort_keys=True) + '\n')
 print(f'{len(rows)} calls, {wall / len(rows):.2f} s per call')
 for name, row in report['by_step'].items():
  print(f"  {name:20} {row['seconds_exclusive'] / len(rows):7.2f} s per call  "
        f"{row['share_of_the_call']:6.1%}  {row['calls']} calls")
 print(f"  {'the rest':20} {report['the_rest']['seconds'] / len(rows):7.2f} s "
       f"per call  {report['the_rest']['share_of_the_call']:6.1%}")
 print('written:', a.output)


if __name__ == '__main__':
 main()
