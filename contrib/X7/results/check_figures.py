#!/usr/bin/env python3
"""Recompute every figure of this module's results from the files beside them.

    python check_figures.py [document ...]

With no argument it reads the card of the module and every note of this
directory. Each figure is derived from the records beside them and then
required verbatim, in the form the documents write it, in the piece of prose or
the table row that claims it. A figure no document states is a figure whose
sentence has gone, and a figure no record derives is a figure nothing supports.

`--self-check` plants a defect of each rule family in the document whose claim
it breaks and requires every one to be refused, so a run that reports no
divergence has shown that it can report one.
"""
import argparse, gzip, json, re, sys

# FIGURES OF ANOTHER MODULE'S RECORDS, named with where they come from. No
# record of this directory can produce them and none should: they are quoted
# in an amendment to say what a question this module leaves open would cost to
# answer. Naming them is what keeps the sweep from either refusing a
# legitimate quotation or going quiet about a figure with no source, and each
# is required to still appear in some document.
ELSEWHERE = {
    '0.7948': 'the fluency Pearson of the block set on the test partition '
              'under ONE of the rules of the evaluation contribution, and the '
              'largest of the ten it gives that block set there, quoted in '
              'AMENDMENT-3.md',
    '0.7222': 'the low end of the interval around that figure, from the same '
              'row',
    '0.8482': 'its high end, from the same row',
    '0.7882': 'the fluency Pearson the released head of that block set '
              'reads on the same partition in the same table, which is what '
              'the quoted figure is not, named in ARMS-NOTE.md',
    '0.7221': 'the low end of the interval around the released head, from '
              'that row',
    '0.8397': 'its high end, from that row',
    '0.7870': 'the lowest of the ten figures that table gives the same block '
              'set for fluency on this partition, which is what makes the '
              'quoted one a choice, named in ARMS-NOTE.md',
}
from pathlib import Path

HERE = Path(__file__).resolve().parent
# WHERE THE DOCUMENTS ARE READ FROM, so a plant can replace one without the
# committed file being written. A self-check that edits the tree it checks can
# leave the tree changed when it is interrupted.
READING = {'root': None}
# Prints each figure this program derives, with its label, instead of the
# report. Set from the command line.
DERIVED_ONLY = False
# The D1 setting the protocol makes primary, which the records key by.
PRIMARY_SETTING_D1 = '35dB_250ms'


MODULE = HERE.parent


def text_of(path):
 """One document, by its path relative to the module root.

 A PLANT GOES IN THE PLANTED ROOT AND EVERY OTHER DOCUMENT COMES FROM THE
 MODULE, so one plant at a time is what is being measured. The path is always
 relative to the module root and never climbs out of it with .., which would
 put a planted file outside the directory the self-check cleans up.
 """
 if READING['root']:
  planted = Path(READING['root']) / path
  if planted.exists():
   return planted.read_text()
 return (MODULE / path).read_text()
ARMS = ('F0', 'F1', 'F2', 'F3', 'F4', 'F5', 'F6')
CONSTRUCTS = ('fluency', 'prosody')
PRIMARY = 'P_ref, release gain'
SENSITIVITY = 'P_ref, gain 1'


def read_json(path):
 """A report, compressed or not.

 The row tables of this module are 8.1 MiB and 543 KiB uncompressed and 523
 KiB and 30 KiB gzipped, so they are committed compressed. A reader that
 insisted on one form would break whichever copy it was not given, and both
 forms exist: the earlier runs wrote plain JSON.
 """
 path = Path(path)
 if path.suffix == '.gz':
  with gzip.open(path, 'rt') as handle:
   return json.loads(handle.read())
 if not path.exists() and Path(str(path) + '.gz').exists():
  with gzip.open(str(path) + '.gz', 'rt') as handle:
   return json.loads(handle.read())
 return json.loads(path.read_text())


TRIPLE = re.compile(r'([+-]\d\.\d{4}) \[([+-]\d\.\d{4}), ([+-]\d\.\d{4})\]')


def paired_triples(*records):
 """Every paired point-and-interval of every arms record, as written text.

 THE PER-CELL GUARD. The four-decimal sweep is a guard against a figure with
 no source and cannot be a per-cell one: over the arms of four runs in a band
 narrower than a fifth of a point, the adjacent four-decimal slot of a figure
 is usually some other cell's real figure, so a plant of +0.0004 for +0.0003
 and of -0.1269 for -0.1268 both passed the sweep. A triple does not have
 that problem, because a nudge in any of its three places breaks it, and
 triple_rate below measures that rather than asserting it.
 """
 out = set()
 for record in records:
  for run in record.get('by_run', {}).values():
   for cells in run.get('paired_against_F0', {}).values():
    for body in cells.values():
     try:
      out.add('%+.4f [%+.4f, %+.4f]'
              % (body['difference'], body['low'], body['high']))
     except (KeyError, TypeError):
      pass
 return out


def triple_rate(text, known):
 """How often a nudged triple would still read as a real one."""
 found = TRIPLE.findall(text)
 slipped = tried = 0
 for point, low, high in found:
  for index in range(3):
   parts = [point, low, high]
   one = parts[index]
   parts[index] = one[:-1] + str((int(one[-1]) + 1) % 10)
   tried += 1
   if '%s [%s, %s]' % tuple(parts) in known:
    slipped += 1
 return slipped, tried, len(found)


def main():
 ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
 ap.add_argument('documents', nargs='*', type=Path)
 ap.add_argument('--self-check', action='store_true',
                 help='plant a defect of each rule family and require the '
                      'refusal')
 a = ap.parse_args([one for one in sys.argv[1:] if one != '--self-check'])
 # EVERY DOCUMENT OF THE MODULE, found rather than listed. The list used to
 # name four, and PAUSES-D2-NOTE.md was not one of them, so a plant in the
 # note that reports the detector this directory is mostly about passed every
 # run of this program. A glob cannot omit a note somebody adds later.
 # EVERY DOCUMENT UNDER THIS DIRECTORY, not only the ones beside this
 # program. The glob was flat, so RESTRICTED-NOTE.md in the dated directory
 # of its own run was swept by nothing: this program reported no divergence
 # over a note it had never opened. A dated directory is where every reading
 # of this module after 5 December puts its note.
 documents = a.documents or (sorted(HERE.rglob('*.md'))
                             + sorted(HERE.parent.glob('*.md')))
 # READ THROUGH text_of(), so that a plant in the self-check's root replaces
 # the committed text of exactly one of them.
 texts = {}
 for d in documents:
  d = Path(d)
  if not d.exists():
   continue
  try:
   rel = d.relative_to(MODULE)
  except ValueError:
   # A path given on the command line from outside the module, which no plant
   # replaces.
   texts[d] = d.read_text()
   continue
  texts[d] = text_of(rel)

 arms = read_json(HERE / 'arms.json')
 pauses = read_json(HERE / 'pauses_d1.json')
 found, optional, problems = [], [], []
 bound = []

 def take(label, value, fmt='%.4f', required=True):
  '''A figure this program derives, which some document has to state.

  WITH ONE EXCEPTION, declared per call. A record whose paragraph legitimately
  leaves the published reading would otherwise make the program refuse the
  tree it is checking, and the figure is still swept: required=False keeps it
  derivable without demanding a holder.
  '''
  if required:
   found.append((label, fmt % value))
  else:
   optional.append((label, fmt % value))

 # The seven arms of the primary run, and the change against the base, which is
 # a derived figure and not one the report stores.
 primary = arms['by_run'][PRIMARY]['arms']
 for construct in CONSTRUCTS:
  base = primary['F0']['by_construct'][construct]['spearman']
  for arm in ARMS:
   rho = primary[arm]['by_construct'][construct]['spearman']
   take(f'{arm} {construct}', rho)
   if arm != 'F0':
    take(f'{arm} {construct} against F0', rho - base, '%+.4f')
  # The base has to be the best arm, which is the claim the table is read for.
  best = max(primary[arm]['by_construct'][construct]['spearman'] for arm in ARMS)
  if base != best:
   problems.append(f'F0 is not the best arm in {construct}')
  # And no arm may reach the promotion threshold, which is the reading.
  gains = [primary[arm]['by_construct'][construct]['spearman'] - base
           for arm in ARMS if arm != 'F0']
  if max(gains) >= 0.01:
   problems.append(f'an arm reaches the promotion threshold in {construct}')
  take(f'best non-base change in {construct}', max(gains), '%+.4f')

 # WHETHER F0 LEADS IS A QUESTION ABOUT EVERY READING ON RECORD, not about the
 # primary run. This program asked it of the primary run alone, and the card
 # and a note said F0 was the best arm at either gain. At a per-block gain of
 # 1 that is false in three records: F2 fluency reads 0.000079 above F0 at 300
 # ms, F3 fluency 0.000061 in the same run, and F1 and F3 read above it in the
 # P_px run of that record. The margins are smaller than a ten-thousandth and
 # no conclusion turns on them, and the sentence was still wrong. So the
 # question is asked of every run of every arms record of this directory and
 # of the dated ones, and what it produces is a figure the documents must
 # carry rather than a refusal: a reading where F0 does not lead is a fact
 # about the scaling, not a defect.
 leads, trails = [], []
 for where in sorted(set(list(HERE.glob('arms*.json'))
                         + list(HERE.rglob('arms*.json')))):
  try:
   every = read_json(where)['by_run']
  except (KeyError, ValueError, OSError):
   continue
  for run_name, run in sorted(every.items()):
   base = run['arms']['F0']['by_construct']
   above = []
   for arm, cell in sorted(run['arms'].items()):
    if arm == 'F0':
     continue
    for construct in CONSTRUCTS:
     margin = (cell['by_construct'][construct]['spearman']
               - base[construct]['spearman'])
     if margin > 0:
      above.append((arm, construct, margin))
   (trails if above else leads).append((where.name, run_name, above))
 found.append(('readings where F0 is the best arm', str(len(leads))))
 found.append(('readings where some arm reads above F0', str(len(trails))))
 if trails:
  # THE LARGEST OF THOSE MARGINS, which is what says whether any of this
  # matters. The documents have to state it beside the count.
  widest = max(margin for _, _, above in trails for _, _, margin in above)
  take('the largest margin by which an arm reads above F0 in any reading',
       widest, '%.6f')
  if widest >= 0.01:
   problems.append('an arm reads %.4f above F0 in some reading, which is at '
                   'the promotion threshold, so the reading of this module '
                   'cannot stand on the point estimates alone' % widest)

 # The interval of the two arms the card quotes, which is what makes the point
 # estimates above a reading about a rule and not about significance.
 for arm in ('F0', 'F1'):
  low, high = primary[arm]['by_construct']['fluency']['interval_95']
  take(f'{arm} fluency interval low', low)
  take(f'{arm} fluency interval high', high)

 # The per-block gains, which the sensitivity run explains the table by.
 for width, label in ((2048, 'encoder'), (17, 'phone diagnostics'), (7, 'pause block')):
  take(f'gain of the {label}', (2048 / width) ** 0.5, '%.3f')

 # The sensitivity: with the gain at 1 the narrow blocks cost nothing.
 flat = arms['by_run'][SENSITIVITY]['arms']
 moves = []
 for arm in ('F1', 'F2', 'F3'):
  for construct in CONSTRUCTS:
   base = flat['F0']['by_construct'][construct]['spearman']
   moves.append(abs(flat[arm]['by_construct'][construct]['spearman'] - base))
 # The bound over F1, F2 and F3 in both constructs, which is wider than the
 # bound over the cells the note tables, because that table is fluency except
 # for its last row.
 take('the largest move at gain 1 over both constructs', max(moves), '%.4f')
 if max(moves) >= 0.001:
  problems.append('a narrow block moves by 0.001 or more at gain 1')

 # F5 at either gain, where the figure is about the information and not the scale.
 take('F5 fluency at gain 1',
      flat['F5']['by_construct']['fluency']['spearman']
      - flat['F0']['by_construct']['fluency']['spearman'], '%+.4f')

 # How much of the corpus has a pause at all, and the two non-monotone counts.
 summary = pauses['primary_summary']
 found.append(('utterances with no internal pause',
               '{:,}'.format(summary['utterances_with_no_internal_pause'])))
 found.append(('utterances', '{:,}'.format(pauses['utterances'])))
 found.append(('looser level finds fewer',
               str(summary['looser_level_finds_fewer_pauses'])))
 found.append(('stricter level finds fewer',
               str(summary['stricter_level_finds_fewer_pauses'])))
 found.append(('levels', str(pauses['levels_db'][0])))
 # THE TWO DETECTORS JOINED, which the documents state at two settings. The
 # join is not in any record: both sides are, and the agreement between them
 # is a property of putting them side by side. THREE of these moved when the
 # off-by-one in the gap arithmetic was fixed, and they were not on the list
 # of figures that move, because the list was made by reading the D2 record
 # and these come from the join.
 d2_for_join = read_json(HERE / 'pauses_d2.json')
 by_id = dict((r['recording_id'], r) for r in d2_for_join['rows'])
 for setting in ('35dB_250ms', '35dB_300ms'):
  pairs = [(r, by_id[r['recording_id']]) for r in pauses['rows']
           if r['recording_id'] in by_id]
  if not pairs:
   problems.append('no recording of pauses_d1 is in pauses_d2, so the join '
                   'the documents report cannot be checked')
   continue
  left = [one['by_setting'][setting]['pauses'] for one, _ in pairs]
  right = [other['gaps_confirmed'] for _, other in pairs]
  any_left = sum(1 for v in left if v > 0)
  any_right = sum(1 for v in right if v > 0)
  agree_any = sum(1 for a, b in zip(left, right) if (a > 0) == (b > 0))
  agree_exact = sum(1 for a, b in zip(left, right) if a == b)
  n = len(pairs)
  label = setting.replace('dB_', ' dB and ').replace('ms', ' ms')
  found.append(('recordings in both records at %s' % label,
                '{:,}'.format(n)))
  found.append(('D1 finds a pause in, at %s' % label,
                '%.1f' % (100.0 * any_left / n)))
  found.append(('D2 confirms one in, at %s' % label,
                '%.1f' % (100.0 * any_right / n)))
  found.append(('the two agree on any pause at %s' % label,
                '%.1f' % (100.0 * agree_any / n)))
  found.append(('the two agree on the exact count at %s' % label,
                '%.1f' % (100.0 * agree_exact / n)))
  # THE COUNTS BEHIND THOSE SHARES, at the primary setting, which the note
  # states beside them so a reader can check the division. They are
  # read from the join and not back-computed: doing the latter was wrong by
  # one in two of the three, which is what rounding to a tenth of a per cent
  # over this many rows costs.
  if setting == '35dB_250ms':
   found.append(('D1 finds a pause in, as a count', str(any_left)))
   found.append(('they agree on any pause, as a count',
                 '{:,}'.format(agree_any)))
   found.append(('they agree on the exact count, as a count',
                 '{:,}'.format(agree_exact)))
   for name, value in (('D1 as a share to two decimals', any_left),
                       ('any pause to two decimals', agree_any),
                       ('the exact count to two decimals', agree_exact)):
    found.append((name, '%.2f' % (100.0 * value / n)))

 # AND THE JOIN FIGURES BOUND TO THEIR OWN SENTENCES. The list above asks
 # whether a value appears in SOME document, which is not the same as every
 # document stating the right one: a plant of 72.4 in one document
 # passed, because the note still said 72.3 and the value was therefore
 # found. These phrases bind each statement to the record, so a figure that
 # is wrong where it is written is reported wherever it is written.
 pairs = [(r, by_id[r['recording_id']]) for r in pauses['rows']
          if r['recording_id'] in by_id]
 if pairs:
  left = [one['by_setting']['35dB_250ms']['pauses'] for one, _ in pairs]
  right = [other['gaps_confirmed'] for _, other in pairs]
  n = len(pairs)
  shares = {
      'any': 100.0 * sum(1 for a, b in zip(left, right)
                         if (a > 0) == (b > 0)) / n,
      'exact': 100.0 * sum(1 for a, b in zip(left, right) if a == b) / n,
      'd2': 100.0 * sum(1 for v in right if v > 0) / n,
  }
  # EVERY DOCUMENT THAT STATES THE FIGURE HAS TO STATE THE RIGHT ONE. The
  # first form of this asked for the phrase in at least one document, and a
  # plant in the note passed because another document still had it. So each
  # role is a pattern, every match of it in every document is read, and a
  # match that is not the derived value is reported with the file it is in.
  must = [
      (r'any pause at all in ([\d.]+) per cent', shares['any'],
       'the share the two detectors agree on having any pause'),
      (r'exact count in ([\d.]+) per cent', shares['exact'],
       'the share they agree on the exact count'),
      (r'D2 confirmed finds a pause in ([\d.]+) per cent', shares['d2'],
       'the share of recordings D2 confirms a pause in'),
  ]
  for pattern, value, name in must:
   wanted = '%.1f' % value
   seen = 0
   for path, body in sorted(texts.items()):
    for got in re.findall(pattern, ' '.join(body.split())):
     seen += 1
     if got != wanted:
      problems.append('%s states %s as %s and the join of the two records '
                      'gives %s' % (path.name, name, got, wanted))
   if not seen:
    problems.append('no document states %s, and the join gives %s, so either '
                    'the sentence changed or the figure went'
                    % (name, wanted))

 # THE SIX COUNTS OF D2 the documents state. They are whole numbers and one
 # decimal, so the four-decimal sweep does not see them, and they all moved
 # when the off-by-one in the gap arithmetic was fixed: 314, 12.7 per cent,
 # 3,745, 517, 3,228 and 13.8 per cent were the figures of the earlier run.
 d2 = read_json(HERE / 'pauses_d2.json')
 d2_rows = d2['rows']
 with_a_pause = sum(1 for r in d2_rows if r['gaps_confirmed'] > 0)
 total_found = sum(r['gaps_found'] for r in d2_rows)
 total_confirmed = sum(r['gaps_confirmed'] for r in d2_rows)
 found.append(('D2 rows', '{:,}'.format(len(d2_rows))))
 found.append(('D2 rows with a confirmed pause', str(with_a_pause)))
 found.append(('that share of the D2 rows',
               '%.1f' % (100.0 * with_a_pause / len(d2_rows))))
 found.append(('gaps found over the D2 rows', '{:,}'.format(total_found)))
 found.append(('gaps confirmed over the D2 rows', str(total_confirmed)))
 found.append(('gaps found less gaps confirmed',
               '{:,}'.format(total_found - total_confirmed)))
 found.append(('confirmed over found',
               '%.1f' % (100.0 * total_confirmed / total_found)))
 # The minimum pause of the primary D2 reading, and the sensitivity beside it.
 found.append(('D2 minimum pause in ms',
               str(int(round(d2['minimum_pause_s'] * 1000)))))
 sensitivity = HERE / 'pauses_d2_300ms.json.gz'
 if not sensitivity.exists():
  problems.append('the protocol repeats the analysis at 300 ms and reports '
                  'both, and this directory holds no 300 ms reading of D2')
 else:
  other = read_json(sensitivity)
  if other['minimum_pause_s'] == d2['minimum_pause_s']:
   problems.append('the 300 ms reading of D2 has the same minimum pause as '
                   'the primary one, %r, so one of the two files is a copy'
                   % other['minimum_pause_s'])
  found.append(('the D2 sensitivity minimum pause in ms',
                str(int(round(other['minimum_pause_s'] * 1000)))))
  # THE COUNTS OF THE SENSITIVITY, and the differences the note states over
  # them. A note that reports only the primary reading of a threshold the
  # protocol says to repeat is the thing this requires to be visible.
  other_rows = other['rows']
  other_with = sum(1 for r in other_rows if r['gaps_confirmed'] > 0)
  other_found = sum(r['gaps_found'] for r in other_rows)
  other_confirmed = sum(r['gaps_confirmed'] for r in other_rows)
  found.append(('rows with a confirmed pause at the sensitivity',
                str(other_with)))
  found.append(('gaps found at the sensitivity',
                '{:,}'.format(other_found)))
  found.append(('gaps confirmed at the sensitivity', str(other_confirmed)))
  found.append(('gaps the higher threshold drops',
                '{:,}'.format(total_found - other_found)))
  found.append(('that share of the gaps found',
                '%.1f' % (100.0 * (total_found - other_found) / total_found)))
  found.append(('confirmed gaps the higher threshold drops',
                str(total_confirmed - other_confirmed)))
 found.append(('minimum pause in ms',
               str(int(pauses['minimum_pause_s'][0] * 1000))))

 # The conditions the report fixes, which no document may contradict.
 for key, value in (('seed', 42), ('resamples', 2000)):
  if arms[key] != value:
   problems.append(f'{key} is {arms[key]!r}')
 if not arms['selects_nothing']:
  problems.append('the arms report does not say it selects nothing')
 if pauses['smoke_test']:
  problems.append('the pause report is a smoke run')
 # THE RESIDENT PEAKS, AND THE DURATIONS THAT ARE NOT THERE. The three
 # conditions paragraphs of this module gave a peak and a wall-clock time as
 # plain facts, with the contention named and nothing said about what it does
 # to either. A peak measured while another module reads is a lower bound,
 # because what the kernel reclaimed never reaches ru_maxrss, and a duration
 # measured then belongs to the pair of runs. One of those durations was also
 # the base of a ratio that was wrong by a factor of four. The durations are
 # withdrawn and these rules are what the notes now say is checked.
 peaks = {}
 for peak_path in sorted(HERE.glob('*-peak.json')):
  peak = json.loads(peak_path.read_text())
  if 'peak_resident_gib' not in peak or 'peak_resident_kb' not in peak:
   problems.append('%s holds %s and is read as a peak record'
                   % (peak_path.name, sorted(peak)))
   continue
  gib = peak['peak_resident_kb'] / 1048576.0
  if abs(gib - peak['peak_resident_gib']) > 0.0005:
   problems.append('%s records %d KiB, which is %.4f GiB, and gives '
                   'peak_resident_gib as %r'
                   % (peak_path.name, peak['peak_resident_kb'], gib,
                      peak['peak_resident_gib']))
  peaks['%.3f' % peak['peak_resident_gib']] = peak_path.name
  # A PEAK RECORD PRESENT NEEDS A PARAGRAPH, and a peak record absent needs
  # nothing. The conditions paragraphs of the three notes leave the published
  # reading, because a peak measured beside another module's long pass is not
  # a cost figure of this one, and then no document states a peak and none
  # should. take() required a holder unconditionally, so dropping those
  # paragraphs while the records stayed was a divergence, and dropping both
  # has to be clean. The other direction below is the one that matters: a GiB
  # figure in a document with no record behind it is still refused.
  take('the resident peak of %s' % peak_path.name.replace('-peak.json', ''),
       peak['peak_resident_gib'], '%.3f', required=False)

 # EVERY GiB FIGURE OF EVERY DOCUMENT IS ONE OF THOSE PEAKS. Asking only that
 # each recorded peak appear somewhere is the other direction and leaves a
 # figure nobody recorded unchecked: the note on D1 stated 0.617 GiB for a
 # smoke run, no peak record held it, and the sweep passed because a per-item
 # table elsewhere in the directory happens to contain that string.
 for document, text in texts.items():
  flat = ' '.join(text.split())
  for para in re.split(r'\n\s*\n', text):
   # THE ZONE IS THE PARAGRAPH, and a paragraph carrying a correction mark is
   # where a withdrawn figure is allowed to be quoted. Wider than that and the
   # rule refuses the correction that withdrew the figure, which is what it
   # did on its first run.
   if '**Correction of' in para:
    continue
   para_flat = ' '.join(para.split())
   for figure in sorted(set(re.findall(r'(\d+\.\d{3}) GiB', para_flat))):
    if figure not in peaks:
     problems.append('%s states %s GiB and no *-peak.json of this directory '
                     'records that peak, so it is a resident figure with no '
                     'source' % (document.name, figure))
    elif 'hold none of those fields' not in flat:
     # NOT "lower bound", which is what this rule asked for until the
     # direction was withdrawn. A peak is suppressed by reclaim only under
     # pressure, and with swap denied an anonymous page cannot be reclaimed at
     # all, so calling the peak a lower bound asserts a direction these
     # records cannot support: they hold an exit code, the peak in two units
     # and a sentence, and no field about pressure. What the document has to
     # say is that the module cannot answer it.
     problems.append('%s states %s GiB, from %s, and no paragraph of it says '
                     'that the peak records hold none of the fields that would '
                     'say whether the number was free to be larger'
                     % (document.name, figure, peaks[figure]))

 # THE LOG OF THE ARMS RUN HOLDS NO CLOCK TIME, which is what its note says
 # about it. If one is ever written there the sentence stops being true, and
 # this is the only thing that would notice.
 arms_log = HERE / 'arms.log'
 if not arms_log.exists():
  problems.append('arms.log is not beside this note')
 else:
  clock = re.findall(r'\b\d{1,2}:\d{2}\b', arms_log.read_text())
  if clock:
   problems.append('the arms note says arms.log records no clock time and it '
                   'records %r, so either the log gained a time or the note is '
                   'wrong about it' % clock[:3])

 # AND THE WITHDRAWN DURATIONS STAY WITHDRAWN, with the ratio one of them
 # carried. Each may appear in the paragraph that withdraws it and nowhere
 # else, which is the rule the other modules of this contribution use for a
 # figure a correction took back.
 WITHDRAWN = {
     'four minutes and ten seconds': 'the duration of the arms run',
     'two minutes and fifty-five seconds': 'the duration of the D1 run',
     'thirty-five seconds': 'the duration of the D2 run',
     'a twentieth of what d1 cost': 'the ratio between them, which was a '
                                    'fifth and not a twentieth',
 }
 for document, text in texts.items():
  live = '\n'.join(para for para in re.split(r'\n\s*\n', text)
                    if '**Correction of' not in para
                    and 'an earlier form of this paragraph' not in para)
  flat_live = ' '.join(live.split()).lower()
  for phrase, what in sorted(WITHDRAWN.items()):
   if phrase in flat_live:
    problems.append('%s states %r outside the paragraphs that withdraw it, '
                    'and that is %s: a wall-clock time from a machine running '
                    'two modules is not a figure about either'
                    % (document.name, phrase, what))

 # THE SHARE OF THE TRAINING ROWS THIS MODULE DOES NOT FIT ON. AMENDMENT-3.md
 # states it as the reason a reading of F0 here would not reproduce the release
 # figure, and nothing derived it, so it was a figure with no source: both
 # counts are in this record, the rows left out of the training partition and
 # the rows fitted on, and the share is the first over their sum. The two
 # counts are required in the prose as well, because a percentage whose
 # denominator is not written cannot be checked by a reader.
 left_out = arms['rows']['left_out']['train']
 fitted_on = arms['rows']['fitted_on']
 take('the training rows left out, as a share',
      100.0 * left_out / (fitted_on + left_out), '%.2f')
 # AND THE TWO COUNTS IN THE PARAGRAPH THAT WRITES THE SHARE, not somewhere
 # in the module. Measured: asking for them anywhere let both counts be
 # changed in this paragraph and the run still passed, because ten documents
 # mention 1,979 and 2,000 between them. A denominator a reader has to go and
 # find is not a denominator the percentage is checkable against.
 share = '%.2f per cent' % (100.0 * left_out / (fitted_on + left_out))

 def live_paragraphs(text):
  """The paragraphs a claim can be made in.

  NOT THE DECLARATION SECTION, and that was a false pass. The section
  a Figures derived here section names the figure and its derivation, so it
  writes the share and both counts itself. Counting it meant the body of the
  amendment could state any percentage at all and this rule stayed quiet,
  because the declaration went on satisfying it. A paragraph that explains a
  figure cannot be the paragraph that supports it.
  """
  out, skipping = [], False
  for para in re.split(r'\n\s*\n', text):
   stripped = para.lstrip()
   if stripped.startswith('## '):
    skipping = stripped.startswith('## Figures derived here')
   if skipping or '**Correction of' in para:
    continue
   out.append(para)
  return out

 holding = [para for text in texts.values()
            for para in live_paragraphs(text) if share in para]
 if not holding:
  problems.append('no paragraph of any document writes %s, the share of the '
                  'training rows this module does not fit on' % share)
 # THE SHARE NEEDS A DENOMINATOR IN THE SAME PARAGRAPH, and two pairs give
 # it: the rows left out against the manifest, or the rows fitted on against
 # the manifest. The rule used to demand the second pair alone, so a paragraph
 # that states 21 and 2,000, which determines the share exactly, was refused,
 # while amendment 3 states the first pair and is registered text this module
 # does not rewrite. Either pair passes and neither present fails.
 pairs = (('{:,}'.format(left_out), '{:,}'.format(fitted_on + left_out)),
          ('{:,}'.format(fitted_on), '{:,}'.format(fitted_on + left_out)))
 for para in holding:
  if any(all(one in para for one in pair) for pair in pairs):
   continue
  for count, what in ((' and '.join(pairs[0]) + ', or ' + ' and '.join(pairs[1]),
                       'a pair that gives the share a denominator'),):
   if True:
    problems.append('a paragraph writes %s and does not state %s, %s, and the '
                    'share is that count against the %d left out, so the '
                    'percentage stands there with no denominator a reader can '
                    'check it against' % (share, count, what, left_out))

 # A SENTENCE OR A TABLE ROW HOLDS THE FIGURE, which is not the same as the
 # figure being somewhere in the module. Requiring a value to appear in any
 # document is the weak form, and it was measured to be too weak here: with
 # 829 changed to 830 in the table of the census, the run reported no
 # divergence, because 829 was still written in the sentence below the table.
 # Dropping "Three cells" to "Some cells" passed too, because the figure asked
 # for was the single character 3. What binds a figure is the piece of prose
 # that claims it.
 def live_pieces():
  '''Every paragraph and every table row of every document, with its file.'''
  out = []
  for document, text in texts.items():
   for para in live_paragraphs(text):
    lines = [one for one in para.splitlines() if one.strip()]
    rows = [one for one in lines if one.lstrip().startswith('|')]
    if rows:
     # A TABLE IS NOT ONE PIECE. Its rows are read apart, so a figure that
     # belongs to F1 cannot be satisfied by the row of F5.
     for one in rows:
      if set(one.replace('|', '').strip()) <= set('-: '):
       continue
      out.append((document, one))
     rest = [one for one in lines if one not in rows]
     if rest:
      out.append((document, '\n'.join(rest)))
    else:
     out.append((document, para))
  return out

 pieces = live_pieces()

 def bind(patterns, wanted, what, columns=None, in_document=None):
  '''Require every piece of prose that matches patterns to carry wanted.

  EVERY MATCH AND NOT ONE OF THEM. A rule that accepts any agreeing piece
  passes while another piece says the opposite, and the project has been
  caught by that before. So the pieces that match are found, the absence of
  any match is a divergence, and a match that lacks the figure is one too.
  '''
  # THE SHAPE OF A TABLE TELLS IT FROM ANOTHER TABLE. Binding the row of F0
  # by its name and its figure matched four tables at once, among them the
  # card's own and the 300 ms table, which do not carry a change column and
  # were reported for not writing a word they have no column for. The number
  # of columns is a property of the table the figures belong to.
  # AND WHICH DOCUMENT, where the shape is not enough to tell two tables
  # apart. The arms table of the card and a table of the restricted note both
  # carry the row of F0 with the same figure and the same number of columns,
  # so a bind by shape alone found the second when the first was planted and
  # passed on the strength of a different table.
  for one in ([wanted] if isinstance(wanted, str) else list(wanted)):
   bound.append((what, one))
  holding = [(document, piece) for document, piece in pieces
             if all(re.search(one, piece) for one in patterns)
             and (columns is None or piece.count('|') == columns + 1)
             and (in_document is None
                  or Path(document).name == in_document)]
  if not holding:
   problems.append('no sentence and no table row of any document matches %s, '
                   'so %s is stated nowhere this program can bind it'
                   % (' and '.join(patterns), what))
   return
  for document, piece in holding:
   # THE LINE BREAKS OF THE SOURCE ARE NOT PART OF THE CLAIM. The prose is
   # wrapped at the margin, so a phrase this program asks for falls across
   # two lines as often as not: "F3 fluency by 0.0007" was written in the
   # note and reported as missing because the file has a newline after F3.
   flat = ' '.join(piece.split())
   for one in ([wanted] if isinstance(wanted, str) else wanted):
    if one not in flat:
     problems.append('%s carries a piece that matches %s and does not write '
                     '%s, which is %s: %s'
                     % (document.name, ' and '.join(patterns), one, what,
                        ' '.join(piece.split())[:90]))

 # THE F0 CENSUS, BOUND TO THE SENTENCE THAT REPORTS IT, in the slot each
 # figure belongs to. The two counts are small integers, which the sweep
 # accepts at random almost always, so presence somewhere in the module would
 # be no check on them at all.
 if trails:
  bind([r'readings the arms records', r'have some arm above F0'],
       ['%d readings' % (len(leads) + len(trails)),
        '%d have some arm above F0' % len(trails)],
       'how many readings have an arm above F0')
  # THE SENTENCES THAT STATE IT, not every sentence that mentions it. A
  # sentence that names the figure without quoting it, which is what the
  # note's account of this program does, was refused by a rule that asked
  # every mention to carry the figure.
  bind([r'largest margin (?:being|in any of them is)'], '%.6f' % widest,
       'the largest margin by which an arm reads above F0')

 # THE TWO SENSITIVITY READINGS OF AMENDMENT 4, whose figures are REQUIRED in
 # the documents and not merely permitted by the sweep. The sweep is the weak
 # direction: it refuses a figure with no source. This is the strong one: a
 # figure this program derives has to appear in some document, so dropping a
 # sentence of the note takes the figure with it and this program says so.
 census = HERE / 'pauses-in-speech-2026-12-07' / 'pauses-in-speech.json'
 restricted = HERE / 'restricted-2026-12-07' / 'pauses-restricted.json'
 restricted_arms = HERE / 'restricted-2026-12-07' / 'arms.json'
 def present(where):
  return where.exists() or Path(str(where) + '.gz').exists()

 for where in (census, restricted, restricted_arms):
  if not present(where):
   problems.append('%s is not in this directory and amendment 4 registered '
                   'the reading it holds, so its figures would have no source'
                   % where.relative_to(HERE))
 if present(census):
  body = read_json(census)['by_setting']['35dB_250ms']
  # THE FIELD NAMES ARE THE RECORD'S, not names from memory. Writing five
  # names by hand cost a KeyError on the first run: the record says
  # entirely_outside_the_aligned_speech and the name here was shorter.
  for key in ('internal_pauses', 'entirely_outside_the_aligned_speech',
              'straddling_an_edge', 'wholly_inside_the_aligned_speech',
              'recordings_with_no_pause_inside_the_speech'):
   if key not in body:
    problems.append('the census record carries no %s, so the count the note '
                    'states has no source' % key)
    continue
   found.append(('%s at the primary setting' % key.replace('_', ' '),
                 '{:,}'.format(body[key])))
  # THE CENSUS ROW, bound to the row that tables it and to the sentence that
  # divides it. A count changed in one of the two and left in the other is
  # the plant that passed before this.
  four = ['{:,}'.format(body[key]) for key in
          ('internal_pauses', 'entirely_outside_the_aligned_speech',
           'straddling_an_edge', 'wholly_inside_the_aligned_speech')]
  bind([r'^\|\s*1,715'], four, 'the census of D1 pauses against the speech')
  # THE COMPARISON TABLE OF THE D2 NOTE, every cell of it, and the two ratios
  # of the sentence under it. Five of its figures were a run behind: the title
  # said the confirmation discards six sevenths when it discards 87.9 per cent,
  # and the confirmed column read 517, 475.2 s, 2,164 and 87.3 per cent against
  # 508, 478.7 s, 2,170 and 87.6 per cent, with the ratio before confirmation
  # 2.18 against 2.45. Nothing derived them, so nothing refused them. The D1
  # column is the same join the census of the restricted reading reads: the
  # internal silences of the primary setting over the recordings D2 could
  # measure, by the module's own edge tolerance.
  d1_rows = read_json(HERE / 'pauses_d1.json')['rows']
  duration_of = {r['recording_id']: r['duration_s'] for r in d1_rows}
  silences = read_json(HERE / 'pauses_d1_silences_primary.json')
  both = {r['recording_id'] for r in d2_rows}
  tolerance = 0.02
  d1_internal = 0
  d1_seconds = 0.0
  d1_without = 0
  for one in both:
   inside = [(a, b) for a, b in silences.get(one, [])
             if a > tolerance and b < duration_of[one] - tolerance]
   d1_internal += len(inside)
   d1_seconds += sum(b - a for a, b in inside)
   if not inside:
    d1_without += 1
  d2_seconds = sum(r['pause_seconds'] for r in d2_rows)
  d2_without = len(d2_rows) - with_a_pause
  table = [
   ('internal pauses found', '{:,}'.format(d1_internal), str(total_confirmed)),
   ('total pause time', '%.1f s' % d1_seconds, '%.1f s' % d2_seconds),
   ('recordings with no pause',
    '%s, %.1f per cent' % ('{:,}'.format(d1_without),
                           100.0 * d1_without / len(d2_rows)),
    '%s, %.1f per cent' % ('{:,}'.format(d2_without),
                           100.0 * d2_without / len(d2_rows))),
  ]
  for quantity, left, right in table:
   bind([r'^\|\s*%s\s*\|' % quantity], [left, right],
        'the row of %s in the comparison table of the D2 note' % quantity,
        columns=3, in_document='PAUSES-D2-NOTE.md')
  # THE SENTENCE UNDER THE TABLE, bound and not merely present. found()
  # requires its value to be somewhere in some document, which is presence
  # and not agreement: 2.18 sat under the table while the record gave 2.45,
  # and 2.18 is a figure this module derives elsewhere, so nothing refused it.
  # THE CELLS THAT MOVED AGAINST THE REST, counted and not stated. The note
  # said one cell of nine when the restriction cost F4 both constructs, and
  # the card named the fall in fluency alone. The count comes from the two
  # records.
  arms_of = lambda d: d['by_run']['P_ref, release gain']['arms']
  published = arms_of(read_json(HERE / 'arms.json'))
  tight = arms_of(read_json(HERE / 'restricted-2026-12-07' / 'arms.json'))
  with_block = sorted(one for one in tight
                      if any(b.startswith('P:') for b in tight[one]['blocks']))
  cells = [(one, c) for one in with_block for c in ('fluency', 'prosody')]
  fell = [(one, c) for one, c in cells
          if tight[one]['by_construct'][c]['spearman']
          < published[one]['by_construct'][c]['spearman']]
  bind([r'cells of the reading can move'],
       ['%d arms use the' % len(with_block),
        '%d cells of the reading can move' % len(cells),
        '%d improve' % (len(cells) - len(fell))],
       'how many arms use the block, how many cells can move, how many rose',
       in_document='RESTRICTED-NOTE.md')
  bind([r'moved against the direction of the other'],
       ['the %d cells of the %d that moved against the direction of the '
        'other %d' % (len(fell), len(cells), len(cells) - len(fell))],
       'the cells that moved against the rest, and the rest',
       in_document='RESTRICTED-NOTE.md')
  if sorted({one for one, _ in fell}) != ['F4']:
   problems.append('the note names F4 as the only arm that falls under the '
                   'restriction, and the records make it %s'
                   % ', '.join(sorted({one for one, _ in fell})))
  # THE TWO CENSUS TABLES OF THE D1 NOTE, every row of both, which nothing
  # derived: the share of recordings by how many internal pauses they have,
  # and the share with none at each level. Twenty-two shares and counts sat in
  # those tables, swept only at one decimal, where the sweep is worth little.
  from collections import Counter
  d1_all = read_json(HERE / 'pauses_d1.json')['rows']
  total = len(d1_all)
  by_count = Counter(r['by_setting'][PRIMARY_SETTING_D1]['pauses']
                     for r in d1_all)
  for many in sorted(one for one in by_count if one <= 7):
   bind([r'^\|\s*%d\s*\|' % many],
        ['{:,}'.format(by_count[many]),
         '%.1f %%' % (100.0 * by_count[many] / total)],
        'the row of %d internal pauses in the census of the D1 note' % many,
        columns=3, in_document='PAUSES-D1-NOTE.md')
  over = sum(n for one, n in by_count.items() if one > 7)
  bind([r'^\|\s*more than 7\s*\|'],
       ['{:,}'.format(over), '%.1f %%' % (100.0 * over / total)],
       'the row of more than 7 internal pauses in the census of the D1 note',
       columns=3, in_document='PAUSES-D1-NOTE.md')
  for level, how in ((30, '30 dB below peak'), (35, '35 dB below peak, primary'),
                     (40, '40 dB below peak')):
   setting = '%ddB_250ms' % level
   none = sum(1 for r in d1_all
              if r['by_setting'][setting]['pauses'] == 0)
   bind([r'^\|\s*%s\s*\|' % how],
        ['{:,}'.format(none), '%.1f %%' % (100.0 * none / total)],
        'the row of %s in the table of the share with no pause' % how,
        columns=3, in_document='PAUSES-D1-NOTE.md')
  # THE RECORDS CARRY NO MACHINE EITHER. The reason a report gives for
  # selecting nothing is a text field, so a sweep of the prose never saw it:
  # four arms records said the corpora are not on this host, which is a fact
  # about a machine and not about the reading. The field is read and refused.
  for where in sorted(set(list(HERE.glob('arms*.json'))
                          + list(HERE.rglob('arms*.json')))):
   try:
    said = read_json(where).get('why_no_selection') or ''
   except (ValueError, OSError):
    continue
   for word in ('this host', 'on this machine', '/home/'):
    if word in said:
     problems.append('%s gives its reason for selecting nothing as %r, which '
                     'names the machine it ran on rather than the reading'
                     % (where.name, said))
  bind([r'^#\s+Detector D2', r'the confirmation discards'],
       ['%.1f per cent' % (100.0 * (total_found - total_confirmed)
                           / total_found)],
       'the share the confirmation discards, in the title of the note',
       in_document='PAUSES-D2-NOTE.md')
  bind([r'after confirmation D2 finds', r'times what D1 finds'],
       ['%.2f' % (total_confirmed / d1_internal),
        '%.2f' % (total_found / d1_internal)],
       'the two ratios of the sentence under the comparison table',
       in_document='PAUSES-D2-NOTE.md')
  # THE COMPARISON TABLE OF THE D2 NOTE, whose D1 column is this same count.
  # The table was derived by nothing: a plant that moved the internal pauses
  # of D1 by one passed, because the sweep refuses only a figure no record
  # derives and 1,716 is one some record does. Its row binds to the record.
  bind([r'internal pauses found'], [four[0]],
       'the D1 internal pauses of the comparison table of the D2 note',
       columns=3)
  # THE ARMS TABLE OF THE PRIMARY READING, row by row. Its figures were only
  # swept, and the sweep refuses a figure no record derives: the base arm's
  # fluency moved by one ten-thousandth is still a figure some record of this
  # module derives, so a wrong row passed. A row is bound to the record the
  # way the rows of the restricted table are.
  for arm in ARMS:
   cells = []
   for construct in CONSTRUCTS:
    rho = primary[arm]['by_construct'][construct]['spearman']
    base_rho = primary['F0']['by_construct'][construct]['spearman']
    cells.append('%.4f' % rho)
    cells.append('base' if arm == 'F0' else '%+.4f' % (rho - base_rho))
   bind([r'^\|\s*\*{0,2}%s\*{0,2}\s*\|' % arm, r'%s' % cells[0]], cells,
        'the row of %s in the arms table of the card' % arm,
        columns=6, in_document='README.md')
  bind([r'of the 1,715', r'per cent'],
       [four[1], '%.1f per cent' % (100.0 * body['entirely_outside_the_aligned_speech']
                                    / body['internal_pauses'])],
       'the share of D1 pauses outside the aligned speech')
  bind([r'recordings have no pause inside the speech at'],
       ['{:,}'.format(body['recordings_with_no_pause_inside_the_speech']),
        '{:,}'.format(read_json(census)['recordings'])],
       'the recordings with no pause inside the speech')
  # The share that falls outside, which the note states and no record holds.
  take('the share of D1 pauses outside the aligned speech',
       100.0 * body['entirely_outside_the_aligned_speech']
       / body['internal_pauses'], '%.1f')
 if present(restricted) and present(restricted_arms):
  rows = read_json(restricted)['rows']
  # THE NO-PAUSE COUNT IS THE PREDICTION P4, read from the restricted block
  # itself and not from the census, because the prediction is about what the
  # block the arms were fitted on contains.
  no_pause = sum(1 for row in rows
                 if row['by_setting']['35dB_250ms']['p3_no_pause_indicator'] == 1.0)
  found.append(('recordings whose restricted block is the no-pause case',
                '{:,}'.format(no_pause)))
  after = read_json(restricted_arms)['by_run']
  for run_name, label in ((PRIMARY, 'at the release gain'),
                          (SENSITIVITY, 'at gain 1')):
   if run_name not in after:
    continue
   new_base = after[run_name]['arms']['F0']['by_construct']
   old_base = arms['by_run'][run_name]['arms']['F0']['by_construct']
   above = []
   for arm in ARMS:
    for construct in CONSTRUCTS:
     rho = after[run_name]['arms'][arm]['by_construct'][construct]['spearman']
     was = arms['by_run'][run_name]['arms'][arm]['by_construct'][construct]['spearman']
     take('%s %s restricted %s' % (arm, construct, label), rho)
     # A CELL THAT DID NOT MOVE IS CHECKED AS A PROPERTY BELOW AND NOT AS A
     # FIGURE. Requiring the string +0.0000 in the prose put four entries of
     # F0 and F2 on the list of figures no document carries, and what those
     # cells have to satisfy is that they did not move at all, which the
     # refusal under this loop tests exactly and a rounded string does not.
     if rho != was:
      take('%s %s restricted %s against the published reading'
           % (arm, construct, label), rho - was, '%+.4f')
     # AN ARM THAT USES THE PAUSE BLOCK IS READ FROM THE RECORD, which names
     # the blocks of every arm, and not from a list here. F2 reads 0.0001
     # above F0 in fluency at gain 1 and uses no pause block, so a list that
     # counted it would have reported the failure of a prediction about the
     # pause block over an arm the block is not in.
     blocks = after[run_name]['arms'][arm].get('blocks') or []
     uses_the_block = any(one.split(':')[0].startswith('P') for one in blocks)
     if arm != 'F0' and uses_the_block and rho > new_base[construct]['spearman']:
      above.append('%s %s' % (arm, construct))
   # EACH ROW OF THE RESTRICTED TABLE, bound to that arm's row. Both figures
   # and the change, so a row that keeps the published value and reports a
   # change that does not follow from it is a divergence. The change of a
   # cell that did not move is written as a word, because a table that says
   # +0.0000 invites the reader to compute a difference of nothing.
   for arm in ARMS:
    row = []
    for construct in CONSTRUCTS:
     rho = after[run_name]['arms'][arm]['by_construct'][construct]['spearman']
     was = arms['by_run'][run_name]['arms'][arm]['by_construct'][construct]['spearman']
     row += ['%.4f' % was, '%.4f' % rho,
             'none' if rho == was else '%+.4f' % (rho - was)]
    bind([r'^\|\s*\*{0,2}%s\*{0,2}\s*\|' % arm, r'%s' % row[0]], row,
         'the row of %s in the table of the reading %s' % (arm, run_name),
         columns=len(row) + 1)
   # AN ARM THAT USES THE BLOCK AND NO LONGER TRAILS THE BASE is the whole
   # content of prediction P1, so the count of them is derived here and the
   # note has to state it. P1 said there would be none; at gain 1 there are
   # three, and a reading that quietly dropped that sentence would leave this
   # figure in no document and this program would refuse.
   if above:
    found.append(('arms that use the block and read above F0 %s' % label,
                  str(len(above))))
    # AND EACH OF THEM BY NAME AND BY MARGIN, in the piece that reports the
    # failure. The count alone was the single character 3, which every
    # document writes for other reasons, so dropping the sentence passed.
    if run_name == SENSITIVITY:
     margins = []
     for one in above:
      arm, construct = one.split()
      rho = after[run_name]['arms'][arm]['by_construct'][construct]['spearman']
      margins.append('%s %s by %.4f'
                     % (arm, construct,
                        rho - new_base[construct]['spearman']))
     bind([r'read above F0'], margins,
          'the cells that read above F0 at gain 1, which is the failure of '
          'prediction P1')
  # F0 AND F2 ARE THE INVARIANT: they use no pause block, so the restriction
  # cannot move them, and a restriction that moved them measured something
  # else. This is a property and not a figure, so it is refused and not swept.
  for run_name in (PRIMARY, SENSITIVITY):
   if run_name not in after:
    continue
   for arm in ('F0', 'F2'):
    for construct in CONSTRUCTS:
     if (after[run_name]['arms'][arm]['by_construct'][construct]['spearman']
         != arms['by_run'][run_name]['arms'][arm]['by_construct'][construct]['spearman']):
      problems.append('%s %s moved under the restriction of the pause block '
                      'in the run %s, and %s uses no pause block, so the '
                      'restricted fit changed something else as well'
                      % (arm, construct, run_name, arm))

 # The raw detector output line 111 of the protocol requires has to be there,
 # and it has to cover every recording the aggregates cover.
 raw = json.loads(gzip.open(HERE / 'pauses_d1_intervals.json.gz', 'rt').read())
 if len(raw['by_recording']) != pauses['utterances']:
  problems.append('the interval archive covers %d of %d recordings'
                  % (len(raw['by_recording']), pauses['utterances']))

 # WHAT THIS PROGRAM DERIVES, ON REQUEST, one figure a line with its label.
 # A share, a difference or a ratio is in no record, so a reader who wants to
 # know where such a figure comes from has either a line of prose that names
 # it or this list. Prose written by hand is what this program exists to
 # replace: a figure it derives and binds to the sentence that states it is
 # accounted for by the program itself.
 if DERIVED_ONLY:
  for label, value in sorted(found) + sorted(optional) + sorted(
    (what, one) for what, one in bound):
   print('%s\t%s' % (value, label))
  return 0 if not problems else 1
 print('%d figures derived from the reports' % len(found))
 for document, text in texts.items():
  print('  %s: carries %d of them' % (document.name,
                                      sum(1 for _, v in found if v in text)))
 nowhere = [(label, value) for label, value in found
            if not any(value in text for text in texts.values())]
 for label, value in nowhere:
  problems.append('%s (%s) is in none of the %d documents'
                  % (label, value, len(texts)))

# EVERY FOUR-DECIMAL FIGURE OF THE DOCUMENTS has to be derivable. The checks
 # above verify that each figure this program derives appears somewhere, which
 # is the other direction: it leaves a figure nobody thought to derive
 # unchecked. Here every record of the directory is read, every difference
 # against the base is derived, and a figure in neither set is refused.
 # PER-ITEM TABLES ARE EXCLUDED, and that is the whole difficulty. The reports
 # of this module carry a row per recording: `rows` in the two pause reports
 # and the whole of pauses_d1_silences_primary.json, which is keyed by
 # recording. Reading them makes 31,310 distinct four-decimal values, which
 # cover 75 per cent of everything a figure in [0, 1) could be, so the sweep
 # would pass three wrong figures in every four. Measured, not assumed: the
 # false pass rate is computed below and this program refuses if it rises.
 PER_ITEM_KEYS = ('rows',)
 # pauses_d1_intervals.json.gz is the raw silence intervals, keyed by
 # recording. It is here because the measurement below caught it: when the row
 # tables were committed gzipped the glob started matching it, and the false
 # pass rate went from 1.98 to 36.2 per cent.
 PER_ITEM_FILES = ('pauses_d1_silences_primary.json',
                   'pauses_d1_intervals.json')

 def numbers(o):
  if isinstance(o, dict):
   for key, v in o.items():
    if key in PER_ITEM_KEYS:
     continue
    for one in numbers(v):
     yield one
  elif isinstance(o, list):
   for v in o:
    for one in numbers(v):
     yield one
  elif isinstance(o, (int, float)) and not isinstance(o, bool):
   yield '%.4f' % o
   # AND THE MAGNITUDE. The pattern that reads figures out of the documents
   # does not capture a leading minus, so a record holding -0.0214 left the
   # document's 0.0214 underivable and the sweep reported the note as wrong
   # for a figure the record carries. Both forms, so that a negative figure
   # is derivable whether the prose states its sign or its size.
   if o < 0:
    yield '%.4f' % -o
   # AND EVERY OTHER PRECISION THE DOCUMENTS WRITE. This yielded four
   # decimals and nothing else, and the sweep looked for four decimals and
   # nothing else, so the 16 three-decimal, 30 two-decimal, 37 one-decimal
   # and 26 percentage figures of these notes were never swept at all. A
   # figure nobody looks for is a figure nobody can get wrong.
   for places in (1, 2, 3):
    yield '%.*f' % (places, o)
    if o < 0:
     yield '%.*f' % (places, -o)
   # The thousands form, which is how the prose writes a count.
   if float(o) == int(o):
    yield '{:,}'.format(int(o))
    yield str(int(o))
    if o < 0:
     yield '{:,}'.format(int(-o))
     yield str(int(-o))

 def derivable(scope=None, also=()):
  """The figures a document may state, read from the records it may cite.

  A FIGURE OF A NOTE COMES FROM ITS OWN READING. This read every record of
  every reading at once, so a figure of the note of one run was derivable
  from a cell of another run it has nothing to do with, and the set grew
  until 5.9 per cent of meaningless four-decimal figures passed the sweep.
  With scope set to a dated directory, what is read is that directory's
  records and the published records beside this program, which is what a
  note of that reading legitimately compares itself against. Nothing else.
  """
  out = set(value for _, value in found)
  out |= set(value for _, value in optional)
  # BOTH FORMS. The row tables are committed gzipped, so a glob of *.json
  # alone reads nothing of them and every figure of their summary becomes
  # underivable, which the sweep would then report as wrong.
  seen = set()
  # AND THEIR RECORDS, under the same rule and for the same reason: a figure
  # of a note in a dated directory has its source in that directory.
  places = [HERE] + ([scope] if scope is not None and scope != HERE else [])
  # AND THE DIRECTORIES THE DOCUMENT NAMES. A note that compares its reading
  # against another one has to say which, and it does: the note of 7 December
  # names arms-300ms-d1-2026-12-07/arms-d1-300ms.json in its prose. Reading
  # the directories a document names is read from the document and not
  # guessed, and it keeps the derivable set to the readings the note is about.
  # WHAT ANOTHER READING LENDS IS ITS RESULTS AND NOT EVERY NUMBER IN ITS
  # RECORD. Reading a named directory whole put 476 more values in the set and
  # the measured false-pass rate went from 3.9 to 5.9 per cent, over the bar
  # this program refuses at. A note that compares itself against another
  # reading tables that reading's point estimates, which is what it is allowed
  # to quote from it, so the interval ends and the paired blocks of a NAMED
  # directory are left out. Its own directory is read whole.
  lent = set()
  for one in also:
   if one in places:
    continue
   for where in sorted(one.glob('arms*.json')):
    try:
     body = read_json(where)
    except (ValueError, OSError):
     continue
    # AND OF ITS PRIMARY RUN ONLY. Lending all four runs of a named reading
    # put the measured false-pass rate at exactly the bar this program
    # refuses at, and a note that tables another reading tables its primary
    # run: the 300 ms table of the note of 7 December is the release gain,
    # as are the three predictions read off it. A note that needs another
    # reading's sensitivity run will be refused here, and widening this is
    # then a deliberate act with a figure beside it.
    run = body.get('by_run', {}).get(PRIMARY)
    if run:
     for construct in CONSTRUCTS:
      base = run['arms']['F0']['by_construct'][construct]['spearman']
      for arm in run.get('arms', {}).values():
       rho = arm.get('by_construct', {}).get(construct, {}).get('spearman')
       if rho is None:
        continue
       # The point estimate, and its difference against that reading's own
       # base, which is what the note states beside it and no record holds.
       for value in (rho, rho - base):
        for places_of in (1, 2, 3, 4):
         lent.add('%.*f' % (places_of, value))
         lent.add('%.*f' % (places_of, abs(value)))
  out |= lent
  everywhere = []
  for one in places:
   everywhere += sorted(list(one.glob('*.json')) + list(one.glob('*.json.gz')))
  for where in everywhere:
   plain = where.name[:-3] if where.name.endswith('.gz') else where.name
   # THE PAIR OF FORMS IS TOLD APART BY PATH AND NOT BY NAME. The set that
   # keeps a record from being read twice, once gzipped and once not, was
   # keyed on the file name, which was unique while this glob was flat. Under
   # the recursive glob it made the arms.json of a dated directory a
   # duplicate of the arms.json beside this program, so the whole restricted
   # run was skipped and every figure of its note was reported as having no
   # source.
   key = str(where.relative_to(HERE).parent) + '/' + plain
   if plain in PER_ITEM_FILES or key in seen:
    continue
   seen.add(key)
   for one in numbers(read_json(where)):
    out.add(one)
  # THE 300 MS ARMS RECORD. The note states the paired difference of every
  # cell that moved between the two thresholds, and without this record those
  # figures have no source.
  three_hundred = HERE / 'arms_d2_300ms.json'
  if not three_hundred.exists():
   bad.append('arms_d2_300ms.json is not in this directory and ARMS-NOTE.md '
              'states the arms refitted on the 300 ms block, so every figure '
              'of that section would have no source')
  else:
   for one in numbers(read_json(three_hundred)):
    out.add(one)

  # THE WIDTH OF A PAIRED INTERVAL, which the note states for the widest of
  # the twelve cells where the gain is 1. The record holds the two ends and
  # not the span between them.
  for run in arms['by_run'].values():
   for arm, cells in run.get('paired_against_F0', {}).items():
    for body in cells.values():
     try:
      out.add('%.4f' % (body['high'] - body['low']))
     except (KeyError, TypeError):
      pass

  # The differences against the base, which no report stores, for every arm
  # of every run and both constructs.
  for run in arms['by_run'].values():
   for construct in ('fluency', 'prosody'):
    base = run['arms']['F0']['by_construct'][construct]['spearman']
    for body in run['arms'].values():
     change = body['by_construct'][construct]['spearman'] - base
     # The documents write the sign in a table and the regex below finds the
     # digits without it, so both forms are recorded.
     out.add('%.4f' % change)
     out.add('%.4f' % abs(change))
  # A CELL AGAINST THE SAME CELL OF ANOTHER READING. The note of 7 December
  # tables what the restricted block and the 300 ms minimum do to each arm,
  # which is this reading minus the published one, cell by cell. That is a
  # difference across two records and neither holds it. Without it every
  # change column of that note has no source, and the sweep said so: it
  # refused 0.0209, the prosody improvement of F5 under the restriction.
  elsewhere = []
  for one in places:
   if one != HERE:
    elsewhere += sorted(one.glob('arms*.json'))
  for other in elsewhere:
   if other.parent == HERE:
    continue
   try:
    against = read_json(other)['by_run']
   except (KeyError, ValueError, OSError):
    continue
   for name, run in arms['by_run'].items():
    if name not in against:
     continue
    for arm, body in run['arms'].items():
     twin = against[name]['arms'].get(arm)
     if not twin:
      continue
     for construct in ('fluency', 'prosody'):
      change = (twin['by_construct'][construct]['spearman']
                - body['by_construct'][construct]['spearman'])
      out.add('%.4f' % change)
      out.add('%.4f' % abs(change))

  # THE GAIN COSTS: the third column of the sensitivity table is what one
  # arm's change against the base loses when the release gain replaces a gain
  # of 1, which is a difference of two differences and no record holds it.
  runs = list(arms['by_run'])
  for first in runs:
   for second in runs:
    if first == second:
     continue
    for construct in ('fluency', 'prosody'):
     one = arms['by_run'][first]['arms']
     two = arms['by_run'][second]['arms']
     if 'F0' not in one or 'F0' not in two:
      continue
     base_one = one['F0']['by_construct'][construct]['spearman']
     base_two = two['F0']['by_construct'][construct]['spearman']
     for name in one:
      if name not in two:
       continue
      cost = ((one[name]['by_construct'][construct]['spearman'] - base_one)
              - (two[name]['by_construct'][construct]['spearman'] - base_two))
      out.add('%.4f' % cost)
      out.add('%.4f' % abs(cost))
  # THE SPREAD OF EACH BLOCK'S COLUMNS, which the note states to replace an
  # explanation it used to give without measuring. Derived here from the two
  # blocks in this directory rather than stored, since nothing fits or draws
  # to produce it: it is a standard deviation of columns already committed.
  import numpy as np
  loaded = np.load(HERE / 'pause_block_d2.npz')
  d2_block, d2_columns = loaded['block'], [str(c) for c in loaded['columns']]
  aligned = ~np.isnan(d2_block).any(axis=1)
  d1_rows = pauses['rows']
  setting = '35dB_250ms'
  # THE COLUMNS FIELD OF THE REPORT, which is what the runner reads. Taking
  # the keys of a row instead gave 13 columns in dict order, starting with
  # absolute_threshold_dbfs and then the six raw times, so every ratio below
  # was shifted by one place: the figure the note called the spread of p1 in
  # D1 was the spread of the threshold column. No arm figure moves, because
  # fit_arms.py builds its block from this same field and checks it, but the
  # wrong values were in the derivable set, which lets a wrong figure in the
  # prose pass rather than merely leaving it unchecked.
  d1_keys = [str(c) for c in pauses['columns']]
  if len(d1_keys) != len(d2_columns) or d1_keys[2:] != d2_columns[2:]:
   raise SystemExit('the two pause blocks do not agree on the columns that '
                    'name the same feature, so no spread of one is comparable '
                    'with a spread of the other: %r against %r'
                    % (d1_keys, d2_columns))
  d1_block = np.array([[r['by_setting'][setting][k] for k in d1_keys]
                       for r in d1_rows], float)
  for name, block in (('D1', d1_block[aligned]), ('D2', d2_block[aligned])):
   spreads = np.std(block, axis=0)
   for one in spreads:
    out.add('%.4f' % one)
   out.add('%.4f' % float(np.mean(spreads)))
   for j in range(len(d2_columns)):
    other = (d2_block if name == 'D1' else d1_block)[aligned]
    ratio = spreads[j] / max(np.std(other[:, j]), 1e-12)
    out.add('%.4f' % ratio)
    out.add('%.2f' % ratio)
  return out


 def false_pass_rate(known, draws=4000, seed=7):
  """How often a figure that means nothing would pass the sweep.

  A sweep whose derivable set covers most of what a figure could be is not a
  check, and the only way to know is to measure. With the per-item tables
  read this was 75 per cent.
  """
  import random
  rng = random.Random(seed)
  return sum(1 for _ in range(draws)
             if '%.4f' % rng.random() in known) / float(draws)

 def false_pass_by_format(known, draws=4000, seed=7):
  """The same measurement, per precision, because they are not the same.

  Four decimals over this module's figures passes 4 per cent of meaningless
  values. ONE decimal cannot possibly do as well: there are far fewer slots
  and this module's records fill most of them, so the sweep at that precision
  is close to no check at all. Reporting one number for all of them would
  hide that, so each is measured and printed and the reader is told which
  precisions the sweep actually guards.
  """
  import random
  out = {}
  for places, top in ((1, 100.0), (2, 100.0), (3, 1.0), (4, 1.0)):
   rng = random.Random(seed + places)
   hits = sum(1 for _ in range(draws)
              if '%.*f' % (places, rng.random() * top) in known)
   out[places] = hits / float(draws)
  return out

 # A figure that no record and no derivation can produce, with its reason.
 # The module-level ELSEWHERE, not an empty one. This was {} and so the
 # sweep's escape hatch was closed: every figure of another module's records
 # was reported as having no source, which is true of this directory and not
 # true of the project, and the three in AMENDMENT-3.md were reported that
 # way. A name and a reason for each is the right answer, not an empty dict.
 if not ELSEWHERE:
  raise SystemExit('ELSEWHERE is empty and the documents quote figures of '
                   'another module, so the sweep cannot tell a quotation '
                   'from a figure with no source')

 # EVERY VALUE OF EVERY RECORD AS PYTHON WRITES IT, for the figures a document
 # states exactly. A cell whose four-decimal rounding hides the move it is
 # reporting has to be quoted in full, and then the check is the strong one:
 # the string has to be a value some record of the module holds, not a value
 # some record rounds to.
 EXACT_FLOATS = set()
 for where in sorted(set(list(HERE.glob('*.json')) + list(HERE.glob('*.json.gz'))
                         + list(HERE.rglob('*.json'))
                         + list(HERE.rglob('*.json.gz')))):
  try:
   body = read_json(where)
  except (ValueError, OSError):
   continue
  stack = [body]
  while stack:
   one = stack.pop()
   if isinstance(one, dict):
    stack.extend(one.values())
   elif isinstance(one, list):
    stack.extend(one)
   elif isinstance(one, float):
    EXACT_FLOATS.add(abs(one))

 def rounds_to(figure):
  """Does some record value round to this figure, at the places it writes?

  A document quoting a cell exactly writes as many places as it needs, and
  0.8721977739 is the record's 0.8721977739070972 at ten places. So the test
  is a rounding of a record value at the precision stated, which is stronger
  than the sweep: the sweep asks whether some value rounds to four places,
  and here the places are the document's own.
  """
  places = len(figure.split('.')[1])
  return any(('%%.%df' % places) % one == figure for one in EXACT_FLOATS)

 def sweep(texts_to_sweep, into):
  import re
  by_scope = {}
  for document, text in texts_to_sweep.items():
   where = Path(document).parent
   scope = where if where != HERE and where.is_relative_to(HERE) else HERE
   named = tuple(sorted({HERE / one for one in
                         re.findall(r'[\w.-]+-\d{4}-\d{2}-\d{2}', text)
                         if (HERE / one).is_dir()}))
   key = (scope,) + named
   if key not in by_scope:
    by_scope[key] = derivable(scope, named)
   known = by_scope[key]
   # EVERY PRECISION THE DOCUMENTS WRITE, not only four decimals. The
   # pattern was \d+\.\d{4} and the notes also write one, two and three
   # decimals, so those figures went unswept. A figure nobody looks for is a
   # figure nobody can get wrong. The precisions the sweep is worth little at
   # are reported rather than dropped, because an unswept figure and a figure
   # swept by a weak check are different things and the reader should know
   # which this is.
   # A FULL-PRECISION FIGURE IS NOT A FOUR-DECIMAL ONE. The pattern reads
   # the first four decimals of 0.8721977739 and asks for 0.8721, which no
   # record rounds to, so stating a cell exactly was refused. A figure with
   # more than six decimals is required to be a record's own value instead,
   # by the rule below, and the sweep leaves it alone.
   exact = set(re.findall(r'\d+\.\d{7,}', text))
   for one in exact:
    if not rounds_to(one):
     into.append('%s states %s at full precision and no record of this '
                 'directory holds that value' % (document.name, one))
   swept = text
   for one in exact:
    swept = swept.replace(one, '')
   for figure in sorted(set(re.findall(r'\d+\.\d{4}', swept))):
    if figure in known or figure in ELSEWHERE:
     continue
    into.append('%s states %s and no record of this directory holds it and no '
                'difference against a base gives it' % (document.name, figure))
  for figure, why in sorted(ELSEWHERE.items()):
   if not any(figure in text for text in texts_to_sweep.values()):
    into.append('%s is listed as coming from elsewhere, as %s, and no document '
                'states it, so that entry guards nothing' % (figure, why))
  # AND AN ENTRY THAT NO DOCUMENT STATES IS STALE, which is an escape hatch
  # left open for a figure that has gone.
  for figure, why in sorted(ELSEWHERE.items()):
   if not any(figure in body for body in texts_to_sweep.values()):
    into.append('ELSEWHERE names %s as coming from %s and no document swept '
                'here states it, so either the quotation went or this entry '
                'excuses a figure nobody writes' % (figure, why))

 # THE RATE IS JUDGED ON THE WIDEST SET ANY DOCUMENT IS SWEPT AGAINST, not on
 # the published records alone. Each note is now swept against its own reading
 # plus the readings it names, so a note that names another dated directory
 # has a wider set than this program's own, and a bar measured on the narrow
 # set would not cover the sweep that actually ran.
 scopes = {(HERE,): derivable()}
 for document, text in texts.items():
  where = Path(document).parent
  scope = where if where != HERE and where.is_relative_to(HERE) else HERE
  named = tuple(sorted({HERE / one for one in
                        re.findall(r'[\w.-]+-\d{4}-\d{2}-\d{2}', text)
                        if (HERE / one).is_dir()}))
  key = (scope,) + named
  if key not in scopes:
   scopes[key] = derivable(scope, named)
 widest = max(scopes, key=lambda k: len(scopes[k]))
 known = scopes[widest]
 if len(scopes) > 1:
  print('the sweep reads %d set(s) of records, one per reading swept, and the '
        'widest holds %d value(s) against %d for the published records alone'
        % (len(scopes), len(known), len(scopes[(HERE,)])))
 loose = false_pass_rate(known)
 by_format = false_pass_by_format(known)
 print('sweep by precision, share of meaningless figures that would pass: '
       + ', '.join('%d decimal%s %.1f%%'
                   % (p, '' if p == 1 else 's', 100 * by_format[p])
                   for p in sorted(by_format)))
 weak = [p for p in sorted(by_format) if by_format[p] > 0.5]
 if weak:
  print('  the sweep is not a check at %s, and the figures written at those '
        'precisions rest on the records naming them and not on this sweep'
        % ', '.join('%d decimal%s' % (p, '' if p == 1 else 's') for p in weak))
 if loose > 0.05:
  problems.append('%d derivable value(s) cover enough of the space that %.1f '
                  'per cent of meaningless figures would pass the sweep, so it '
                  'is not a check. A per-item table is being read as if it '
                  'were a summary' % (len(known), 100 * loose))
 else:
  print('sweep: %d derivable value(s), and %.2f per cent of meaningless '
        'figures would pass' % (len(known), 100 * loose))
 sweep(texts, problems)

 # THE PER-CELL GUARD, which the sweep is not. A plant of +0.0004 for +0.0003
 # and of -0.1269 for -0.1268 both passed the sweep, because each nudged value
 # is some other cell's real figure. Every triple of every document is bound
 # to a cell of one of the two arms records.
 three = HERE / 'arms_d2_300ms.json'
 known_triples = paired_triples(arms,
                                read_json(three) if three.exists() else {})
 total_tried = total_slipped = total_seen = 0
 for where, body in texts.items():
  for point, low, high in TRIPLE.findall(body):
   written = '%s [%s, %s]' % (point, low, high)
   if written not in known_triples:
    problems.append('%s writes the paired triple %s and no cell of either '
                    'arms record holds it' % (where.name, written))
  slipped, tried, seen = triple_rate(body, known_triples)
  total_slipped += slipped
  total_tried += tried
  total_seen += seen
 if not total_seen:
  problems.append('no document writes a paired point-and-interval triple, so '
                  'the per-cell guard checked nothing and a clean result from '
                  'it would mean nothing')
 elif total_slipped > total_tried * 0.05:
  problems.append('nudging one place of each of the %d triples, %d of %d '
                  'attempts still read as a real triple, %.1f per cent, so '
                  'the per-cell guard is no better than the sweep'
                  % (total_seen, total_slipped, total_tried,
                     100.0 * total_slipped / total_tried))
 else:
  print('triples: %d bound to a cell, and %d of %d one-place nudges would '
        'pass' % (total_seen, total_slipped, total_tried))

 # THE SWEEP HAS TO BE ABLE TO REFUSE.
 planted = []
 sweep({Path('planted.md'): 'A spearman of 0.4242 on the same arm.'}, planted)
 if not any('0.4242' in line for line in planted):
  problems.append('the sweep passed a planted figure of 0.4242, so it derives '
                  'nothing and refuses nothing')

 # The probe: the same check with F1 read where F0 belongs must be caught.
 before = len(problems)
 wrong = '%.4f' % primary['F1']['by_construct']['fluency']['spearman']
 right = '%.4f' % primary['F0']['by_construct']['fluency']['spearman']
 if wrong == right:
  problems.append('F0 and F1 read the same to four decimals, so the probe below '
                  'cannot tell a wrong attribution from a right one')
 elif any(f'| **F0** | xeus+xlsr | **{wrong}**' in text for text in texts.values()):
  problems.append('a document gives F0 the fluency figure of F1')
 if len(problems) == before:
  print('probe: F0 reads %s and F1 %s, and no document gives F0 the second, '
        'which is the substitution a wrong attribution would make' % (right, wrong))

 print('\n%d divergence(s)' % len(problems))
 for line in problems:
  print(' -', line)
 return 1 if problems else 0


# ONE PLANT PER RULE FAMILY, each in the document whose claim it breaks. A
# rule that cannot fail is not a rule, and the two inline probes at the end of
# main() cover only the sweep and one wrong attribution. Each entry is the
# text to change, what to change it to, why, and the document it lives in,
# relative to this directory.
PLANTS = (
 # The arms table of the card, which is what the reading is read from.
 ('| **F0** | xeus+xlsr | **0.8831** | base',
  '| **F0** | xeus+xlsr | **0.8832** | base',
  "the base arm's fluency figure", 'README.md'),
 ('| F5 | P alone | 0.7303 | -0.1528',
  '| F5 | P alone | 0.7303 | -0.1529',
  "the change of the weakest arm against the base", 'README.md'),
 # The census of D1 pauses against the speech, in both of its forms: the row
 # that tables it and the sentence that divides it.
 ('| 1,715 | 829 | 84 | 802 |', '| 1,715 | 830 | 84 | 802 |',
  'a count of the census row', 'results/restricted-2026-12-07/RESTRICTED-NOTE.md'),
 ('So 829 of the 1,715, 48.3 per cent', 'So 829 of the 1,715, 48.4 per cent',
  'the share the sentence derives', 'results/restricted-2026-12-07/RESTRICTED-NOTE.md'),
 ('2,077 of the 2,478 recordings have no pause inside',
  '2,078 of the 2,478 recordings have no pause inside',
  'the recordings with no pause inside the speech',
  'results/restricted-2026-12-07/RESTRICTED-NOTE.md'),
 # The census of readings in which an arm reads above F0, which is the figure
 # the earlier version of the card got wrong in both directions.
 ('readings the arms records hold, 8 have some arm above F0',
  'readings the arms records hold, 7 have some arm above F0',
  'how many readings have an arm above F0', 'README.md'),
 ('the largest margin being 0.000732', 'the largest margin being 0.000632',
  'the largest margin by which an arm reads above F0', 'README.md'),
 # A margin of the restricted run, in the note that tables them.
 ('F1 fluency by 0.0003', 'F1 fluency by 0.0004',
  'a margin of the restricted fit', 'results/restricted-2026-12-07/RESTRICTED-NOTE.md'),
 # And the detector note, which a flat glob once missed entirely.
 ('| internal pauses found | 1,715 | 508 |',
  '| internal pauses found | 1,716 | 508 |',
  'the internal pauses of the detector table', 'results/PAUSES-D2-NOTE.md'),
 # A full-precision cell moved in its last place, which the four-decimal
 # sweep cannot see at all.
 ('0.8721977739 at\n250 ms and 0.8721892974',
  '0.8721977739 at\n250 ms and 0.8721892975',
  'the F4 prosody cell at 300 ms, written in full',
  'results/restricted-2026-12-07/RESTRICTED-NOTE.md'),
 # A share with no denominator in its paragraph. The rule that refuses this
 # was asking for the wrong pair of counts and refused the right paragraph.
 ('The rows: 21 of the 2,000 training rows (1.05 per cent) and 1 development row',
  'The rows: 1.05 per cent of the training rows and 1 development row',
  'the share of the rows left out, with no denominator beside it',
  'results/ARMS-NOTE.md'),
 # The two counts of the direction paragraph, which said one cell of nine.
 ('the 2 cells of the 10 that moved against the direction of the other 8',
  'the 1 cells of the 10 that moved against the direction of the other 9',
  'how many cells moved against the direction of the rest',
  'results/restricted-2026-12-07/RESTRICTED-NOTE.md'),
 ('5 arms use the\nblock, so 10 cells',
  '5 arms use the\nblock, so 12 cells',
  'how many cells of the reading can move',
  'results/restricted-2026-12-07/RESTRICTED-NOTE.md'),
 # The three cells of the comparison table that were a run behind, and the
 # sentence under it. All four passed before the table was derived.
 ('| total pause time | 777.3 s | 478.7 s |',
  '| total pause time | 777.3 s | 478.8 s |',
  'the pause time of the confirmed detector', 'results/PAUSES-D2-NOTE.md'),
 ('| recordings with no pause | 1,483, 59.8 per cent | 2,170, 87.6 per cent |',
  '| recordings with no pause | 1,483, 59.8 per cent | 2,171, 87.6 per cent |',
  'the recordings D2 confirms no pause in', 'results/PAUSES-D2-NOTE.md'),
 ('confirmation it would have found 2.45 times.',
  'confirmation it would have found 2.44 times.',
  'what D2 would find without the confirmation',
  'results/PAUSES-D2-NOTE.md'),
 ('the confirmation discards 87.9 per cent',
  'the confirmation discards 87.8 per cent',
  'the share the confirmation discards, in the title of the note',
  'results/PAUSES-D2-NOTE.md'),
)


def plant_count_in(text):
 """What the note beside this program says its self-check plants."""
 import re
 said = re.search(r'self-check plants ([a-z]+) defects', text)
 return said.group(1) if said else None


WORDS = {9: 'nine', 10: 'ten', 11: 'eleven', 12: 'twelve', 13: 'thirteen',
         14: 'fourteen', 15: 'fifteen', 16: 'sixteen', 17: 'seventeen',
         18: 'eighteen', 19: 'nineteen', 20: 'twenty'}


def self_check():
 """Every plant of the table has to be refused, and the committed text pass."""
 import shutil
 import tempfile
 work = tempfile.mkdtemp(prefix='x7-plants-')
 ok = True
 try:
  READING['root'] = work
  for old, new, why, name in PLANTS:
   body = (MODULE / name).read_text()
   needle = re.compile(r'\s+'.join(re.escape(word) for word in old.split()))
   if len(needle.findall(body)) != 1:
    print('  FAILED: %s holds %d copy(ies) of %r, so this plant says nothing'
          % (name, len(needle.findall(body)), old[:60]))
    ok = False
    continue
   where = Path(work, name)
   where.parent.mkdir(parents=True, exist_ok=True)
   planted = needle.sub(lambda hit: new, body, count=1)
   if planted == body:
    print('  FAILED: planting %r changed nothing' % old[:60])
    ok = False
    continue
   where.write_text(planted)
   try:
    refused = main() != 0
   finally:
    where.unlink()
   if not refused:
    print('  FAILED: %s passed when %s was planted in %s' % (why, old[:40], name))
    ok = False
   else:
    print('  refused when %s was planted in %s' % (why, name))
 finally:
  READING['root'] = None
  shutil.rmtree(work, ignore_errors=True)
 if main() != 0:
  print('  FAILED: the documents as committed do not pass')
  ok = False
 else:
  print('  the documents as committed pass')
 # AND A DOCUMENT HAS TO SAY HOW MANY THERE ARE. A plant added without that
 # document changing leaves a stated count of this program's own plants that is
 # wrong, which is the defect this program exists to refuse. The document is
 # the note beside this file, because the card of the request does not describe
 # a program the request does not carry.
 note = MODULE / 'results' / 'FULL-CHECKER-NOTE.md'
 if not note.exists():
  print('  FAILED: %s is missing, so nothing states how many plants this '
        'self-check carries' % note.name)
  ok = False
 else:
  said = plant_count_in(note.read_text())
  want = WORDS.get(len(PLANTS))
  if said != want:
   print('  FAILED: %s says the self-check plants %s and the table holds '
         '%d, which is %s' % (note.name, said, len(PLANTS), want))
   ok = False
  else:
   print('  %s states %s plants and the table holds %d'
         % (note.name, said, len(PLANTS)))
 print('self-check %s: %d plant(s)' % ('ok' if ok else 'FAILED', len(PLANTS)))
 return 0 if ok else 1


if __name__ == '__main__':
 if '--self-check' in sys.argv[1:]:
  sys.exit(self_check())
 if '--derived' in sys.argv[1:]:
  DERIVED_ONLY = True
  sys.argv = [one for one in sys.argv if one != '--derived']
 sys.exit(main())
