"""Prove the persistent encoder path before any pass uses it.

Twenty fixed recordings through the release path and then through the persistent
path, in one process, compared bit for bit and block by block. It also measures
what the persistent path costs in memory, because holding the three encoders at
once undoes the release's "one encoder resident at a time" and that trade has to
be a figure rather than a guess.

The time figures here are not a measurement of either path: this runs on a
shared machine by design, since identity does not care. The clean timing of both
paths belongs to item 4 of the queue.
"""
import argparse
import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'speech'), str(HERE)]
import machine                                                              # noqa: E402
import manifests                                                            # noqa: E402
import options as O                                                         # noqa: E402
import persistent                                                           # noqa: E402


def chosen_option(ap, a):
 """The installer both paths will carry, and the field that counts its work.

 The installers are the pass runner's own, not a second set written here, and
 the counting field is the runner's own table, so this check and the pass read
 the same name. Validated before any file is opened, because an argument
 contradiction that is caught after the manifest is read reports a missing file
 instead of the contradiction.
 """
 import extract_option as E
 installers = {'A0': E.install_a0, 'A1': E.install_a1, 'A3': E.install_a3}
 if a.option == 'A5':
  if not a.window:
   ap.error('A5 needs --window in seconds')
  option = lambda: E.install_a5(a.window)
 elif a.option in installers:
  if a.window:
   ap.error(f'--window was given with {a.option}, which has no window')
  option = installers[a.option]
 else:
  ap.error(f'{a.option} is not installed by this check. '
           f'Only {sorted(list(installers) + ["A5"])} are.')
 touched_field = E.TOUCHED_FIELD.get(a.option)
 if a.option != 'A0' and not touched_field:
  ap.error(f'there is no touched-count field for {a.option} in the runner, so '
           f'this check could not tell an applied option from an unapplied one')
 return option, touched_field


def self_check():
 """Does the pass runner refuse --persistent with nothing to re-check it?

 The identity of the persistent path is proved over twenty recordings and a
 pass is of thousands, so the runner refuses the flag without a reference
 store, which is what re-checks it as the pass runs. This is that refusal, and
 it is here rather than in a note because an armed guard nobody has fired is
 not a guard.

 The refusal is an argument contradiction and fires before anything is opened,
 which is why no manifest and no store are given here. The two machine guards
 are stubbed anyway, so that this check does not depend on the refusal staying
 ahead of them.

 The other direction is not checked here, because the pass checks it: `close`
 refuses a run labelled persistent in which no build was avoided, and the
 report of every such pass carries the count.
 """
 import machine
 ok = True
 kept = (machine.refuse_if_our_work_is_running, machine.refuse_unless_clean)
 machine.refuse_if_our_work_is_running = lambda *a, **k: True
 machine.refuse_unless_clean = lambda *a, **k: True
 kept_argv = sys.argv
 try:
  import extract_option as E
  # No manifest and no store, and none is read: the refusal is an argument
  # contradiction and fires before anything is opened.
  sys.argv = ['extract_option.py', '--option', 'A1',
              '--manifest', 'a-manifest-this-check-never-opens.json',
              '--resources', str(ROOT / 'speech/resources'),
              '--output', '/dev/null/nowhere',
              '--not-a-measurement', 'the refusal check of the persistent flag',
              '--persistent']
  try:
   E.main()
  except SystemExit as problem:
   message = str(problem)
   if 'refused' in message and 'reference-store' in message:
    print('refused --persistent without a reference store')
   else:
    print(f'FAILED: it exited with {message!r}')
    ok = False
  else:
   print('FAILED: it accepted --persistent with no reference store')
   ok = False

  # The arguments of this check itself, which choose which option both paths
  # carry. A contradiction here would run the wrong comparison and the file
  # would say it ran the right one.
  for argv, why in (
    (['--option', 'A5', '--manifest', 'm', '--resources', 'r', '--output', 'o'],
     'A5 with no window'),
    (['--option', 'A1', '--window', '5', '--manifest', 'm', '--resources', 'r',
      '--output', 'o'], 'a window with an option that has none'),
    (['--option', 'A9', '--manifest', 'm', '--resources', 'r', '--output', 'o'],
     'an option this check does not install')):
   sys.argv = ['persistent_check.py'] + argv
   try:
    main()
    print(f'  FAILED: it accepted {why}')
    ok = False
   except SystemExit as problem:
    if problem.code in (0, None):
     print(f'  FAILED: it accepted {why}')
     ok = False
    else:
     print(f'  refused {why}')

  # A1 reads whether an instance already carries its change from the instance
  # itself. The first form kept a set of id(module), and the release path frees
  # every encoder after every utterance, so a new instance can land on the
  # address of a freed one and read as already patched. The collision cannot be
  # forced here, so it is stated: the address of a fresh instance is put into
  # the set the old form kept, and the two forms are asked the same question.
  import attention as A

  class Plain:
   pass

  done, fresh, bound = Plain(), Plain(), Plain()
  done.use_sdpa = True
  setattr(bound, A.FLAG, lambda: None)
  addresses = {id(done), id(fresh)}
  assert id(fresh) in addresses, 'the stated collision'
  for instance, expected, what in ((done, True, 'the flag of a model that has one'),
                                   (bound, True, 'the forward the patch module bound'),
                                   (fresh, False, 'an instance that carries neither')):
   got = E.attention_is_patched(instance)
   if got is not expected:
    print(f'  FAILED: {what} read as {got}')
    ok = False
  if ok:
   print('  A1 reads the instance and not its address, so an instance whose '
         'address was seen before is still patched')

  # And A1 changes an instance before its own forward is bound. PyTorch binds
  # forward_call before it runs the pre-hooks, so an instance whose forward is
  # replaced inside its own pre-hook still runs the forward it was called with.
  # The release path builds the encoder, runs one forward and frees it, so for
  # that path there was no next call and the replacement never ran. The option
  # now changes the instances from the pre-hook of a module above them, and this
  # is the property that says so: by the time the parent's own forward body
  # runs, the child already carries the change, on a parent built fresh.
  import torch

  class Attention(torch.nn.Module):
   def __init__(self):
    super().__init__()
    self.attn = torch.zeros(2)

   def forward(self, x):
    return x

  Attention.__name__ = E.PLAIN
  Attention.__module__ = E.ATTENTION_MODULES[0]

  class Carrier(torch.nn.Module):
   def __init__(self):
    super().__init__()
    self.inside = Attention()
    self.saw = None

   def forward(self, x):
    self.saw = E.attention_is_patched(self.inside)
    return x

  handle, a1_seen = E.install_a1()
  try:
   for trial in (1, 2):
    fresh = Carrier().eval()
    with torch.inference_mode():
     fresh(torch.zeros(1))
    if fresh.saw is not True:
     print(f'  FAILED: on a fresh parent, call {trial}, the instance was not '
           f'changed before the parent ran')
     ok = False
  finally:
   handle.remove()
  if a1_seen['patched'] != 2 or a1_seen['models_walked'] < 2:
   print(f'  FAILED: the receipt says {a1_seen}')
   ok = False
  elif ok:
   print('  A1 changes an instance from the pre-hook of a module above it, so '
         'a fresh encoder carries the change on its only forward')

  # A3 had the same pattern and now marks the module it has walked. Run over a
  # module with two linear layers: the first forward converts them and the
  # second finds the mark instead of walking again. The engine A3 pins is this
  # machine's, so a build without it says so rather than failing.
  try:
   handle, seen = E.install_a3()
  except RuntimeError as problem:
   print(f'  A3 not checked here: {problem}')
   handle = None
  if handle is not None:
   class Small(torch.nn.Module):
    def __init__(self):
     super().__init__()
     self.first = torch.nn.Linear(4, 4)
     self.second = torch.nn.Linear(4, 4)

    def forward(self, x):
     return self.second(self.first(x))

   try:
    small = Small().eval()
    with torch.inference_mode():
     small(torch.zeros(1, 4))
     after_one = dict(seen)
     small(torch.zeros(1, 4))
     after_two = dict(seen)
   finally:
    handle.remove()
   wanted = ((after_one['layers_replaced'], 2, 'two layers on the first forward'),
             (after_one['already_converted'], 0, 'nothing already converted'),
             (after_two['layers_replaced'], 2, 'no second conversion'),
             (getattr(small, E.A3_DONE, False), True, 'the mark on the module'),
             # The two totals the receipt has to carry, equal: every linear
             # layer the option named came out quantized.
             (after_two['linear_layers_named'], 2, 'the layers the option names'),
             (after_two['linear_layers_quantized'], 2, 'the layers quantized'))
   if not after_two['already_converted']:
    print('  FAILED: the second forward did not find the mark')
    ok = False
   for got, expected, what in wanted:
    if got != expected:
     print(f'  FAILED: {what}, got {got!r} and not {expected!r}')
     ok = False
   if ok:
    print('  A3 marks the module it walked, so the second forward finds the '
          'mark and not an address')

  # And the stats of the hashing cache are read rather than trusted, because a
  # flag that did nothing would make the proof say the pair of deviations a
  # pass carries is harmless on the strength of one of them.
  for stats, expected, what in (
      ({'enabled': True, 'calls': 983, 'misses': 50, 'bytes': 5879927608},
       None, 'a cache that ran'),
      ({'enabled': False, 'calls': 0, 'misses': 0, 'bytes': 0},
       'say it is off', 'a cache that is off'),
      ({'enabled': True, 'calls': 0, 'misses': 0, 'bytes': 0},
       'never asked', 'a cache nothing asked'),
      ({'enabled': True, 'calls': 12, 'misses': 0, 'bytes': 0},
       'never filled', 'a cache that hashed nothing')):
   got = persistent.hashing_problem(stats)
   if expected is None and got is not None:
    print(f'  FAILED: {what} was refused with {got!r}')
    ok = False
   elif expected is not None and (got is None or expected not in got):
    print(f'  FAILED: {what} gave {got!r}')
    ok = False
  if ok:
   print('  the stats of the hashing cache are refused when it is off, when '
         'nothing asked it and when it hashed nothing')
  return ok
 finally:
  machine.refuse_if_our_work_is_running, machine.refuse_unless_clean = kept
  sys.argv = kept_argv


def main():
 ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
 ap.add_argument('--self-check', action='store_true',
                 help='the pass runner refuses --persistent without a '
                      'reference store, and nothing heavy is loaded')
 ap.add_argument('--manifest', type=Path, action='append', required=False)
 ap.add_argument('--corpus-root', default=None,
                 help='the work directory holding the corpus, when it cannot '
                      'be derived from the location of this file')
 ap.add_argument('--verify-once', action='store_true',
                 help='install the hashing cache on the test path, which is the '
                      'second deviation a pass carries. The reference keeps '
                      'verifying its assets the way the release does, or it is '
                      'not the reference')
 ap.add_argument('--resources', type=Path)
 ap.add_argument('--output', type=Path)
 ap.add_argument('--option', default='A0',
                 help='the option to install for both paths. The identity of '
                      'the persistent path was proved for A0, and the options '
                      'act where the encoder is built, so each one that will '
                      'use the path is proved again')
 ap.add_argument('--window', type=float,
                 help='the window of A5, in seconds')
 ap.add_argument('--threads', type=int, default=4)
 ap.add_argument('--extractor', type=Path, default=ROOT / 'configs/extractor.json')
 a = ap.parse_args()
 if a.self_check:
  raise SystemExit(0 if self_check() else 1)
 option, touched_field = chosen_option(ap, a)
 for needed in ('manifest', 'resources', 'output'):
  if getattr(a, needed) is None:
   ap.error(f'--{needed} is needed unless --self-check is passed')

 machine.refuse_if_our_work_is_running('the persistent path check')

 import torch
 torch.set_num_threads(a.threads)
 torch.set_num_interop_threads(a.threads)
 import extract_option as E

 rows = []
 for path in a.manifest:
  # Through manifests.py, so a manifest written without a machine in it reads
  # here and every file is checked against the digest it records.
  rows.extend(manifests.load(path, a.corpus_root))
 seen = {}
 for row in rows:
  if row['recording_id'] in seen:
   raise ValueError(f"{row['recording_id']} appears twice in the manifests, so "
                    f'the comparison would compare a recording with itself')
  seen[row['recording_id']] = True

 scorer, meta = E.build_scorer(a.extractor)
 before = machine.conditions()
 started = time.perf_counter()
 hashing = (lambda: E.verify_once(True)) if a.verify_once else None
 report = persistent.check_identity(E.extract_one, scorer, rows, a.resources,
                                    option=option,
                                    touched_field=touched_field,
                                    hash_once_on_the_test_path=hashing)
 report['verify_once_on_the_test_path'] = bool(a.verify_once)
 report['option'] = a.option
 report['window_seconds'] = a.window
 report['seconds_for_both_paths'] = time.perf_counter() - started
 report['timings_are_not_a_measurement'] = True
 report['machine_before'] = before
 report['machine_after'] = machine.conditions()
 report['weights_gib'] = persistent.WEIGHTS_GIB
 report['note'] = (
     'Identity only. Both paths ran on a shared machine, so neither time here is '
     'a measurement of either path, and the peak is not the peak of a pass: the '
     'release path ran first in the same process and left its own high-water '
     'mark behind.')
 report['schema_version'] = 'x2-persistent-identity-v1'
 report['environment'] = O.environment()
 a.output.parent.mkdir(parents=True, exist_ok=True)
 a.output.write_text(json.dumps(report, indent=1, sort_keys=True, default=str) + '\n')
 print(f"\noption {a.option}, identical: {report['identical']}")
 if report.get('touched_per_build'):
  row = report['touched_per_build']
  print(f"  {row['field']}: {row['per_call_per_build']:.3f} per build by call, "
        f"{row['persistent_per_build']:.3f} held, agree {row['agree']}")
 for name, row in report['by_block'].items():
  print(f"  {name:14} width {row['width']:5d}  max {row['max_abs_difference']:.3e}  "
        f"recordings differing {row['recordings_that_differ']}")
 print('written:', a.output)
 # The refusal comes after the file, so a failing run leaves its measurement
 # behind. The first form raised inside the comparison and the twenty
 # recordings of the failing run were lost with the exception.
 if report['problems']:
  raise SystemExit('\n'.join(['the proof did not pass, and the report above is '
                              'written:'] + report['problems']))


if __name__ == '__main__':
 main()
