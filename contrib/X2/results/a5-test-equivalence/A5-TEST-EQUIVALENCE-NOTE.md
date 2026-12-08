# A5 on the test partition, equivalence by group and construct

Twenty cells: two windows, ten seconds and five, by two arms, the scores read
from the released model and the scores read after a refit, by the five score
definitions of the module. Each cell is amendment 3 applied to the test
partition: equivalent only when every measure passes in every group and every
construct, an intersection of tests, so no multiplicity adjustment applies.
Confidence 0.9, two thousand resamples, seed 42, 2500 recordings.

The predictions are the ones already committed under `a5-test-reading`, so
nothing was extracted again for this table.

## The result

| window | arm | spearman | damae | historical grid damae | banded 3 ratio spearman | banded 3 ratio accuracy mae |
|---|---|---|---|---|---|---|
| 10 s | released | equivalent | equivalent | equivalent | equivalent | equivalent |
| 10 s | refit | equivalent | equivalent | equivalent | equivalent | equivalent |
| 5 s | released | no | no | no | no | no |
| 5 s | refit | no | no | no | no | no |

Ten of ten for the ten second window, zero of ten for the five second window.

## What makes the five second window fail

The failures are listed per cell in `failures`. They are not one group or one
construct: with the released scores the five second window fails on pearson in
almost every group of every construct, and on fluency and prosody it also fails
on spearman, the signed error and the standardized mean difference. After the
refit the list is shorter, nineteen to twenty seven entries instead of forty
three, and it still covers all three constructs. A margin that is not shown is
reported as not shown, and a margin whose interval excludes zero is reported
with that said, so the two reasons stay separate in the file.

## Against the cross-validation on the training partition

The pre-registered rule decides on the training partition and this reading of
the test partition is confirmation, not the decision. The two do not agree on
the 10 s window and the difference belongs in writing.

On the 2,000 training utterances, source `A5-EQUIVALENCE-NOTE.md` and
`a5-equivalence/`, the 20 s window passed every cell, the 10 s window failed two
and the 5 s window failed 42. The two failures of the 10 s window were the
Pearson correlation for male speakers, in accuracy and in prosody. Here the 10 s
window passes all ten cells and the 5 s window fails all ten.

The two counts are not in the same unit and cannot be subtracted. A cell of the
training table is one measure in one group of one construct. A cell of the table
above is one score definition in one arm, and each of those is already an
intersection over every measure, group and construct, so a single failing group
turns a whole cell to no. That is why the 5 s window shows 42 there and 10 here:
the same kind of failure, counted at two grains.

What is left after that accounting is a real difference, not an artefact of
counting: the two cells the 10 s window failed on the training partition have no
counterpart here, because the arm that carries them passes on the test
partition. The two readings are also not the same measurement. The training one
is cross-validated over folds against a baseline from the same folds, and this
one is the official test partition read once under amendment 7, with the
released heads and with a refit on the training manifest. No conclusion about
the default lower-cost profile follows from either, and none is drawn.

## What this says and what it does not

It says the ten second window can be read as the release on the test partition
under the rule the protocol fixed, by group and by construct, with and without a
refit. It does not say the five second window is worse by any amount that
matters to a user, only that it is not inside the margin. The sizes of the loss
are in `A5-TEST-READING-NOTE.md`, which measured 0.024 and 0.022 on fluency and
prosody without the refit.
