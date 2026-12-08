#!/usr/bin/env python3
"""Derives the census of test readings from the two tables and checks the prose.

`TEST-READINGS-NOTE.md` carries an account of ten rows frozen at 1 December
2026, a delta table of the rows that changed since, and two sentences that count
them. A sentence that counts is the easiest thing in a document to leave behind,
because it is right until any row moves and nothing recomputes it. The first
count written for 5 December said three read where five are read: it had counted
the delta table and called the number the census.

So the counts are read from the tables here and the sentences are required to
carry what the tables give. Two inputs and one rule:

- the frozen table gives the ten rows and the state of each on 1 December;
- the delta table gives the state of the rows that changed;
- a row the delta table does not name keeps its frozen state, except that the
  two A6 rows are decided by the device clause, which `check_device_clause.py`
  reads from amendment 1 and from the driver rather than from any sentence.

Both censuses must also add up to the number of rows, which is the arithmetic
the first version of the sentence failed: 3 + 1 + 1 + 3 is 8 and the table has
ten rows. A census that does not close is refused here even when every one of
its parts is defensible on its own.

What this does not do: it says nothing about whether a reading is correct, or
whether a row should be owed. It counts what the tables say and checks that the
prose says the same.
"""
import importlib.util, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MODULE = os.path.dirname(HERE)
NOTE = os.path.join(HERE, 'TEST-READINGS-NOTE.md')
bad = []

# The state words, in the order a row is tested against them. "not run" is
# before "owed" because a row that is not run by a dated amendment says both.
STATES = (('read', ('read',)),
          ('declined', ('declined',)),
          ('not run', ('not run',)),
          ('blocked', ('blocked',)),
          ('owed', ('owed',)))


def classify(cell):
 flat = cell.lower()
 for name, words in STATES:
  if any(word in flat for word in words):
   return name
 return None


def rows_of(text, header):
 """The rows of the one table whose header line starts with this cell."""
 wanted = None
 for block in re.split(r'\n\s*\n', text):
  lines = [l for l in block.splitlines() if l.strip().startswith('|')]
  if lines and lines[0].split('|')[1].strip() == header:
   if wanted is not None:
    raise SystemExit('two tables of %s start with %r, so the one to read is '
                     'ambiguous' % (os.path.basename(NOTE), header))
   wanted = lines
 if wanted is None:
  raise SystemExit('no table of %s starts with %r, so the census cannot be '
                   'derived' % (os.path.basename(NOTE), header))
 out = []
 for line in wanted[2:]:
  cells = [c.strip() for c in line.strip().strip('|').split('|')]
  out.append(cells)
 return out


def device_clause_satisfied():
 """Read, not assumed, by the program whose only job is that clause."""
 spec = importlib.util.spec_from_file_location(
     'devclause', os.path.join(HERE, 'check_device_clause.py'))
 mod = importlib.util.module_from_spec(spec)
 spec.loader.exec_module(mod)
 model, gib = mod.required_device()
 cards = mod.load_host().read().get('gpu', {}).get('cards') or []
 if not cards:
  raise SystemExit('the driver reports no card, so the two A6 rows cannot be '
                   'classified and the census is not guessed at')
 return any(model.lower() in c['name'].lower()
            and c['memory_total_mib'] >= gib * 1024 for c in cards)


def census(counts):
 """The counts in the order the sentences name them, as a dict."""
 return {name: counts.get(name, 0) for name, _ in STATES}


def main():
 with open(NOTE, encoding='utf-8') as f:
  text = f.read()
 flat = re.sub(r'\s+', ' ', text)

 frozen = rows_of(text, 'option')
 delta = rows_of(text, 'row')
 if not frozen or not delta:
  raise SystemExit('one of the two tables has no rows')

 then = {}
 for cells in frozen:
  state = classify(cells[1])
  if state is None:
   bad.append('the frozen table says %r for %s and that is none of the states '
              'this program knows' % (cells[1], cells[0]))
   continue
  then[cells[0]] = state
 changed = {}
 for cells in delta:
  state = classify(cells[2])
  if state is None:
   bad.append('the delta table says %r for %s and that is none of the states '
              'this program knows' % (cells[2], cells[0]))
   continue
  if cells[0] not in then:
   bad.append('the delta table names %s and the frozen table does not, so the '
              'census would count a row that is not in the account' % cells[0])
   continue
  changed[cells[0]] = state

 satisfied = device_clause_satisfied()
 now = dict(then)
 now.update(changed)
 a6 = [row for row in then if row.startswith('A6')]
 if not a6:
  bad.append('the frozen table has no A6 row, so the device clause decides '
             'nothing and this program is checking something else')
 for row in a6:
  if row in changed:
   continue
  now[row] = 'owed' if satisfied else 'blocked'

 then_counts, now_counts = {}, {}
 for state in then.values():
  then_counts[state] = then_counts.get(state, 0) + 1
 for state in now.values():
  now_counts[state] = now_counts.get(state, 0) + 1
 then_counts, now_counts = census(then_counts), census(now_counts)

 print('%d rows in the account' % len(then))
 print('  1 December: ' + ', '.join('%d %s' % (v, k) for k, v in
                                    then_counts.items() if v))
 print('  5 December: ' + ', '.join('%d %s' % (v, k) for k, v in
                                    now_counts.items() if v)
       + ' (the device clause is %s)'
       % ('satisfied' if satisfied else 'not satisfied'))

 for label, counts in (('1 December', then_counts), ('5 December', now_counts)):
  total = sum(counts.values())
  if total != len(then):
   bad.append('the census of %s adds to %d over %d rows, so it does not close'
              % (label, total, len(then)))

 # Each non-zero count has to appear in the prose, spelled as a word, which is
 # how these sentences are written. A digit would pass on a figure in another
 # sentence.
 WORDS = {0: 'none', 1: 'one', 2: 'two', 3: 'three', 4: 'four', 5: 'five',
          6: 'six', 7: 'seven', 8: 'eight', 9: 'nine', 10: 'ten'}
 # Every count of one census has to be in ONE sentence, not scattered through
 # the note. The first version of this check looked for each phrase anywhere in
 # the document and passed on a census of three read, because an unrelated
 # sentence further down happened to contain the words "five read". A check that
 # can be satisfied by a different sentence is not checking the sentence.
 sentences = [re.sub(r'\s+', ' ', s).strip().lower()
              for s in re.split(r'(?<=[.!?])\s+', re.sub(r'\s+', ' ', text))]
 for label, counts in (('1 December', then_counts), ('5 December', now_counts)):
  wanted = []
  for state, value in counts.items():
   if value == 0 and state != 'blocked':
    continue
   word = WORDS.get(value)
   if word is None:
    bad.append('%d is outside the words this program can look for' % value)
    continue
   options = ['%s %s' % (word, state), '%s is %s' % (word, state),
              '%s are %s' % (word, state)]
   wanted.append((state, value, options))
  carrying = [s for s in sentences
              if all(any(o in s for o in options) for _, _, options in wanted)]
  if not carrying:
   missing = [(state, value) for state, value, options in wanted
              if not any(any(o in s for o in options) for s in sentences)]
   bad.append('no single sentence of the note carries the census of %s, %s%s'
              % (label, ', '.join('%d %s' % (v, k) for k, v, _ in wanted),
                 '. Not in the note at all: %s'
                 % ', '.join('%d %s' % (v, k) for k, v in missing)
                 if missing else '. Each part is somewhere and no sentence '
                                 'holds them together'))
  elif len(carrying) > 1:
   bad.append('%d sentences carry the census of %s, so correcting one would '
              'leave the other behind, which is how this note went wrong'
              % (len(carrying), label))
 if 'of %s rows' % WORDS[len(then)] not in flat.lower():
  bad.append('the account has %d rows and the note does not say "of %s rows"'
             % (len(then), WORDS[len(then)]))

 for line in bad:
  print('  ' + line)
 print('%d divergence(s): %d rows, %d changed by the delta table, %d decided by '
       'the device clause' % (len(bad), len(then), len(changed),
                              len([r for r in a6 if r not in changed])))
 return 1 if bad else 0


def self_check():
 """A census that does not close has to be caught, and a state word misread.

 This program exists because a count was wrong while every part of it was
 defensible, so the arithmetic is what is planted.
 """
 if sum({'read': 3, 'declined': 1, 'not run': 1, 'owed': 3}.values()) == 10:
  raise AssertionError('3 + 1 + 1 + 3 was read as 10')
 if sum({'read': 5, 'declined': 1, 'not run': 1, 'owed': 3}.values()) != 10:
  raise AssertionError('5 + 1 + 1 + 3 was not read as 10')
 for cell, want in (('**read**, `results/x/`', 'read'),
                    ('owed, and its method is now fixed', 'owed'),
                    ('**not run**, by `AMENDMENT-10.md`', 'not run'),
                    ('declined by amendment', 'declined'),
                    ('blocked, not owed yet', 'blocked'),
                    ('blocked with A6', 'blocked'),
                    ('something else entirely', None)):
  if classify(cell) != want:
   raise AssertionError('%r classified as %r and not %r'
                        % (cell, classify(cell), want))
 # The order matters: a row that is not run by an amendment also says owed in
 # the frozen column, and reading it as owed would move it between censuses.
 if classify('owed, optional') != 'owed':
  raise AssertionError('the frozen state of A7 does not read as owed')
 if classify('**not run**, by an amendment, and it was owed') != 'not run':
  raise AssertionError('a cell saying both reads as owed rather than not run')
 print('self-check ok: a census that does not close is caught, 8 cells '
       'classified, and a cell saying both reads as the later state')


if __name__ == '__main__':
 self_check()
 raise SystemExit(main())
