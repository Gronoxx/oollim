#!/usr/bin/env python3
"""Turn two readings of a partition into the two stores the equivalence test reads.

Amendment 3 asks the test partition to be evaluated with the same equivalence
tests as the development work, as confirmation. `equivalence.py` is that test and
it reads one store per side with exactly one prediction per construct, which is
the shape the refit of an option writes. A reading of the partition writes one
store with thirty predictions in it, five selection rules by three constructs by
two systems, so the two do not meet.

This is the adapter between them, and it reads predictions that already exist.
It does not evaluate anything and it does not touch the partition, which
amendment 7 allows to be read once and which was read on 18 November 2026.

One pair of stores per system and rule, because a paired test needs the same
quantity on both sides: the released heads applied to the features, which is the
sensitivity reading, and a refit on the training manifest, which is the primary
one, are different quantities and a difference between them is not an effect of
the option.

The refusals, each of which has a sample in the self-check:

 - a recording identifier set that differs between the two readings, before
   anything is written rather than inside the test
 - targets that differ for the same recording, which would mean the two readings
   are not of the same partition
 - a speaker that differs for the same recording, for the same reason
 - a system and rule absent from a reading, naming what that reading holds
 - a construct that matches no key or more than one

    python contrib/X2/reading_store.py --self-check
    python contrib/X2/reading_store.py \\
        --baseline .../X4/results/predictions.npz --baseline-label A0 \\
        --option .../window-10/predictions.npz --option-label A5w10 \\
        --system S2 --rule banded_3ratio_spearman --output .../pair-s2-banded
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np

CONSTRUCTS = ('accuracy', 'fluency', 'prosody')
CARRIED = ('recording_ids', 'speakers', 'targets')


def read(path):
 """A reading's predictions, with the three columns the test needs beside them."""
 store = np.load(Path(path), allow_pickle=False)
 missing = [name for name in CARRIED if name not in store.files]
 if missing:
  raise ValueError(f'{path} carries no {missing}, so the rows could not be '
                   f'paired by identifier and the test would pair by position')
 keys = [name for name in store.files if name.count('|') == 3]
 if not keys:
  raise ValueError(f'{path} holds no prediction keyed system|rule|blocks|'
                   f'construct, so it is not a reading this adapter knows')
 return {'path': str(path),
         'ids': np.asarray(store['recording_ids']).astype(str),
         'speakers': np.asarray(store['speakers']).astype(str),
         'targets': np.asarray(store['targets'], float),
         'predictions': {name: np.asarray(store[name], float) for name in keys},
         'keys': keys}


def agree(baseline, option):
 """Both readings are of the same partition, or the pair is refused."""
 if list(baseline['ids']) != list(option['ids']):
  if set(baseline['ids']) != set(option['ids']):
   only_base = sorted(set(baseline['ids']) - set(option['ids']))[:3]
   only_option = sorted(set(option['ids']) - set(baseline['ids']))[:3]
   raise ValueError(
    f'the two readings hold different recordings, for example {only_base} only '
    f'in the baseline and {only_option} only in the option, so they are not '
    f'two readings of one partition')
  raise ValueError('the two readings hold the same recordings in a different '
                   'order, which this adapter does not reorder, because the '
                   'test it feeds pairs by identifier and a reorder here would '
                   'hide which file was out of order')
 for name in ('targets', 'speakers'):
  left, right = baseline[name], option[name]
  if left.shape != right.shape:
   raise ValueError(f'the {name} of the two readings have shapes {left.shape} '
                    f'and {right.shape}, so they are not of one partition')
  differ = np.nonzero(~(left == right).all(axis=tuple(range(1, left.ndim))
                                           if left.ndim > 1 else None)
                      if left.ndim > 1 else left != right)[0]
  if len(differ):
   first = baseline['ids'][differ[0]]
   raise ValueError(f'{len(differ)} recordings carry a different {name} in the '
                    f'two readings, the first being {first}, so one of the two '
                    f'is not a reading of this partition')
 return True


def one_per_construct(reading, system, rule):
 """The three predictions of one system and rule, refusing a silent pick."""
 chosen = {}
 for construct in CONSTRUCTS:
  prefix = f'{system}|{rule}|'
  names = [name for name in reading['keys']
           if name.startswith(prefix) and name.endswith('|' + construct)]
  if len(names) != 1:
   systems = sorted({name.split('|')[0] for name in reading['keys']})
   rules = sorted({name.split('|')[1] for name in reading['keys']})
   raise ValueError(
    f'{reading["path"]} holds {len(names)} predictions for {system} {rule} '
    f'{construct} and this adapter needs exactly one. It holds systems '
    f'{systems} and rules {rules}')
  chosen[construct] = names[0]
 return chosen


def write(reading, chosen, label, directory):
 """One store per side, named so the report says which side it was."""
 directory = Path(directory)
 directory.mkdir(parents=True, exist_ok=True)
 payload = {'recording_ids': reading['ids'], 'speakers': reading['speakers'],
            'targets': reading['targets']}
 written = {}
 for construct, name in chosen.items():
  system, rule, blocks, _ = name.split('|')
  key = f'{label}-{system}-{rule}|{blocks}|{construct}'
  payload[key] = reading['predictions'][name]
  written[construct] = key
 np.savez_compressed(directory / 'refit_predictions.npz', **payload)
 # Named by its last two parts, so the report is born without the absolute path
 # of a machine. The directory is the one the caller gave and already knows.
 return {'store': '/'.join((directory / 'refit_predictions.npz').parts[-2:]),
         'keys': written, 'rows': int(len(reading['ids']))}


def self_check():
 """Every refusal, and a round trip that has to come back bit for bit."""
 import tempfile

 def reading(ids, speakers, targets, values, rule='spearman', system='S1'):
  return {'path': 'in memory',
          'ids': np.asarray(ids).astype(str),
          'speakers': np.asarray(speakers).astype(str),
          'targets': np.asarray(targets, float),
          'predictions': {f'{system}|{rule}|xeus+xlsr|{c}': np.asarray(v, float)
                          for c, v in values.items()},
          'keys': [f'{system}|{rule}|xeus+xlsr|{c}' for c in values]}

 ids = ['a', 'b', 'c']
 speakers = ['1', '1', '2']
 targets = [[8.0, 9.0, 7.0], [6.0, 5.0, 6.0], [4.0, 3.0, 2.0]]
 values = {'accuracy': [8.1, 6.2, 4.3], 'fluency': [9.1, 5.2, 3.3],
           'prosody': [7.1, 6.2, 2.3]}
 base = reading(ids, speakers, targets, values)
 option = reading(ids, speakers, targets,
                  {c: [v + 0.25 for v in vs] for c, vs in values.items()})
 assert agree(base, option)

 # A different identifier set, and the same set in another order, are two
 # different mistakes and they get two different messages.
 for other, expected in (
     (reading(['a', 'b', 'd'], speakers, targets, values), 'different recordings'),
     (reading(['c', 'b', 'a'], speakers, targets, values), 'different order')):
  try:
   agree(base, other)
   raise AssertionError('a store that does not pair was accepted')
  except ValueError as problem:
   assert expected in str(problem), problem

 # Targets or speakers that differ mean the two readings are not of one
 # partition, and the message names the first recording that disagrees.
 moved = [list(row) for row in targets]
 moved[1][2] = 6.5
 try:
  agree(base, reading(ids, speakers, moved, values))
  raise AssertionError('a store with other targets was accepted')
 except ValueError as problem:
  assert 'different targets' in str(problem) and 'b' in str(problem), problem
 try:
  agree(base, reading(ids, ['1', '9', '2'], targets, values))
  raise AssertionError('a store with other speakers was accepted')
 except ValueError as problem:
  assert 'different speakers' in str(problem), problem

 # An absent system or rule is refused with what the reading does hold, since
 # the whole point of the message is to save the next guess.
 try:
  one_per_construct(base, 'S2', 'spearman')
  raise AssertionError('an absent system was accepted')
 except ValueError as problem:
  assert "systems ['S1']" in str(problem), problem
 try:
  one_per_construct(base, 'S1', 'damae')
  raise AssertionError('an absent rule was accepted')
 except ValueError as problem:
  assert "rules ['spearman']" in str(problem), problem

 # Two keys for one construct would make the choice a silent pick.
 crowded = reading(ids, speakers, targets, values)
 crowded['keys'].append('S1|spearman|xeus|accuracy')
 crowded['predictions']['S1|spearman|xeus|accuracy'] = np.asarray([0., 0., 0.])
 try:
  one_per_construct(crowded, 'S1', 'spearman')
  raise AssertionError('two keys for one construct were accepted')
 except ValueError as problem:
  assert 'needs exactly one' in str(problem), problem

 # The round trip. What the equivalence driver reads back has to be the same
 # bits, or the test would be run on numbers this adapter invented.
 sys.path.insert(0, str(Path(__file__).resolve().parent))
 import equivalence
 with tempfile.TemporaryDirectory() as box:
  report = write(base, one_per_construct(base, 'S1', 'spearman'), 'A0', box)
  assert report['rows'] == 3, report
  for construct in CONSTRUCTS:
   loaded = equivalence.load(box, construct)
   assert loaded['option'] == 'A0-S1-spearman', loaded['option']
   assert list(loaded['ids']) == ids, loaded['ids']
   original = base['predictions'][f'S1|spearman|xeus+xlsr|{construct}']
   assert np.array_equal(loaded['prediction'], original), construct
   assert np.array_equal(loaded['targets'], np.asarray(targets, float))
 print('self-check ok: a different identifier set, the same set in another '
       'order, other targets, other speakers, an absent system, an absent rule '
       'and two keys for one construct are each refused with their own '
       'message, and what the equivalence driver reads back is the same bits')


def main():
 ap = argparse.ArgumentParser(description=__doc__,
                              formatter_class=argparse.RawDescriptionHelpFormatter)
 ap.add_argument('--baseline', type=Path)
 ap.add_argument('--baseline-label', default='A0')
 ap.add_argument('--option', type=Path)
 ap.add_argument('--option-label', default='A5')
 ap.add_argument('--system', choices=('S1', 'S2'))
 ap.add_argument('--rule')
 ap.add_argument('--output', type=Path)
 ap.add_argument('--self-check', action='store_true')
 a = ap.parse_args()
 if a.self_check:
  self_check()
  return
 for needed in ('baseline', 'option', 'system', 'rule', 'output'):
  if getattr(a, needed) is None:
   ap.error(f'--{needed} is needed unless --self-check is passed')
 if a.baseline_label == a.option_label:
  ap.error('the two labels are the same, so the report of the test would not '
           'say which side was the baseline')

 baseline, option = read(a.baseline), read(a.option)
 agree(baseline, option)
 report = {'schema_version': 'x2-reading-store-v1',
           'system': a.system, 'rule': a.rule,
           'baseline': write(baseline, one_per_construct(baseline, a.system,
                                                         a.rule),
                             a.baseline_label, a.output / 'baseline'),
           'option': write(option, one_per_construct(option, a.system, a.rule),
                           a.option_label, a.output / 'option'),
           'read_from': {'baseline': '/'.join(Path(a.baseline).parts[-2:]),
                         'option': '/'.join(Path(a.option).parts[-2:])},
           'note': 'predictions that already existed, regrouped. No reading of '
                   'the partition happened here'}
 (a.output / 'reading-store.json').write_text(json.dumps(report, indent=1,
                                                         sort_keys=True) + '\n')
 print(f'{a.system} {a.rule}: {report["baseline"]["rows"]} rows per side, '
       f'written under {a.output}')


if __name__ == '__main__':
 main()
