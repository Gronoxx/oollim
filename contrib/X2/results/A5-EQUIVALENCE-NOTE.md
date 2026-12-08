# The equivalence test of amendment 3 for the fixed-window option

Measured on 13 November 2026, on the 2,000 training utterances, against the
baseline produced by the same code and the same folds. Two one-sided tests at
alpha = .05 read off the 90 per cent interval of the paired difference, with
2000 draws and seed 42. The margins are the ones amendment 3
fixes and `metrics.py` holds.

An option is equivalent only when every measure passes in every group and
construct. An interval that crosses a margin is reported as not shown, never
as harm, unless it also excludes zero.

## The three windows

| window | verdict | cells not equivalent | which measures |
|---|---|---|---|
| 20 s | equivalent | 0 | none |
| 10 s | not shown to be equivalent | 2 | pearson 2 |
| 5 s | not shown to be equivalent | 42 | csd 4, pearson 12, signed_error 8, smd 6, spearman 12 |

## What the test separates, and why the amendment exists

The 10 s window differs from the baseline by between -0.0004 and -0.0006 in
correlation over the whole set, which is well inside the margin, and it still
fails two cells: the Pearson correlation for male speakers in accuracy and in
prosody. That is the case amendment 3 was written for. A correlation over
everybody can hold while one group moves, and a correlation alone cannot show
it.

The 5 s window fails 42 cells across every measure the test carries, which is
consistent with its one agreement cell over the margin on the whole set.

The 20 s window passes every cell, and the section below counts how little of
the option that verdict exercises.

## How much of the option each window exercises

The test above is only as informative as the number of recordings the option
actually changes, and that number is not the same across the windows. A
recording no longer than the window gives one window, so the option reproduces
the release for it bit for bit, which the inheritance proof of each pass checks
on twenty of them and found at 0.0.

Recordings longer than the window, which are the only ones the option changes:

| window | of the 2,000 training utterances | of the 500 development utterances | of the 2,500 test utterances |
|---|---|---|---|
| 20 s | 1, or 0.05 per cent | 0 | 0 |
| 10 s | 35, or 1.75 per cent | 31, or 6.20 per cent | 12, or 0.48 per cent |
| 5 s | 308, or 15.40 per cent | 140, or 28.00 per cent | 371, or 14.84 per cent |

So the verdict for the 20 s window rests on one recording of the two thousand
the test was computed on. It says that the window changes almost nothing on this
corpus, and it says almost nothing about what the window does to a recording
longer than 20 s, because the corpus holds one such recording in training and
none in the test partition. A reading of "equivalent in every cell" that takes
it as a property of the window rather than of the corpus takes more than the
figures carry.

The 10 s window fails two cells on 35 differing recordings, and the 5 s window
fails 42 on 308. Only the 5 s window exercises the option on a substantial part
of the corpus.

## What this does not say

No default lower-cost profile follows from this file. The rule that chooses one
takes the worst group of each option and also weighs cost, and the cost side is
in another file with questions of unit that are not settled here.

A window that is not shown to be equivalent is not shown to be harmful. Of the
42 cells the 5 s window fails, the ones that also exclude zero are listed
in its own file, and the others cross a margin without excluding zero.
