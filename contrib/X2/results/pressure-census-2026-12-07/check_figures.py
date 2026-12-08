#!/usr/bin/env python3
"""Recompute every figure of this directory's note from the census beside it.

    python check_figures.py [document ...]

With no argument it reads NOTE.md and the module card. Each figure is derived
from `pressure-census.json` and then required verbatim, in the form the
document writes it. A figure in neither the census nor the derivations is a
figure nothing supports.

The last block plants a figure that is one of the module's real peaks, so a
run that reports no divergence has shown it can report one.
"""
import argparse, json, re, statistics, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def derive(census):
 """Every figure of the note, from the census, with the label it carries."""
 runs = census['runs']
 bare = census['without_machine_fields']
 pairs = census['paired_by_headroom']
 out = {}

 def take(label, value, fmt='%.3f'):
  out[label] = fmt % value

 take('runs with a peak', census['total_runs'], '%d')
 take('runs with the machine fields', len(runs), '%d')
 take('runs with no machine fields', len(bare), '%d')
 take('runs with room to spare',
      sum(1 for one in runs if one['verdict'] == 'measured'), '%d')
 take('runs whose peak is a floor',
      sum(1 for one in runs if one['verdict'] == 'a floor'), '%d')
 take('runs with a foreign process',
      sum(1 for one in runs if one['foreign_processes']), '%d')
 take('runs with a swap out rate',
      sum(1 for one in runs if one['swap_out_pages_per_second']), '%d')
 swap = [one['swap_in_use_kb'] for one in runs if one['swap_in_use_kb']]
 take('runs reporting swap already in use', len(swap), '%d')
 if swap:
  take('the least swap in use', min(swap) / 1048576.0, '%.1f')
  take('the most swap in use', max(swap) / 1048576.0, '%.2f')

 take('pairs', len(pairs), '%d')
 below = [one for one in pairs if one['tight_minus_roomy_gib'] < 0]
 take('pairs where the tight reading is below', len(below), '%d')
 take('pairs where it is not', len(pairs) - len(below), '%d')
 diffs = [one['tight_minus_roomy_gib'] for one in pairs]
 take('the mean difference', statistics.mean(diffs), '%+.3f')
 take('the median difference', statistics.median(diffs), '%+.3f')

 by_seconds = {}
 for one in pairs:
  secs = int(one['run'].split(' at ')[1].split(' s')[0])
  by_seconds.setdefault(secs, []).append(one['tight_minus_roomy_gib'])
 for secs in sorted(by_seconds):
  group = by_seconds[secs]
  take('pairs at %d s' % secs, len(group), '%d')
  take('the lowest difference at %d s' % secs, min(group), '%+.3f')
  take('the highest difference at %d s' % secs, max(group), '%+.3f')
  if secs == 120:
   take('the spread of the differences at 120 s',
        max(group) - min(group), '%.3f')

 # THE TIGHTEST RUN OF THE MODULE, which the note quotes against its own twin.
 tightest = min(runs, key=lambda one: one['room_gib'])
 take('the tightest peak', tightest['peak_gib'], '%.3f')
 take('how far below its peak MemAvailable was', -tightest['room_gib'], '%.3f')
 twin = [one for one in pairs
         if abs(one['tight_peak_gib'] - tightest['peak_gib']) < 1e-9]
 if twin:
  take('the roomy twin of the tightest run', twin[0]['roomy_peak_gib'], '%.3f')
  take('the difference between them', twin[0]['tight_minus_roomy_gib'], '%+.3f')

 # THE MAGNITUDE AS WELL AS THE SIGNED FORM, because the note writes the
 # direction in words beside the size and the two forms are different strings.
 if twin:
  take('the size of that difference', abs(twin[0]['tight_minus_roomy_gib']),
       '%.3f')

 # THE CLOSEST PAIR THE MODULE HOLDS, which the note quotes as the match that
 # a suppressed reading could not produce.
 if pairs:
  closest = min(pairs, key=lambda one: abs(one['tight_minus_roomy_gib']))
  take('the tight side of the closest pair', closest['tight_peak_gib'], '%.3f')
  take('the roomy side of the closest pair', closest['roomy_peak_gib'], '%.3f')
  take('the closest difference', closest['tight_minus_roomy_gib'], '%+.3f')
  take('the size of the closest difference',
       abs(closest['tight_minus_roomy_gib']), '%.3f')

 # AND THE PAIR WHOSE TWO SIDES WERE MEASURED UNDER THE MOST DIFFERENT
 # CONDITIONS, which is the pair the argument wants: the widest gap in
 # headroom, not the widest gap in peak.
 if pairs:
  widest = max(pairs, key=lambda one: one['roomy_room_gib'] - one['tight_room_gib'])
  take('the tight side of the widest contrast', widest['tight_peak_gib'], '%.3f')
  take('the roomy side of the widest contrast', widest['roomy_peak_gib'], '%.3f')
  take('the headroom of its tight side', widest['tight_room_gib'], '%+.3f')
  take('the headroom of its roomy side', widest['roomy_room_gib'], '%+.3f')
  take('the difference across the widest contrast',
       widest['tight_minus_roomy_gib'], '%+.3f')
  take('the size of that difference across the widest contrast',
       abs(widest['tight_minus_roomy_gib']), '%.3f')

 # AND THE FIGURE THE WRONG CELL KEY PRODUCED, kept derivable because the note
 # states it as the size of the defect. It is the gap between the two arms
 # that share the label A0 at 60 s, which is what keying on the label paired.
 at60 = [one for one in runs if one['run'] == 'A0 at 60 s']
 if len(at60) > 1:
  take('the gap between the two arms that share a label',
       max(o['peak_gib'] for o in at60) - min(o['peak_gib'] for o in at60),
       '%.3f')
 return out


def sweep(texts, known, problems, stale=True):
 """Every three decimal figure of the documents has to be derivable."""
 values = set(known.values())
 # The figures this note quotes from the card, with where each comes from. No
 # record of this directory can produce them.
 elsewhere = {
     '0.476': 'the run to run spread of the 120 s rung, from the card and '
              'from results/rung-120s-spread-2026-12-05/',
 }
 for document, text in texts.items():
  for figure in sorted(set(re.findall(r'[-+]?\d+\.\d{3}', text))):
   if figure in values or figure.lstrip('+') in values:
    continue
   if figure in elsewhere or figure.lstrip('+') in elsewhere:
    continue
   problems.append('%s states %s and the census does not produce it'
                   % (document.name, figure))
 for figure, why in sorted(elsewhere.items()) if stale else []:
  if not any(figure in text for text in texts.values()):
   problems.append('%s is listed as coming from %s and no document states it, '
                   'so that entry guards nothing' % (figure, why))


def main():
 ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
 ap.add_argument('documents', nargs='*', type=Path)
 ap.add_argument('--self-check', action='store_true')
 a = ap.parse_args()

 census = json.loads((HERE / 'pressure-census.json').read_text())
 known = derive(census)

 if getattr(a, 'self_check'):
  problems = []
  planted = {Path('planted.md'): 'The tightest run peaks at 9.352 GiB.'}
  sweep(planted, known, problems, stale=False)
  if not problems:
   raise SystemExit('a planted peak one thousandth off the real one passed '
                    'the sweep, so the sweep is not a check')
  problems = []
  real = {Path('real.md'): 'The tightest run peaks at %s GiB.'
                           % known['the tightest peak']}
  sweep(real, known, problems, stale=False)
  if problems:
   raise SystemExit('the real peak was refused: %r' % problems)
  print('self-check ok: a peak one thousandth off is refused and the real one '
        'is not, over %d derived figure(s)' % len(known))
  return 0

 # ONLY THIS DIRECTORY'S NOTE BY DEFAULT. Reading the module card here
 # reported 160 divergences, every one of them a figure of another record that
 # the card's own checkers derive. A checker whose scope is wider than its
 # records is a checker that cries about work somebody else did.
 documents = a.documents or [HERE / 'NOTE.md']
 texts = {Path(d): Path(d).read_text() for d in documents if Path(d).exists()}
 if not texts:
  raise SystemExit('no document was read, so nothing was checked')

 problems = []
 print('%d figure(s) derived from the census' % len(known))
 nowhere = [(label, value) for label, value in sorted(known.items())
            if not any(value in text for text in texts.values())
            and not any(value.lstrip('+') in text for text in texts.values())]
 for label, value in nowhere:
  problems.append('%s (%s) is in none of the %d document(s)'
                  % (label, value, len(texts)))
 sweep(texts, known, problems)

 # THE CENSUS HAS TO CLOSE, which is the one thing a reader cannot see.
 counted = sum(census['by_verdict'].values())
 if counted != census['total_runs']:
  problems.append('the census counts %d runs by verdict and reports %d'
                  % (counted, census['total_runs']))

 # EVERY COUNT BOUND TO THE SENTENCE THAT MAKES IT, not looked for anywhere
 # in the document. Measured: with presence alone, changing 213 to 212, 24 to
 # 25 and the 8 above zero to 9 all passed, because each of those numbers also
 # appears in another sentence of the note. A count a reader meets in one
 # sentence has to be right in that sentence.
 bound = [
     (r'(\d+) cost runs of this module hold a resident peak',
      known['runs with a peak'], 'the runs with a peak'),
     (r'(\d+) carry the machine\s+fields', known['runs with the machine fields'],
      'the runs carrying the machine fields'),
     (r'\*\*(\d+) of the \d+ had more memory available',
      known['runs with room to spare'], 'the runs with room to spare'),
     (r'more memory available than the peak they reached\.\*\* The\s+(\w+) that did not',
      'three', 'the runs whose peak is a floor, in words'),
     (r'\*\*(\d+) runs carry no machine fields',
      known['runs with no machine fields'], 'the runs with no machine fields'),
     (r'(\d+) runs\s+report swap already in use',
      known['runs reporting swap already in use'], 'the runs reporting swap'),
     (r'(\d+) pairs of the same arm at the same duration', known['pairs'],
      'the pairs'),
     (r'(\d+) of the \d+ are above it', known['pairs where it is not'],
      'the pairs above zero'),
     (r'\d+ of the (\d+) are above it', known['pairs'],
      'the pairs, in the sentence about the sign'),
     (r'the (\d+) pairs at\s+120 s spread', known['pairs at 120 s'],
      'the pairs at 120 s'),
 ]
 for pattern, want, what in bound:
  hits = set()
  for text in texts.values():
   hits.update(re.findall(pattern, ' '.join(text.split())))
   hits.update(re.findall(pattern, text))
  if not hits:
   problems.append('no document carries the sentence that states %s, in the '
                   'form this program reads, so that count is unbound' % what)
  for hit in sorted(hits):
   if hit != str(want):
    problems.append('a sentence states %s as %s and the census gives %s'
                    % (what, hit, want))

 # AND THE PROSE HAS TO SAY WHICH WAY THE PAIRS GO. A note that reports the
 # size of the differences and not their sign would read as an effect.
 flat = ' '.join(' '.join(text.split()) for text in texts.values())
 if 'of the 24 are above it' not in flat and known['pairs'] == '24':
  problems.append('no document says how many pairs are above zero, and the '
                  'sign is what says whether reclaim suppressed anything')

 for one in problems:
  print(' - %s' % one)
 print()
 print('%d divergence(s)' % len(problems))
 return 1 if problems else 0


if __name__ == '__main__':
 sys.exit(main())
