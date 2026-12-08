"""Does every "every n" condition in these runners fire as often as it claims?

One of them did not. `extract_option.py` checked a pass against a reference
store with `i % every == 1`, and with every equal to one the remainder of i by
one is always zero and never one, so a run told to check every recording checked
exactly one, the last, and I reported it as twenty.

This reads the conditions out of the source with the parser and evaluates them,
rather than testing a copy of the logic written here, because a copy can be
right while the source is wrong and that is the whole failure this exists to
catch.

Two properties are required of every such condition, and neither depends on
knowing whether the condition drives a check or a progress line:

 - at every equal to one it fires on every item, since "every one" means every
   one in both readings;
 - it fires at least once for any period, including one larger than the number
   of items, which the trailing `or i == total` clause is there to guarantee.
"""
import argparse
import ast
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
RUNNERS = ('extract_option.py', 'pass_by_encoder.py', 'window_run.py',
           'cost_run.py', 'phase_run.py')
PERIODS = (1, 2, 25, 200, 10_000)
ITEMS = 50


def conditions_in(path):
 """Every `if` test that takes a remainder, with whether its period is a variable.

 The distinction matters. A condition whose period is a name or an attribute
 carries a promise to whoever passes the period, and that promise is what was
 broken. A condition whose period is a literal, like a progress line every
 twenty-fifth item, promises nothing to a caller and cannot be asked to honour a
 period of one, since there is no period to pass. The first version of this file
 did ask that and stopped on a progress line that was perfectly correct.
 """
 tree = ast.parse(path.read_text())
 found = []
 for node in ast.walk(tree):
  if not isinstance(node, ast.If):
   continue
  remainders = [inner for inner in ast.walk(node.test)
                if isinstance(inner, ast.BinOp) and isinstance(inner.op, ast.Mod)]
  if not remainders:
   continue
  configurable = any(isinstance(one.right, (ast.Name, ast.Attribute))
                     for one in remainders)
  found.append({'line': node.lineno,
                'source': ast.unparse(node.test),
                'periods': [ast.unparse(one.right) for one in remainders],
                'configurable': configurable,
                'code': compile(ast.Expression(node.test), str(path), 'eval')})
 return found


def names_in(expression):
 return {node.id for node in ast.walk(ast.parse(expression, mode='eval'))
         if isinstance(node, ast.Name)}


class Anything:
 """A gate value that is not None, is true, and survives being indexed.

 A condition can gate on more than a name's existence. One of them reads
 `reference is not None and reference['blocks'] and ...`, and a bare object
 raised TypeError on the subscript, so the check died on a condition it was
 meant to examine. Indexing this returns itself, so any depth of gate resolves
 to something true and the arithmetic is what remains under test.
 """

 def __getitem__(self, key):
  return self

 def __getattr__(self, name):
  return self

 def __bool__(self):
  return True


class Present(dict):
 """Any name the condition gates on, other than the ones supplied, is present.

 A condition like `reference is not None and (i - 1) % every == 0` has a gate
 and an arithmetic. The gate is not what is being tested, so an unknown name
 resolves to an object that is not None and is true, and what remains under test
 is the period arithmetic. A gate resolved to false would make every count zero
 and the check would pass on a condition that never fires.
 """

 def __missing__(self, name):
  return Anything()


def fires(condition, period, items):
 """How many of `items` the condition fires on, with this period."""

 class Args:
  reference_every = period

 count = 0
 for index in range(1, items + 1):
  # len must be supplied, not left missing: a mapping with __missing__ is
  # consulted before the builtins, so len(rows) resolved to the sentinel and
  # was called.
  environment = Present({'i': index, 'every': period, 'rows': range(items),
                         'a': Args(), 'len': len})
  if eval(condition['code'], {'__builtins__': {'len': len}}, environment):
   count += 1
 return count


def main():
 ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
 ap.add_argument('--directory', type=Path, default=HERE)
 a = ap.parse_args()

 checked = 0
 for name in RUNNERS:
  path = a.directory / name
  if not path.exists():
   continue
  for condition in conditions_in(path):
   needed = names_in(condition['source'])
   if not ({'i'} <= needed):
    continue
   checked += 1
   counts = {}
   for period in PERIODS:
    counts[period] = fires(condition, period, ITEMS)
   kind = ('period from ' + ', '.join(condition['periods'])
           if condition['configurable'] else 'fixed period')
   print(f"{name}:{condition['line']}  [{kind}]  {condition['source']}")
   print(f"    of {ITEMS} items: " + ', '.join(
       f'every {p} fires {c}' for p, c in counts.items()))
   if condition['configurable'] and counts[1] != ITEMS:
    raise ValueError(
        f"{name} line {condition['line']}: the period comes from "
        f"{', '.join(condition['periods'])} and with a period of one this fires "
        f"{counts[1]} times out of {ITEMS}. Every one means every one, and a "
        f"condition that fires less is the defect this file exists for: "
        f"{condition['source']}")
   if not condition['configurable']:
    # Its period is fixed, so what can be asked of it is that it is consistent
    # with that literal rather than with a period nobody can pass.
    import math
    literal = int(condition['periods'][0])
    most = ITEMS // literal + 1
    if not 1 <= counts[1] <= most:
     raise ValueError(
         f"{name} line {condition['line']}: a fixed period of {literal} over "
         f"{ITEMS} items should fire between 1 and {most} times and fires "
         f"{counts[1]}: {condition['source']}")
   if counts[10_000] < 1:
    raise ValueError(
        f"{name} line {condition['line']}: with a period larger than the number "
        f"of items this never fires, so a short run would be checked not at all: "
        f"{condition['source']}")
 if not checked:
  raise ValueError(f'no condition taking a remainder was found in {RUNNERS} '
                   f'under {a.directory}, so this check examined nothing. Either '
                   f'the runners moved or the parser is not finding them.')
 print(f'\n{checked} conditions examined. Those whose period is configurable '
       f'fire on every item at a period of one, those whose period is a literal '
       f'are consistent with it, and all fire at least once at a period above '
       f'the count.')


if __name__ == '__main__':
 main()
