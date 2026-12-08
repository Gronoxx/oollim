# The test partition confirmation for A2 and A4, 4 December 2026

Amendment 3 line 45 asks the official test partition to evaluate every option
once, with the same equivalence tests, as confirmation, and says a test result
does not change the choice. A1 had been read on 4 December 2026. A2 and A4 had
not, because the tooling did not exist: neither is a store the baseline evaluation path
would read, since A2 is a block set per construct and A4 is one intermediate
layer per encoder while the evaluation path concatenates the blocks `FIXED` names.

Amendment 12 fixed the method before any figure of it existed. This is the
reading that method produced, and `test_reading.py` is the step.

## What was read

Two thousand training utterances fitted, 2,500 test utterances predicted, and no
recording in both partitions, which the step refuses rather than assumes. The
alpha of each construct came from the inner cross-validation over training rows
only: A0 took 10, 1 and 1 for accuracy, fluency and prosody, and A2 and A4 took
10 for all three. A4's layers were read out of
`results/equivalence-a2a4-2026-12-04/refit-A4.json` and not chosen again:
phoneticxeus 15/13/13, xeus 16/15/15, xlsr 16/11/18.

## The result, against the training partition

| option | cells not equivalent, test | of those, excluding zero | cells not equivalent, training | equivalent |
|---|---|---|---|---|
| A2 | 46 of 81, 6 overall and 40 by group | 27 | 56 of 81 | no |
| A4 | 44 of 81, 5 overall and 39 by group | 12 | 47 of 81 | no |

**The confirmation agrees with the training partition for both options.** Neither
is shown equivalent to A0, both fail overall cells and not only group cells, and
neither becomes eligible. The reading was spent as amendment 3 intends and it
changed nothing, which is the outcome a confirmation is supposed to have when the
development work was sound.

## Two things reported rather than rounded off

- **Both options fail fewer cells on the test partition than on the training
  partition**, 46 against 56 for A2 and 44 against 47 for A4. The direction is
  worth stating because it is the direction that would matter if it went far
  enough: a reading that showed either option equivalent here would have been a
  disagreement between partitions, which amendment 12 says in advance would be
  reported as such and would not make the option eligible. It did not go that
  far. A2 still fails six of the fifteen cells computed over everybody.
- **The count excluding zero falls much further for A4 than for A2**, 12 against
  27. That is the half of the failures where the interval also excludes no
  difference, so A4's remaining failures are more often cells where the data is
  simply too thin to show equivalence than cells where a difference is positively
  indicated. It does not change the verdict, which needs every cell to pass.

## What this reading is not

It is not a cost measurement, and nothing in it is a time or a memory figure. It
was run on configuration 1, four threads, under an 8 GiB ceiling, while another
measurement held the machine, which is why it could be run at all: a cost figure
could not have been.
