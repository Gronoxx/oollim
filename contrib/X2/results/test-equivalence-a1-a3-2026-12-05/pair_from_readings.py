"""Three evaluator readings into the three stores `equivalence.py` reads.

What this does and does not do is in `PROTOCOL.md`, committed before it ran. In
short: the readings of the official test partition for A0, A1 and A3 exist and
the paired test of amendment 3 over them does not, because the evaluator does
not test and the step that tests refuses these options. This writes each
reading's released-configuration predictions into the shape the test reads,
under a new name, and changes no value.

It refuses rather than repairs, on four counts, each of which would otherwise
hand the test a comparison it would report as a result:

- the three arms must hold the same recording ids in the same order
- they must agree about the targets, which are the human scores
- each must hold exactly one array per construct under the chosen rule
- the store written must hold exactly one array per construct, which is what
  `equivalence.py` refuses on from the other side

Usage:
  python3 pair_from_readings.py --out <dir>      writes <dir>/A0, A1, A3
  python3 pair_from_readings.py --self-check     the proofs that it can refuse
"""
import argparse, hashlib, json, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.dirname(os.path.dirname(HERE)))))
CONSTRUCTS = ('accuracy', 'fluency', 'prosody')
# The released selection, read from the A0 reading's own records rather than
# written here as a preference. See check_released_rule below.
RULE = 'spearman'
# S2 is amendment 7's primary reading, "the same blocks and the same penalty,
# refitted on all 2,500 train rows" in evaluate.py's own words. S1 is the
# sensitivity, "the released heads, exactly as distributed". Both are written
# and the note reports S2 as the headline, which is the correction of this
# directory's protocol made before any cell was computed.
SYSTEMS = ('S2', 'S1')
SOURCES = {
 'A0': os.path.join(WORK, 'wt-x4/contrib/X4/results'),
 'A1': os.path.join(HERE, '..', 'a1-test-2026-12-04'),
 'A3': os.path.join(HERE, '..', 'a3-test-reading'),
}
CARRIED = ('recording_ids', 'speakers', 'targets')


def digest(path):
 with open(path, 'rb') as handle:
  return hashlib.sha256(handle.read()).hexdigest()


def check_rule_is_a_selection(metrics_path):
 """That the rule this program selects on is one the readings actually carry.

 The first version of this read the rule out of the checkpoint path at a fixed
 position and refused, because position 1 of that path is the model family and
 not the rule. The records carry the rule in a field of their own, so it is read
 from there, and the program refuses if no record of the systems it wants
 carries it.
 """
 with open(metrics_path, encoding='utf-8') as handle:
  records = json.load(handle)['records']
 rules = {r['rule'] for r in records if r['system'] in SYSTEMS}
 if RULE not in rules:
  raise SystemExit('the A0 reading carries the rules %s for systems %s and this '
                   'program selects on %r, which is not among them'
                   % (sorted(rules), list(SYSTEMS), RULE))
 return sorted(rules)


def rules_of(store, system):
 """The selection rules one store carries for one system, from its key names.

 Derived rather than listed, and the caller requires the three readings to
 carry the same set. The module's own precedent for a test-partition
 equivalence, `../a5-test-equivalence/`, reports every rule and both arms, so
 the rules are read here instead of one being preferred.
 """
 out = set()
 for name in store.files:
  parts = name.split('|')
  if len(parts) == 4 and parts[0] == system:
   out.add(parts[1])
 return out


def common_rules(loaded):
 """The rules every reading carries for every system, or a refusal."""
 found = {}
 for option, store in sorted(loaded.items()):
  for system in SYSTEMS:
   found[(option, system)] = rules_of(store, system)
 sets = list(found.values())
 if not sets or not sets[0]:
  raise SystemExit('no reading carries a rule for %s, so there is nothing to '
                   'pair' % list(SYSTEMS))
 if any(s != sets[0] for s in sets):
  raise SystemExit('the readings do not carry the same rules: %s, so pairing '
                   'them would compare one configuration against another'
                   % {'%s/%s' % k: sorted(v) for k, v in sorted(found.items())})
 if RULE not in sets[0]:
  raise SystemExit('the rule this program calls the headline, %r, is not among '
                   'the rules the readings carry, %s'
                   % (RULE, sorted(sets[0])))
 return sorted(sets[0])


def chosen(store, option, system='S2', rule=RULE):
 """The three arrays of one system under the chosen rule, by construct."""
 out = {}
 for construct in CONSTRUCTS:
  names = [k for k in store.files
           if k.startswith('%s|%s|' % (system, rule))
           and k.endswith('|' + construct)]
  if len(names) != 1:
   raise SystemExit('%s holds %d arrays for %s under %s and rule %r and this '
                    'needs exactly one, so the array to test is not decided '
                    'here' % (option, len(names), construct, system, rule))
  out[construct] = names[0]
 return out


def write_stores(out):
 loaded = {}
 for option, where in sorted(SOURCES.items()):
  path = os.path.join(where, 'predictions.npz')
  if not os.path.exists(path):
   raise SystemExit('%s is not here, so no store is written' % path)
  loaded[option] = np.load(path, allow_pickle=False)

 reference = loaded['A0']
 for option, store in sorted(loaded.items()):
  if option == 'A0':
   continue
  if not np.array_equal(np.asarray(store['recording_ids']).astype(str),
                        np.asarray(reference['recording_ids']).astype(str)):
   raise SystemExit('%s does not hold the same recordings in the same order as '
                    'A0, so pairing them would compare one recording against '
                    'another' % option)
  if not np.allclose(np.asarray(store['targets'], float),
                     np.asarray(reference['targets'], float), atol=0, rtol=0):
   raise SystemExit('%s disagrees with A0 about the human scores of the same '
                    'recordings, so one of the two is not this partition'
                    % option)

 record = {'schema_version': 'x2-paired-stores-v2',
           'what': 'the predictions of three evaluator readings, for the '
                   'primary system and the sensitivity, renamed into the shape '
                   'equivalence.py reads',
           'headline_rule': RULE, 'constructs': list(CONSTRUCTS),
           'systems': {'S2': 'amendment 7 primary, the heads refitted on the '
                             'option own train rows',
                       'S1': 'amendment 7 sensitivity, the released heads '
                             'applied without a refit'},
           'recordings': int(reference['recording_ids'].shape[0]),
           'by_option': {}}
 rules = common_rules(loaded)
 record['rules'] = rules
 for system in SYSTEMS:
  for rule in rules:
   picked = {option: chosen(store, option, system, rule)
             for option, store in sorted(loaded.items())}
   for option, where in sorted(SOURCES.items()):
    store = loaded[option]
    target = os.path.join(out, system, rule, option)
    os.makedirs(target, exist_ok=True)
    arrays = {name: np.asarray(store[name]) for name in CARRIED}
    for construct, name in sorted(picked[option].items()):
     arrays['%s|%s' % (option, construct)] = np.asarray(store[name], float)
    written = os.path.join(target, 'refit_predictions.npz')
    np.savez(written, **arrays)
    back = np.load(written, allow_pickle=False)
    for construct in CONSTRUCTS:
     there = back['%s|%s' % (option, construct)]
     here = np.asarray(store[picked[option][construct]], float)
     if not np.array_equal(there, here):
      raise SystemExit('the store written for %s does not hold the values it '
                       'was given for %s, so the rename changed a number'
                       % (option, construct))
     if len([k for k in back.files if k.endswith('|' + construct)]) != 1:
      raise SystemExit('the store written for %s holds more than one array '
                       'for %s, which equivalence.py refuses'
                       % (option, construct))
    record['by_option'].setdefault(system, {}).setdefault(rule, {})[option] = {
     'read_from': os.path.relpath(os.path.join(where, 'predictions.npz'), WORK),
     'read_sha256': digest(os.path.join(where, 'predictions.npz')),
     'keys_taken': {c: picked[option][c] for c in CONSTRUCTS},
     'written': os.path.relpath(written, WORK),
     'written_sha256': digest(written),
    }
 with open(os.path.join(out, 'stores.json'), 'w', encoding='utf-8') as handle:
  json.dump(record, handle, indent=1, sort_keys=True)
  handle.write('\n')
 return record


def self_check():
 """A misaligned arm has to stop this, and a clean rename has to survive it."""
 ids = np.array(['r%04d' % i for i in range(4)])
 speakers = np.array(['s1', 's1', 's2', 's2'])
 targets = np.zeros((4, 3), dtype='float32')
 def arm(shift=0.0, order=None):
  out = {'recording_ids': ids if order is None else ids[order],
         'speakers': speakers, 'targets': targets}
  for construct in CONSTRUCTS:
   for index, system in enumerate(SYSTEMS):
    out['%s|%s|blocks|%s' % (system, RULE, construct)] = (
     np.arange(4, dtype='float32') + shift + index)
   out['%s|other|blocks|%s' % (SYSTEMS[0], construct)] = np.zeros(4, dtype='float32')
  return out

 class Fake(dict):
  @property
  def files(self):
   return list(self)

 for system in SYSTEMS:
  picked = chosen(Fake(arm()), 'A0', system)
  if sorted(picked) != list(CONSTRUCTS):
   raise AssertionError('the three arrays of %s were not selected' % system)
  for name in picked.values():
   if not name.startswith(system + '|'):
    raise AssertionError('selecting %s returned %r, which is another system'
                         % (system, name))
   if '|other|' in name:
    raise AssertionError('an array of another selection rule was selected')

 crowded = Fake(arm())
 crowded['%s|%s|second|accuracy' % (SYSTEMS[0], RULE)] = np.zeros(4, dtype='float32')
 try:
  chosen(crowded, 'A0', SYSTEMS[0])
 except SystemExit:
  pass
 else:
  raise AssertionError('two candidate arrays for one construct were accepted, '
                       'so the array under test would be chosen by accident')

 missing = Fake(arm())
 del missing['%s|%s|blocks|accuracy' % (SYSTEMS[0], RULE)]
 try:
  chosen(missing, 'A0', SYSTEMS[0])
 except SystemExit:
  pass
 else:
  raise AssertionError('a missing construct was accepted')
 print('self-check ok: each system selects its own three arrays under the '
       'chosen rule, a second candidate is refused, and a missing construct '
       'is refused')


def main():
 ap = argparse.ArgumentParser()
 ap.add_argument('--out', default=os.path.join(HERE, 'stores'))
 ap.add_argument('--self-check', action='store_true')
 a = ap.parse_args()
 self_check()
 if a.self_check:
  return 0
 rules = check_rule_is_a_selection(os.path.join(SOURCES['A0'], 'metrics.json'))
 print('the rules these readings carry: %s, and this selects %s'
       % (', '.join(rules), RULE))
 os.makedirs(a.out, exist_ok=True)
 record = write_stores(a.out)
 print('%d recordings, %d rule(s) (%s), %d system(s), %d store(s)'
       % (record['recordings'], len(record['rules']), ', '.join(record['rules']),
          len(record['by_option']),
          sum(len(o) for v in record['by_option'].values() for o in v.values())))
 return 0


if __name__ == '__main__':
 sys.exit(main())
