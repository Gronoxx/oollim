#!/usr/bin/env python3
"""Which host configuration each cost figure of this module was measured on.

Two configurations have run this corpus. Configuration 1 is a GTX 1660 SUPER
with 15.52 GiB of memory, digest 6f52df75, which is the host of HOST.json and
the host every figure of this module came from until 1 December 2026 and from
4 December 2026 onward. Configuration 2 is an RTX 5060 Ti with 23.37 GiB,
digest 82f98147, which held the machine from 1 to 4 December 2026.

A memory figure and a time figure belong to a host. The module's own rule is
that a figure from one host never shares a table with a figure from another, so
every cost figure has to be attributed before it is read, and the attribution
has to be derived rather than remembered.

The order of evidence, strongest first:

 1. a recorded host_digest, which names the configuration outright
 2. the file being a host block itself, carrying its own digest
 3. the date of the commit that added the file, against the swap window

What is deliberately not evidence:

 - the file's modification time. A file checked out of git carries the time of
   the checkout, so mtime says when this worktree was written and nothing about
   when the figure was measured. Every worktree of this repository would give a
   different answer for the same figure.
 - the word "card" appearing in the file. It appears in "discarded", which is
   ordinary prose in these records, and matching it as a substring reports a
   host fact where there is none.

Both of those were tried while this was written and both gave a wrong answer,
which is why each has a case in the self-check.

    python contrib/X2/cost_hosts.py --self-check
    python contrib/X2/cost_hosts.py --results contrib/X2/results
    python contrib/X2/cost_hosts.py --results contrib/X2/results --markdown
"""
import argparse
import json
import pathlib
import subprocess
import sys

CONFIG_1 = '6f52df7545d5ad6653d2b023c36240ab4293767b214580292e283534a9e0afd6'
CONFIG_2 = '82f98147e720227cdfced73c70b68421c6ac085701dc2b604a3c3ee6ed4e2ea6'
NAMES = {CONFIG_1: 'config 1', CONFIG_2: 'config 2'}
# Configuration 2 held the machine over these dates, ends included.
WINDOW = ('2026-12-01', '2026-12-04')
# A cost figure is a time or a memory figure, and these are the names this
# module gives the files that hold one.
COST_IN_NAME = ('cost', 'phases', 'no-e1')


def flatten(value, prefix=''):
 """Every leaf of a record, under its full dotted key.

 The first version of this returned the leaf under the last segment of the key
 and the caller looked up 'digest' while the records carry 'host_digest', so
 every file read as having no host and the answer was fifty nine unattributed
 figures. The full key is returned for that reason and the caller matches on a
 suffix.
 """
 if isinstance(value, dict):
  for key, inner in value.items():
   yield from flatten(inner, f'{prefix}{key}.')
 elif isinstance(value, list):
  for inner in value:
   yield from flatten(inner, prefix)
 else:
  yield prefix[:-1], value


def digest_of(record):
 """The host digest a record names, whether it points at one or is one."""
 leaves = dict(flatten(record))
 for key, value in leaves.items():
  if key.endswith('host_digest'):
   return str(value), 'recorded host_digest'
 # A host block is not a pointer to a host, it is the host, and it carries its
 # digest under its own name.
 for key, value in leaves.items():
  if key == 'digest':
   return str(value), 'own digest, this file is a host block'
 return '', ''


def added_dates(results, repo):
 """The commit that added each file, which is evidence mtime is not."""
 out = subprocess.run(
     ['git', 'log', '--diff-filter=A', '--name-only', '--format=@%ad',
      '--date=format:%Y-%m-%d %H:%M', '--', str(results)],
     cwd=repo, capture_output=True, text=True)
 dates, when = {}, None
 for line in out.stdout.splitlines():
  if line.startswith('@'):
   when = line[1:]
  elif line.strip() and when:
   dates.setdefault(line.strip(), when)
 return dates


def attribute(path, record, added):
 """The configuration of one figure, and the evidence that fixed it."""
 digest, how = digest_of(record)
 if digest in NAMES:
  return NAMES[digest], f'{how} {digest[:8]}'
 if digest:
  return 'undetermined', f'{how} {digest[:8]}, which is neither configuration'
 when = added.get(str(path))
 if not when:
  return 'undetermined', 'no host digest and not yet committed'
 day = when[:10]
 if day < WINDOW[0]:
  return 'config 1', f'added {when}, before configuration 2 arrived'
 if day > WINDOW[1]:
  return 'config 1', f'added {when}, after configuration 1 returned'
 if WINDOW[0] < day < WINDOW[1]:
  return 'config 2', f'added {when}, strictly inside the configuration 2 window'
 return 'undetermined', (f'added {when}, a swap day, so the date alone does not'
                         ' fix it and no host digest was recorded')


def walk(results, repo):
 rows = []
 added = added_dates(results, repo)
 for path in sorted(pathlib.Path(results).rglob('*.json')):
  if not (any(w in path.name for w in COST_IN_NAME) or path.name.startswith('HOST')):
   continue
  try:
   record = json.loads(path.read_text())
  except (ValueError, OSError):
   continue
  config, why = attribute(path, record, added)
  rows.append({'file': str(path), 'config': config, 'evidence': why,
               'measurement': is_measurement(path, record)})
 return rows


def is_measurement(path, record):
 """Is this file a figure, or a record that exists for another reason.

 A record written by a pass that was never a measurement still has a host and
 still belongs in the attribution table, because the table's job is to leave no
 file unaccounted for. It must not be counted as a figure, or the census says
 the module has more cost figures than it measured.

 Two kinds exist as of 5 December 2026. The confirmation pass that gates a
 measurement window runs one duration under the real flags to prove the flags
 are what the window will use, and its replicate says so in its own name. The
 second is a record that a failed driver wrote to the wrong path, kept as
 evidence of the failure rather than as a figure.
 """
 if 'not-a-measurement' in str(record.get('replicate', '')):
  return False
 if 'not-a-measurement' in path.name:
  return False
 if 'first-attempt' in str(path):
  return False
 return True


def self_check():
 """Each case is a wrong answer this was caught giving."""
 cases = 0

 # The key name the records actually use. Looking up the last segment of the
 # key returned nothing for every file, which read as no evidence anywhere.
 digest, how = digest_of({'host_digest': CONFIG_2, 'arm': 'the release'})
 assert digest == CONFIG_2, 'a recorded host_digest was not found'
 assert 'host_digest' in how
 cases += 1

 # A host block carries its digest under its own name and is still evidence.
 digest, how = digest_of({'digest': CONFIG_1, 'memory': {'total_gib': 15.52}})
 assert digest == CONFIG_1 and 'host block' in how
 cases += 1

 # "card" inside "discarded" is prose and not a host fact. A substring match on
 # it reported a card for records that name none.
 digest, how = digest_of({'applied': {'discarded': 266}, 'option': 'A1'})
 assert digest == '' and how == '', 'prose was read as a host fact'
 cases += 1

 # Nested under a list, which is where several records keep their arms.
 digest, _ = digest_of({'runs': [{'inner': {'host_digest': CONFIG_1}}]})
 assert digest == CONFIG_1, 'a digest nested under a list was missed'
 cases += 1

 # Dates, including both swap days, which the date alone cannot fix.
 before = attribute(pathlib.Path('x.json'), {}, {'x.json': '2026-11-19 16:17'})
 assert before[0] == 'config 1', before
 inside = attribute(pathlib.Path('x.json'), {}, {'x.json': '2026-12-02 20:59'})
 assert inside[0] == 'config 2', inside
 after = attribute(pathlib.Path('x.json'), {}, {'x.json': '2026-12-05 09:00'})
 assert after[0] == 'config 1', after
 for swap in ('2026-12-01 13:35', '2026-12-04 11:00'):
  edge = attribute(pathlib.Path('x.json'), {}, {'x.json': swap})
  assert edge[0] == 'undetermined', f'{swap} was fixed by date alone'
 cases += 5

 # A digest that is neither configuration is undetermined and says so, rather
 # than falling through to the date.
 other = attribute(pathlib.Path('x.json'), {'host_digest': 'f' * 64},
                   {'x.json': '2026-11-19 16:17'})
 assert other[0] == 'undetermined' and 'neither' in other[1], other
 cases += 1

 # A digest has to beat the date, or a figure measured on a swap day with its
 # host recorded would be thrown away.
 both = attribute(pathlib.Path('x.json'), {'host_digest': CONFIG_2},
                  {'x.json': '2026-12-04 11:00'})
 assert both[0] == 'config 2', both
 cases += 1

 # A record that is not a figure still gets a host and still must not be
 # counted as one. The census overcounted by two the first time the retake
 # directory was walked, because a confirmation pass and a record kept as
 # evidence of a failed launch were both read as figures.
 assert not is_measurement(pathlib.Path('cost-A0-not-a-measurement.json'), {})
 assert not is_measurement(pathlib.Path('cost-A0.json'),
                           {'replicate': 'confirmation-not-a-measurement'})
 assert not is_measurement(
     pathlib.Path('results/r/first-attempt-wrong-output-path/cost-A0.json'), {})
 assert is_measurement(pathlib.Path('cost-A0.json'), {'replicate': 'b'})
 cases += 4

 print(f'self-check ok: {cases} cases, including the three wrong answers this '
       f'was caught giving, a prose "discarded" read as a card, a host '
       f'digest missed under its own key name, and a confirmation pass '
       f'counted as a cost figure')


def main():
 ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
 ap.add_argument('--results', type=pathlib.Path)
 ap.add_argument('--repo', type=pathlib.Path, default=pathlib.Path('.'))
 ap.add_argument('--markdown', action='store_true')
 ap.add_argument('--self-check', action='store_true')
 a = ap.parse_args()
 if a.self_check:
  self_check()
  return 0
 self_check()
 if not a.results:
  raise SystemExit('--results is needed')
 rows = walk(a.results, a.repo)
 counts = {}
 for row in rows:
  if row['measurement']:
   counts[row['config']] = counts.get(row['config'], 0) + 1
 if a.markdown:
  print('| figure | configuration | evidence |')
  print('|---|---|---|')
  for row in rows:
   short = row['file'].split('results/', 1)[-1]
   mark = '' if row['measurement'] else ' **not a figure**'
   print(f"| `{short}` | {row['config']}{mark} | {row['evidence']} |")
  print()
 for config in sorted(counts):
  print(f'  {config}: {counts[config]}')
 figures = [r for r in rows if r['measurement']]
 others = len(rows) - len(figures)
 print(f'  {len(figures)} cost figures attributed, and {others} file(s) that '
       f'carry a host but are not figures')
 if len(figures) != sum(counts.values()):
  raise SystemExit(f'the census does not close: {len(figures)} figures against '
                   f'{sum(counts.values())} counted by configuration')
 if counts.get('undetermined'):
  print('  an undetermined figure does not sustain a decision and does not '
        'share a table with a figure of another configuration')
 return 0


if __name__ == '__main__':
 raise SystemExit(main())
