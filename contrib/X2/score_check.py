#!/usr/bin/env python3
"""X2: the acceptance check for an option, on scores rather than on features.

The protocol accepts an option by the agreement of the scores it produces with
the scores of the unmodified release, not by the agreement of the features. The
earlier comparison was on features and did not answer the question the protocol
asks.

The per-block figures answer a question the aggregate hides. A1 patches the
attention of the ESPnet and the phonetic modules only, so a difference in a block
built by another encoder is run-to-run variation and not the option. The first
report of this comparison gave one number over all blocks, 3.3e-04, and that
number came from the block the option does not touch.

The released heads are applied to both feature sets through the release scorer,
so the arithmetic that turns features into scores is the release's and not a
reimplementation. The only thing written here is the split of the flat feature
vector into its blocks, in the order the extractor config declares, and that
split is checked against the assembled store before any score is compared: if
the order were wrong the per-block differences would be large rather than small.
"""
import argparse, json, sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'speech')]
from pronunciation.fusion import UnifiedScorer                            # noqa: E402
import metrics                                                            # noqa: E402

CONSTRUCTS = ('accuracy', 'fluency', 'prosody')
# Which blocks an option can change at all, by the encoders it patches. A1 binds
# the scaled dot product path on the ESPnet and phonetic attention modules, so
# the block built by the other backbone is outside its reach.
TOUCHED = {'A1': ('xeus', 'phoneticxeus', 'ipa'),
           'A3': ('xeus', 'xlsr', 'phoneticxeus', 'ipa')}
# How far into the arithmetic an option reaches, which is what decides what a
# large per-block difference means. An option that binds the scaled dot product
# path cannot move a feature by a whole unit, so a whole unit is a defect. An
# option that replaces the arithmetic of every linear layer it reaches can, and
# for it the magnitude is the result and not the symptom. The first version of
# the guard below asserted the first case for every option and so refused to
# report A3 at all.
REACH = {'A1': 'the scaled dot product path only',
         'A3': 'the arithmetic of every linear layer it reaches'}
ATTENTION_ONLY = ('A1',)
RULES = (('selection-comparison-v1', 'spearman'),)


def split_blocks(flat, blocks, widths):
 """The flat vector as a block dictionary, in the declared order."""
 out, start = {}, 0
 for name in blocks:
  width = widths[name]
  out[name] = flat[:, start:start + width]
  start += width
 if start != flat.shape[1]:
  raise ValueError(f'the declared widths sum to {start} and the vector is '
                   f'{flat.shape[1]} wide, so the split would silently drop columns')
 return out


def verify_the_split(path, blocks, widths):
 """The flat vector cut by the declared widths, against the same blocks the
 file carries separately.

 The guard this replaces inferred a wrong split from the size of the per-block
 difference, which is only a proxy, and a proxy that reads a quantized option
 as a broken one. Every npz written by extract_option.py carries each block as
 its own array beside the flat vector, so the cut can be compared with the
 thing it claims to be.
 """
 with np.load(path) as f:
  present = [b for b in blocks if b in f.files]
  if present != list(blocks):
   return {'checked': False,
           'why': (f'the file carries {present} of {list(blocks)} as separate arrays, '
                   f'so the cut cannot be compared with them')}
  flat = f['features']
  start, mismatched = 0, {}
  for name in blocks:
   stored = f[name]
   cut = flat[:, start:start + widths[name]]
   if cut.shape != stored.shape:
    mismatched[name] = {'cut_shape': list(cut.shape), 'stored_shape': list(stored.shape)}
   elif not np.array_equal(cut, stored):
    gap = float(np.abs(cut.astype(np.float64) - stored.astype(np.float64)).max())
    mismatched[name] = {'cut_shape': list(cut.shape), 'max_abs_difference': gap}
   start += widths[name]
  if start != int(flat.shape[1]):
   mismatched['the summed width'] = {'summed': start, 'vector': int(flat.shape[1])}
 return {'checked': True, 'blocks': list(blocks), 'bitwise_equal': not mismatched,
         'mismatched': mismatched,
         'what_this_rules_out': ('a cut that reads one block where another begins, which '
                                 'would make every per-block figure a comparison of '
                                 'different columns')}


def judge_the_blocks(label, by_block, blocks):
 """What the per-block differences are allowed to be, by the reach of the option.

 Returns the reasons to refuse, empty when there are none. A1 patches the
 attention of two of the three backbones, so the block built by the third is
 outside its reach and has to come back bitwise equal, and no block it does
 reach can move by a whole unit. A3 replaces the arithmetic of every linear
 layer, so there is nothing here to bound: the split is what was checked, and
 the magnitude is reported beside the scale of each block.
 """
 if label not in ATTENTION_ONLY:
  return []
 problems = []
 for name in blocks:
  row = by_block[name]
  gap = row['max_abs_difference']
  if gap > 1.0:
   problems.append(f'{name} differs by {gap:.3e}, and an option that reaches '
                   f'{REACH.get(label, "no further than the attention path")} cannot '
                   f'move a feature by a whole unit')
  if not row['touched_by_the_option'] and gap != 0.0:
   problems.append(f'{name} is outside the reach of {label} and still differs by '
                   f'{gap:.3e}, so something other than the option moved it')
 return problems


def read_targets(path, ids, constructs):
 """The human scores of these rows, in the order this tool names its constructs.

 The order is read from the manifest and not assumed. A manifest that does not
 say which column is which is refused, because the silent failure here is a
 correlation computed against the wrong construct, which looks like a result.
 """
 d = json.loads(Path(path).read_text())
 order = d.get('target_order')
 if not order:
  raise ValueError(f'{path} does not carry target_order, so which column of targets '
                   f'belongs to which construct would have to be assumed')
 missing = [c for c in constructs if c not in order]
 if missing:
  raise ValueError(f'{path} declares targets for {order} and this check compares '
                   f'{list(constructs)}, so {missing} has no column')
 rows = {str(r['recording_id']): r for r in d['rows']}
 absent = [i for i in ids if i not in rows]
 if absent:
  raise ValueError(f'{len(absent)} of the {len(ids)} compared recordings are not in '
                   f'{path}, first {absent[0]}, so the rows cannot be paired with '
                   f'their targets')
 out = {}
 for c in constructs:
  column = order.index(c)
  out[c] = np.array([float(rows[i]['targets'][column]) for i in ids])
 here = Path(path)
 return out, {'file': f'{here.parent.name}/{here.name}', 'target_order': list(order),
              'target_scale': d.get('target_scale'), 'rows_matched': len(ids),
              'rows_in_the_file': len(rows), 'rule_of_the_manifest': d.get('rule')}


def self_check():
 """Readings this tool has to get right, each one able to fail.

 The pair that matters is the third and the fourth: the same per-block numbers
 are a defect under an option that only binds the attention path and a result
 under an option that replaces the arithmetic of every linear layer. A fixture
 that cannot tell those two apart is not testing either, and the guard this
 replaces could not tell them apart, which is why it refused to report A3.
 """
 import tempfile
 readings = []

 def reading(name, got, want):
  readings.append((name, got, want, got == want))

 # A correct cut, against the blocks the file carries separately.
 blocks = ['one', 'two']
 widths = {'one': 3, 'two': 2}
 one = np.arange(12, dtype=np.float32).reshape(4, 3)
 two = np.arange(8, dtype=np.float32).reshape(4, 2) * 10
 with tempfile.TemporaryDirectory() as d:
  right = Path(d) / 'right.npz'
  np.savez(right, recording_ids=np.array(['a', 'b', 'c', 'd']),
           features=np.concatenate([one, two], 1), one=one, two=two)
  got = verify_the_split(right, blocks, widths)
  reading('a cut that matches the stored blocks is bitwise equal',
          (got['checked'], got['bitwise_equal']), (True, True))
  # The same file with the flat vector built in the other order, which is the
  # failure the old magnitude guard was standing in for.
  wrong = Path(d) / 'wrong.npz'
  np.savez(wrong, recording_ids=np.array(['a', 'b', 'c', 'd']),
           features=np.concatenate([two, one], 1), one=one, two=two)
  got = verify_the_split(wrong, blocks, widths)
  reading('a cut that reads one block where another begins is refused',
          (got['checked'], got['bitwise_equal'], sorted(got['mismatched'])),
          (True, False, ['one', 'two']))
  # A file that does not carry the blocks separately cannot be checked this way,
  # and says so rather than passing.
  bare = Path(d) / 'bare.npz'
  np.savez(bare, recording_ids=np.array(['a']), features=one[:1])
  got = verify_the_split(bare, blocks, widths)
  reading('a file without the separate blocks reports that it was not checked',
          got['checked'], False)

 # The same per-block differences under the two reaches.
 by_block = {
     'xeus': {'max_abs_difference': 7.392, 'touched_by_the_option': True},
     'xlsr': {'max_abs_difference': 35.39, 'touched_by_the_option': True},
     'phoneticxeus': {'max_abs_difference': 0.868, 'touched_by_the_option': True},
     'ipa': {'max_abs_difference': 1.590, 'touched_by_the_option': True}}
 names = list(by_block)
 reading('an option that only binds the attention path cannot move a feature by '
         'a whole unit, so these numbers are refused',
         len(judge_the_blocks('A1', by_block, names)), 3)
 reading('the same numbers under an option that replaces every linear layer are '
         'a result and not a defect',
         judge_the_blocks('A3', by_block, names), [])
 # A block outside the reach of the option has to come back bitwise equal.
 small = {'xeus': {'max_abs_difference': 5.7e-06, 'touched_by_the_option': True},
          'xlsr': {'max_abs_difference': 3.3e-04, 'touched_by_the_option': False}}
 reading('a block the option cannot reach that moved anyway is refused',
         len(judge_the_blocks('A1', small, list(small))), 1)
 small['xlsr']['max_abs_difference'] = 0.0
 reading('the same with that block bitwise equal passes',
         judge_the_blocks('A1', small, list(small)), [])

 # The targets, read by the order the manifest declares and not by the order
 # this tool happens to list its constructs in. The pair that matters is the
 # first of these two: the same rows under a shuffled declared order have to
 # come back shuffled the same way, or a correlation would be computed against
 # the wrong construct and look like a result.
 with tempfile.TemporaryDirectory() as d:
  ids = ['r1', 'r2']
  def manifest(order, rows, name):
   q = Path(d) / name
   q.write_text(json.dumps({'target_order': order, 'rows': rows}))
   return q

  plain = [{'recording_id': 'r1', 'targets': [1, 2, 3]},
           {'recording_id': 'r2', 'targets': [4, 5, 6]}]
  got, _ = read_targets(manifest(['accuracy', 'fluency', 'prosody'], plain, 'a.json'),
                        ids, CONSTRUCTS)
  reading('the declared order maps each construct to its own column',
          [list(got[c]) for c in CONSTRUCTS], [[1.0, 4.0], [2.0, 5.0], [3.0, 6.0]])
  got, _ = read_targets(manifest(['prosody', 'accuracy', 'fluency'], plain, 'b.json'),
                        ids, CONSTRUCTS)
  reading('the same rows with the order shuffled come back shuffled with it',
          [list(got[c]) for c in CONSTRUCTS], [[2.0, 5.0], [3.0, 6.0], [1.0, 4.0]])
  for name, order, rows, what in (
      ('c.json', None, plain, 'a manifest that does not declare the order is refused'),
      ('d.json', ['accuracy', 'fluency'], plain,
       'a manifest with no column for a compared construct is refused'),
      ('e.json', ['accuracy', 'fluency', 'prosody'], plain[:1],
       'a manifest missing one of the compared recordings is refused')):
   q = Path(d) / name
   q.write_text(json.dumps({'target_order': order, 'rows': rows}))
   try:
    read_targets(q, ids, CONSTRUCTS)
    reading(what, 'no error', 'refused')
   except ValueError:
    reading(what, 'refused', 'refused')

 # Widths that do not account for the vector cannot be split silently.
 try:
  split_blocks(np.zeros((2, 7)), ['one', 'two'], {'one': 3, 'two': 2})
  reading('widths that do not sum to the vector width are refused', 'no error', 'refused')
 except ValueError:
  reading('widths that do not sum to the vector width are refused', 'refused', 'refused')

 bad = 0
 for name, got, want, ok in readings:
  print(f"{'ok  ' if ok else 'FALHA'} {name}")
  if not ok:
   print(f"      deu {got!r}, esperado {want!r}")
   bad += 1
 print(f"\n{len(readings)} leituras, {bad} falhas")
 return 1 if bad else 0


def main():
 ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
 ap.add_argument('--option-features', type=Path, required=True,
                 help='the npz written by extract_option.py')
 ap.add_argument('--baseline', type=Path,
                 help='the A0 npz written by extract_option.py through this same runner. '
                      'This is the comparison the protocol asks for')
 ap.add_argument('--baseline-json', type=Path,
                 help='the json beside that npz, which carries its environment')
 ap.add_argument('--option-json', type=Path, help='the json beside the option npz')
 ap.add_argument('--store', type=Path,
                 help='the assembled X4 store, as a fallback that is not protocol grade. '
                      'The protocol names A0, the release with E1 applied, as the '
                      'baseline for every measure, and the store was produced by another '
                      'run whose thread count is recorded nowhere')
 ap.add_argument('--config', type=Path, required=True, help='configs/extractor.json')
 ap.add_argument('--label', default='A1')
 ap.add_argument('--output', type=Path, required=True)
 ap.add_argument('--self-check', action='store_true',
                 help='run the readings this tool has to get right and exit')
 ap.add_argument('--targets', type=Path,
                 help='the manifest of these rows, carrying targets and target_order. '
                      'Given this, the Spearman half of the acceptance rule is measured '
                      'on the same rows as the score half instead of being left unmeasured')
 if '--self-check' in sys.argv:
  sys.exit(self_check())
 a = ap.parse_args()

 config = json.loads(a.config.read_text())
 blocks = list(config['blocks'])
 widths = dict(config['block_widths'])
 if set(widths) != set(blocks):
  raise ValueError(f'the config declares blocks {blocks} and widths for '
                   f'{sorted(widths)}, so the split cannot be trusted')

 with np.load(a.option_features) as f:
  ids = [str(v) for v in f['recording_ids']]
  option_flat = f['features'].astype(np.float64)
 option = split_blocks(option_flat, blocks, widths)

 if not a.baseline and not a.store:
  raise ValueError('a comparison needs a baseline: --baseline for the A0 run of this '
                   'same runner, which is what the protocol asks for, or --store for '
                   'the assembled store, which is not protocol grade')
 if a.baseline:
  with np.load(a.baseline) as f:
   baseline_ids = [str(v) for v in f['recording_ids']]
   if baseline_ids != ids:
    raise ValueError(f'the baseline covers {len(baseline_ids)} recordings and the option '
                     f'covers {len(ids)}, and they must be the same rows in the same '
                     f'order for a paired comparison')
   store = split_blocks(f['features'].astype(np.float64), blocks, widths)
  source = {'kind': 'A0 through this runner', 'path': str(a.baseline),
            'protocol_grade': True}
 else:
  with np.load(a.store / 'features.npz') as f:
   store_ids = [str(v) for v in f['recording_ids']]
   position = {rid: i for i, rid in enumerate(store_ids)}
   missing = [rid for rid in ids if rid not in position]
   if missing:
    raise ValueError(f'{len(missing)} recordings of the option run are not in the store, '
                     f'first {missing[0]}, so no comparison is possible')
   rows = [position[rid] for rid in ids]
   store = {name: f[name][rows].astype(np.float64) for name in blocks}
  source = {'kind': 'the assembled X4 store', 'path': str(a.store),
            'protocol_grade': False,
            'why_not': ('the protocol names A0, the release with E1 applied, as the '
                        'baseline for every measure. The store came from another run '
                        'with a different thread count, so run-to-run variation cannot '
                        'be separated from the effect of the option'),
            'store_threads': 4,
            'store_threads_source': ('notes C9 and C10 of the extraction protocol, one '
                                     'shard of four threads throughout. The manifest and '
                                     'the contract do not carry the environment, the '
                                     'module protocol does')}

 # The cut of the flat vector, against the blocks each file carries separately.
 # This is the check the magnitude guard used to stand in for.
 splits = {}
 for label, path in (('option', a.option_features), ('baseline', a.baseline)):
  if path is None:
   continue
  checked = verify_the_split(path, blocks, widths)
  splits[label] = checked
  if checked['checked'] and not checked['bitwise_equal']:
   raise ValueError(f'in the {label} file the cut by the declared widths does not match '
                    f'the blocks the file carries separately, {checked["mismatched"]}, so '
                    f'every per-block figure below would compare different columns')

 # The two runs have to share the environment, or the difference carries the
 # environment as well as the option. The xlsr block moved 3.3e-04 between this
 # runner and the store, in a block A1 cannot reach, and the store ran on four
 # threads against three here, which is a plausible cause. That is what makes
 # this worth refusing over rather than noting.
 environments = {}
 for label, path in (('option', a.option_json), ('baseline', a.baseline_json)):
  if path and path.exists():
   environments[label] = json.loads(path.read_text()).get('environment')
 if len(environments) == 2 and all(environments.values()):
  mine, theirs = environments['option'], environments['baseline']
  differing = {k: (mine.get(k), theirs.get(k)) for k in set(mine) | set(theirs)
               if mine.get(k) != theirs.get(k)}
  if differing:
   raise ValueError(f'the option run and the baseline run differ in their environment, '
                    f'{differing}, so the comparison would carry that difference as '
                    f'well as the option')
 source['environments'] = environments
 source['environments_compared'] = len(environments) == 2

 report = {'schema_version': 'x2-score-check-v1', 'option': a.label,
           'utterances': len(ids), 'blocks': blocks,
           'accepts_on': 'scores, as the protocol does, not features',
           'baseline': source,
           'acceptance_rule': ('a score change of at most 0.01 on the 0 to 10 scale and '
                               'a Spearman change of at most 0.001 on the development '
                               'utterances, with the heads unchanged'),
           'spearman_condition_measured': bool(a.targets),
           'spearman_condition_note': ('the second half of the acceptance is a Spearman '
                                       'change of at most 0.001 on the development '
                                       'utterances. It is measured here, on these rows, '
                                       'from the targets the manifest carries'
                                       if a.targets else
                                       'the second half of the acceptance is a Spearman '
                                       'change on the development utterances. No targets '
                                       'were given, so this run answers the score half '
                                       'only'),
           'reach_of_the_option': REACH.get(a.label, 'not declared'),
           'split_verified': splits,
           'by_block': {}, 'by_head': []}

 for name in blocks:
  gap = float(np.abs(option[name] - store[name]).max())
  # A difference means nothing without the scale of the block it is in. The
  # xlsr block spans about 296 and the phonetic block about 5, so the same
  # absolute number is a rounding error in one and a visible change in the
  # other.
  spread = float(store[name].max() - store[name].min())
  report['by_block'][name] = {'width': int(widths[name]), 'max_abs_difference': gap,
                              'baseline_range': spread,
                              'difference_over_range': (gap / spread) if spread else None,
                              'touched_by_the_option': name in TOUCHED.get(a.label, ())}
  print(f'block {name:14s} width {widths[name]:5d}  max abs difference {gap:.3e}'
        f'  range {spread:9.3f}  ratio {(gap / spread if spread else float("nan")):.2e}',
        flush=True)
 problems = judge_the_blocks(a.label, report['by_block'], blocks)
 report['block_judgement'] = {'reach': REACH.get(a.label, 'not declared'),
                              'bounded_by_reach': a.label in ATTENTION_ONLY,
                              'problems': problems}
 if problems:
  raise ValueError('the per-block differences are not what the reach of this option '
                   'allows: ' + '; '.join(problems))

 targets, target_source = (None, None)
 if a.targets:
  targets, target_source = read_targets(a.targets, ids, CONSTRUCTS)
  report['targets'] = target_source

 for family, rule in RULES:
  for j, construct in enumerate(CONSTRUCTS):
   path = ROOT / 'models' / family / rule / 'speechocean' / f'{construct}.npz'
   if not path.exists():
    report['by_head'].append({'construct': construct, 'rule': rule,
                              'skipped': f'no checkpoint at {path.relative_to(ROOT)}'})
    continue
   scorer = UnifiedScorer(path)
   used = list(scorer.blocks)
   mine = scorer.predict_features(np.concatenate([option[b] for b in used], 1))[:, j]
   theirs = scorer.predict_features(np.concatenate([store[b] for b in used], 1))[:, j]
   difference = np.abs(mine - theirs)
   # The scores are on the label scale, so the difference is reported in those
   # units and beside the spread of the scores themselves. A difference that is
   # small in absolute terms can still be large for a score that barely varies.
   spread = float(theirs.max() - theirs.min())
   row = {'construct': construct, 'rule': rule, 'blocks': used,
          'max_abs_difference': float(difference.max()),
          'mean_abs_difference': float(difference.mean()),
          'score_spread_of_the_release': spread,
          'difference_over_spread': float(difference.max() / spread) if spread else None,
          'checkpoint_sha256': scorer.metadata['checkpoint_sha256']}
   # The other half of the rule, on the same rows and from the same two sets of
   # predictions: the correlation of each with the human scores, and the change.
   if targets is not None:
    base_rho = metrics.spearman(targets[construct], theirs)
    opt_rho = metrics.spearman(targets[construct], mine)
    row.update({'spearman_of_the_release': float(base_rho),
                'spearman_of_the_option': float(opt_rho),
                'spearman_change': float(opt_rho - base_rho),
                'spearman_inside_the_0_001_margin': bool(abs(opt_rho - base_rho) <= 0.001)})
   report['by_head'].append(row)
   line = (f"{construct:9s} {rule:9s} max {row['max_abs_difference']:.3e}  "
           f"mean {row['mean_abs_difference']:.3e}  spread {spread:.3f}  "
           f"ratio {row['difference_over_spread']:.2e}")
   if targets is not None:
    line += (f"  rho {row['spearman_of_the_release']:.6f} to "
             f"{row['spearman_of_the_option']:.6f}, change "
             f"{row['spearman_change']:+.2e}")
   print(line, flush=True)

 scored = [r for r in report['by_head'] if 'max_abs_difference' in r]
 if not scored:
  raise ValueError('no released head could be applied, so the option was not checked '
                   'on scores at all. The checkpoints are what this needs')
 a.output.mkdir(parents=True, exist_ok=True)
 (a.output / f'score-check-{a.label}.json').write_text(
     json.dumps(report, indent=1, sort_keys=True, default=float) + '\n')
 within = [r for r in scored if r['max_abs_difference'] <= 0.01]
 report['score_half'] = {'heads_inside_the_margin': len(within), 'heads': len(scored),
                         'passes': len(within) == len(scored)}
 print(f"\nheads compared {len(scored)}  utterances {len(ids)}  "
       f"inside the 0.01 score margin {len(within)} of {len(scored)}  "
       f"baseline {source['kind']}, protocol grade {source['protocol_grade']}")
 if targets is not None:
  rho_within = [r for r in scored if r.get('spearman_inside_the_0_001_margin')]
  report['spearman_half'] = {'heads_inside_the_margin': len(rho_within),
                             'heads': len(scored),
                             'passes': len(rho_within) == len(scored)}
  both = report['score_half']['passes'] and report['spearman_half']['passes']
  report['both_halves_pass_on_these_rows'] = both
  print(f"inside the 0.001 Spearman margin {len(rho_within)} of {len(scored)}  "
        f"both halves on these rows: {'yes' if both else 'no'}")
 else:
  # A run without targets answers one half, and says so rather than letting the
  # score half read as the whole rule.
  report['both_halves_pass_on_these_rows'] = None
  print('the Spearman half was not measured, so this is one half of the rule')
 print(f"written: {a.output / f'score-check-{a.label}.json'}")


if __name__ == '__main__':
 main()
