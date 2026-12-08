# The corpus reading amendment 3 owed for A1, and why its verdict is arithmetic

Measured on 1 December 2026. This closes the first of the two readings amendment
3 asks of A1: the equivalence test by group over the cross-validated predictions
of the training utterances. The single reading of the official test partition is
the other, and it is not taken here.

## The pass, and the check that makes it usable

`contrib/X2/extract_option.py` with A1 over the 2,500 recordings of the X4
training store, four threads, on the persistent path with the asset checksum
paid once per process. Two hours thirty-six minutes fifty seconds, zero
failures, and `extract-A1.json` holds the receipt.

The figure to read first is not the duration. The pass checked itself against
the X4 store every fiftieth recording, on `xlsr`, the one block A1 does not
touch, and **all 51 readings are exactly 0.0**. The fifty-first is the last
recording of the pass, so the periodic check is closed at the end as well as
sampled through the middle. A single non-zero reading would have stopped the
pass at that recording, bitwise and not within a tolerance.

Two counts of the receipt bear on a defect this module corrected on 18 November.
A1 reports 38 attention instances patched, 95,000 already patched and **zero
refused**, over four models walked. The 38 are the attention blocks of the two
encoder builds the persistent path made. The 95,000 are the persistent path
asking every instance, on every recording, whether it was already changed, which
is the form that replaced a set of `id(module)` whose addresses could be reused.
Zero refusals over 95,038 questions is what says the patch reached everything it
names.

The persistent path avoided 4,998 of 5,000 encoder builds and held 5.47 GiB of
weights. That is the difference between the 2 h 37 min this took and the 5.9 h
the per-call path would have cost.

The features are not committed, at 132.9 MB. `FEATURES-NOT-COMMITTED.txt` holds
their digest and how to reproduce them, and the predictions the equivalence test
rests on **are** committed, so the test can be rerun without them.

## The refit

`refit.py` with A0 and A1, the A1 side from the option store, matched to the
manifest by recording identifier and not by position, which that runner refuses
to do otherwise. 2,500 recordings matched, all four blocks present.

| option | accuracy | fluency | prosody |
|---|---|---|---|
| A0 | 0.6821 | 0.7728 | 0.7658 |
| A1 | 0.6821 | 0.7728 | 0.7658 |

Equal to four decimals in all three constructs. The predictions behind them
differ by at most **9.537e-07** and on average by 1.0e-07 to 1.5e-07 per
construct.

## The verdict, and why it is arithmetic rather than an outcome

**A1 is shown to be equivalent. Zero of the 66 cells fail.** It is the first
option of this module to pass that test, and the sentence that matters is the
next one.

The test could not have failed. The margins amendment 3 fixes are 0.01 for a
correlation, 0.08 for MAE, 0.04 for the signed error and the group coefficient,
and 0.05 for the standardized difference. The predictions differ by at most
9.537e-07. In the tightest of the 60 per-group cells the difference is 2.300e-08
of a margin of 0.01, which is **0.00023 per cent of it**, a headroom of about
434,000 times. The five tightest cells are all Pearson correlations and all sit
between 4.5e-09 and 2.3e-08.

So this reading confirms A1 and measures nothing about it. For an option that
perturbs a prediction in the seventh decimal, an equivalence test with margins
in the second cannot come out any other way. What was informative for A1 is
elsewhere: the Spearman half of the acceptance rule, which came out exactly zero
on the development utterances with the headroom counted in
`../dev500/DEV500-NOTE.md`, and the 51 bitwise readings above.

**That the test is not vacuous in general is settled by the same day's other
runs.** A2 fails 48 of the 66 cells and A4 fails 40, with 15 and 9 of those
excluding zero, in `../refit-a0-a2-a4/`. The instrument discriminates. It simply
has nothing to discriminate here.

## What A1 now has, and what it still owes

It has both halves of the acceptance rule on the development utterances, the cost
figures with and without the memory hook, the equivalence test by group on the
training predictions, and a corpus pass whose agreement with the X4 store was
checked 51 times.

It owes the single reading of the official test partition, which
`../TEST-READINGS-NOTE.md` records as owed and which is not taken here. Nothing
in this note is from that partition.

## Conditions

Four threads for the extraction, as the store requires: the thread count changed
the arithmetic of this path on this host today, which
`../store-probe-3t-2026-12-01/` measures, so it is a condition of the result and
not a preference. The refit ran under a ceiling of 11 GiB with swap denied
beside a pass of another module, peak 0.912 GiB, twenty-two minutes. The
equivalence ran in ninety seconds. The host block of this machine is
`../HOST-2026-12-01.json` and no figure here is a time comparable with one from
the other host.

## Figures derived here

Added at 12:46 on 5 December 2026, because the checker that reads the figures of each note against the records beside it asks
that a figure no record carries be named with its derivation. All of these come
from `equivalence-A1.json`, whose 60 cells each carry a `difference`, a
`margin`, a `low` and a `high`, and whose `margins` block gives 0.01 for pearson
and spearman, 0.08 for mae, 0.04 for signed_error and csd, and 0.05 for smd. The
quantity this note calls the difference of a cell is the `difference` field, and
tightest means the largest `difference` as a share of that cell's own `margin`:

- 2.300e-08: the largest such share is fluency, age under 18, pearson, whose
  difference is 2.2997e-08 against a margin of 0.01
- 0.00023 per cent: that share, 2.300e-06, as a percentage
- about 434,000 times: its reciprocal, 434,846
- between 4.5e-09 and 2.3e-08: the five tightest by that share span 4.4966e-09
  to 2.2997e-08, and all five are pearson cells
- 1.0e-07 to 1.5e-07: the per-construct mean absolute difference of the
  predictions, rounded to two significant figures
- 9.537e-07: the largest difference over the predictions, which
  `../equivalence-a1-2026-12-04/a1-close.log` records for the same pass

A caution for whoever reads this next, because it cost twenty minutes today.
Computing the same figures from the `high` field instead of `difference`, with
margins written from memory rather than read from the record's own `margins`
block, gives 3.412e-08, 0.00034 per cent and 293,000 times, and makes one of the
five tightest cells a spearman. Every one of those numbers is wrong and none of
them looks it. The field and the margins are named above for that reason.
