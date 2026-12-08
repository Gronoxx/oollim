"""Every figure of NOTE.md against the records of the quiet window.

The note reports spreads, savings and seven scored predictions. All of them are
derived here from the ladder records this directory holds and from the census of
`../rung-120s-spread-2026-12-05/`, which is the program that decides which
readings of this module are comparable. The census is called rather than
reimplemented, and its rows are split by path into the readings of this window
and the readings that existed before it, so the note cannot quietly pool the two.

A note that does not state a figure the records give is refused, and so is a note
that survives a planted shift, because a checker that cannot fail is not a check.

Usage:
  python3 check_figures.py
"""
import glob, json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
NOTE = os.path.join(HERE, 'NOTE.md')
CENSUS = os.path.join(os.path.dirname(HERE), 'rung-120s-spread-2026-12-05',
                      'build_census.py')
MINE = os.path.basename(HERE)


def ladders():
 """The window's own records, as {option: {replicate: {duration: run}}}."""
 out = {}
 for path in sorted(glob.glob(os.path.join(HERE, 'cost-A*-q*.json'))):
  with open(path, encoding='utf-8') as handle:
   record = json.load(handle)
  name = os.path.basename(path)
  found = re.fullmatch(r'cost-(A\d)-(q\d)\.json', name)
  if not found:
   raise SystemExit('%s is not a ladder of this window and sits beside them, '
                    'so the set this program reads is not the set it names'
                    % name)
  option, replicate = found.groups()
  by_duration = {run['audio_seconds']: run for run in record['runs']}
  missing = [d for d in record['protocol_durations'] if d not in by_duration]
  if missing:
   raise SystemExit('%s covers %s of the protocol durations and the ones it '
                    'misses are %s, so it is not a ladder and this program '
                    'will not average over it'
                    % (name, sorted(by_duration), missing))
  out.setdefault(option, {})[replicate] = by_duration
 return out


STORED = os.path.join(os.path.dirname(CENSUS), 'census.json')


def census_rows():
 """The comparable 120 s readings, from the census, split by where they are.

 REBUILT ONLY WHERE THE RECORDS ARE. The census is built by reading every json
 file under results/, and a published branch carries the directories the card
 names rather than every run the module ever took. Running the builder there
 would produce a smaller census without saying so, and this window would be
 compared against the wrong set of readings while reporting no divergence. So
 the committed census says how many records it was built from, and the builder
 runs only when the tree holds at least that many.
 """
 with open(STORED, encoding='utf-8') as h:
  stored = json.load(h)
 expected = stored.get('records_read')
 if expected is None:
  raise SystemExit('%s holds no records_read, so there is no way to tell a '
                   'tree that cannot rebuild the census from one whose '
                   'records went missing. Rebuild it with build_census.py.'
                   % os.path.basename(STORED))
 here_now = len(glob.glob(os.path.join(os.path.dirname(HERE), '**', '*.json'),
                          recursive=True))
 if here_now < expected:
  print('note: this tree holds %d of the %d json records the census was built '
        'from, so it was not rebuilt here and the readings below come from '
        '%s. The records are on the evidence branch of this module.'
        % (here_now, expected, os.path.basename(STORED)))
  rows = stored['readings']
  new = [r for r in rows if r['record'].startswith(MINE)]
  old = [r for r in rows if not r['record'].startswith(MINE)]
  return new, old
 done = subprocess.run([sys.executable, CENSUS], capture_output=True, text=True)
 if done.returncode != 0 or '{' not in done.stdout:
  raise SystemExit('the census program failed, so the readings this window is '
                   'compared against are unknown:\n%s' % done.stderr[-800:])
 fresh = json.loads(done.stdout[done.stdout.index('{'):])
 # The builder counts the readings by machine only where it can read the
 # machine. On a host with no /proc/cpuinfo it writes those two counts as null
 # with the reason, which is said here in one line. The rows this window is
 # compared against carry the host of each reading from the record itself, so
 # they are rebuilt and compared on that host like any other.
 if fresh.get('hosts_in_the_headline_tier') is None:
  print('note: %s' % fresh['what_the_host_counts_mean'])
 if fresh['readings'] != stored['readings']:
  raise SystemExit('%s no longer matches the records it was built from, so a '
                   'tree without them would be checked against the wrong '
                   'readings' % os.path.basename(STORED))
 rows = fresh['readings']
 new = [r for r in rows if r['record'].startswith(MINE)]
 old = [r for r in rows if not r['record'].startswith(MINE)]
 return new, old


def spread(values):
 return max(values) - min(values)


def pearson(xs, ys):
 # A column against a row is the failure this project has hit before: the
 # pair broadcasts, a number near zero comes back, and nothing is raised. A
 # TypeError on a list subtraction would stop this particular copy by
 # accident, which is not the same as refusing on purpose, so the shape is
 # checked and named here. ValueError and not SystemExit, because the sweep
 # that probes this function catches Exception, and SystemExit derives from
 # BaseException: raising that killed the sweep instead of counting as the
 # refusal it is.
 for name, side in (('xs', xs), ('ys', ys)):
  for value in side:
   if isinstance(value, (list, tuple)) or getattr(value, 'shape', ()):
    raise ValueError('%s holds a sequence where a number belongs, so this '
                     'would correlate a column against a row and return '
                     'something near zero. Flatten it at the call site.'
                     % name)
 if len(xs) != len(ys):
  raise ValueError('pearson was given %d and %d values, which cannot pair'
                   % (len(xs), len(ys)))
 n = len(xs)
 if n < 3:
  return None
 mx, my = sum(xs) / n, sum(ys) / n
 top = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
 left = sum((x - mx) ** 2 for x in xs) ** 0.5
 right = sum((y - my) ** 2 for y in ys) ** 0.5
 return None if left == 0 or right == 0 else top / (left * right)


def expectations(runs, old_rows):
 """Each figure the note must carry, derived from the records."""
 wanted = {}
 at120 = {}
 for option, replicates in sorted(runs.items()):
  peaks = sorted(by[120]['peak_resident_gib'] for by in replicates.values())
  at120[option] = peaks
  # Each peak is required on its own rather than as one comma joined string,
  # because the note writes "8.099, 8.126 and 8.279" and a checker that demands
  # a particular punctuation is checking the prose and not the figures.
  for index, peak in enumerate(peaks):
   wanted['%s 120 s peak %d' % (option, index + 1)] = '%.3f' % peak
  wanted['%s spread at 120 s' % option] = '%.3f' % spread(peaks)
 if 'A0' in at120 and 'A1' in at120:
  savings = [a - b for a in at120['A0'] for b in at120['A1']]
  wanted['saving low'] = '%.2f' % min(savings)
  wanted['saving high'] = '%.2f' % max(savings)
  wanted['pairs'] = str(len(savings))
 # The short durations, which is prediction 5.
 worst = 0.0
 for replicate in sorted(set(runs.get('A0', {})) & set(runs.get('A1', {}))):
  for duration in (15, 30, 45, 60):
   gap = abs(runs['A0'][replicate][duration]['peak_resident_gib']
             - runs['A1'][replicate][duration]['peak_resident_gib'])
   worst = max(worst, gap)
 if worst:
  wanted['worst short difference'] = '%.3f' % worst
 # Prediction 7, pooled over this window and the readings before it.
 for option, replicates in sorted(runs.items()):
  xs = [by[120]['machine_before']['memory_available_gib']
        for by in replicates.values()]
  ys = [by[120]['peak_resident_gib'] for by in replicates.values()]
  for row in old_rows:
   if row['option'] == option:
    xs.append(row['memory_available_gib_before'])
    ys.append(row['peak_resident_gib'])
  r = pearson(xs, ys)
  if r is not None:
   wanted['%s peak against memory available' % option] = '%.2f' % r
 return wanted


def check(note, wanted):
 return ['%s: the records give %s and the note does not say it' % (name, text)
         for name, text in wanted.items() if text not in note]


def self_check(runs, old_rows):
 note = open(NOTE, encoding='utf-8').read()
 if check(note, expectations(runs, old_rows)):
  raise AssertionError('the note does not match its own records, so planting '
                       'below would prove nothing')
 planted = json.loads(json.dumps(runs))
 for option in planted:
  for replicate in planted[option]:
   planted[option][replicate]['120']['peak_resident_gib'] += 0.0123
 planted = {o: {r: {int(d): run for d, run in by.items()}
                for r, by in reps.items()} for o, reps in planted.items()}
 if not check(note, expectations(planted, old_rows)):
  raise AssertionError('the note was accepted against records whose 120 s '
                       'peaks all moved by 0.0123 GiB, so this checker cannot '
                       'fail and is not a check')
 print('self-check ok: the note is refused when every 120 s peak moves by '
       '0.0123 GiB, so a clean result below is a reading')


def main():
 runs = ladders()
 if not runs:
  raise SystemExit('this directory holds no ladder of the window, so there is '
                   'nothing to check and a clean result would mean nothing')
 new_rows, old_rows = census_rows()
 if len(new_rows) != sum(len(r) for r in runs.values()):
  print('  note: the census admits %d of this window\'s %d ladders as '
        'comparable, and the note has to say which and why'
        % (len(new_rows), sum(len(r) for r in runs.values())))
 # The control: one arm at one duration must compute the same vector every time.
 for option, replicates in sorted(runs.items()):
  for duration in sorted(next(iter(replicates.values()))):
   digests = {by[duration]['vector_sha256'] for by in replicates.values()}
   if len(digests) != 1:
    print('  %s at %s s produced %d different vectors over %d replicates, so '
          'those readings are not replicates of one condition'
          % (option, duration, len(digests), len(replicates)))
 self_check(runs, old_rows)
 missing = check(open(NOTE, encoding='utf-8').read(),
                 expectations(runs, old_rows))
 for line in missing:
  print('  ' + line)
 print('divergences: %d over %d figure(s) derived from %d ladder(s) of this '
       'window and %d earlier reading(s)'
       % (len(missing), len(expectations(runs, old_rows)),
          sum(len(r) for r in runs.values()), len(old_rows)))
 return 1 if missing else 0


if __name__ == '__main__':
 sys.exit(main())
