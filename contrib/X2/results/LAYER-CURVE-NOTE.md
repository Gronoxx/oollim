# Reading the layer curve by group

What is in `layer_curve_by_group.json`: XEUS alone, cut after each of its 19
blocks, on cross-validated predictions of the 2,000 training utterances, with
every measure of amendment 3 in each speaker group and a paired speaker
bootstrap of 2,000 draws inside each group. It is descriptive. It chooses
nothing, and the choice of a single layer belongs to option A4.

## The premise of amendment 3 holds on the first option measured

At the last block, against the release block set, for accuracy:

| Group | Correlation difference | Verdict | Signed error difference | Verdict |
|---|---|---|---|---|
| 18 and over | +0.0007, interval -0.0070 to +0.0091 | equivalent | +0.0469, interval +0.0107 to +0.0867 | not shown, and excludes zero |
| Under 18 | +0.0053, interval -0.0236 to +0.0342 | not shown | -0.0581, interval -0.0887 to -0.0280 | not shown, and excludes zero |

A reader who looked only at the correlation of the larger group would say the
option changes nothing. The signed error says otherwise, and it moves in
opposite directions in the two groups, by more than the margin, with intervals
that exclude zero. The standardized mean difference behaves the same way,
+0.0312 against -0.0726.

That is the case amendment 3 was written for: an option can hold the
correlation and still shift the level of the scores for one group, and a
correlation alone cannot show it. Reporting the measures by group, and the
signed error beside the correlation, is what makes it visible.

## The gap between groups is larger than any layer effect

On the baseline, the correlation with the human scores is 0.4059 for the 1,020
utterances of speakers under 18 and 0.8070 for the 980 utterances of speakers
18 and over, for accuracy. Fluency gives 0.5911 against 0.8388 and prosody
0.5633 against 0.8417. The difference between groups is of the order of 0.3,
while the differences between neighbouring layers are of the order of 0.01.

Amendment 3 records why: in this corpus the child group has about half the
spread of the target and about half the agreement between raters. A comparison
of a model correlation with a rater correlation needs care, because one is a
model against the mean of five raters and the other is one rater against the
median of the other four, so they are not the same quantity and the numbers are
given here rather than read as a ceiling.

## How many comparisons passed

Of the 1,140 verdicts in this file, 148 are equivalent. That is expected for a
cut to a single encoder, and it is the reason the equivalence test is reported
per measure, per construct and per group rather than as one verdict.

## The extraction was not disturbed

The X4 test extraction ran throughout. `x4-guard-layer-curve.log` is the log of
the guard that pauses this analysis if the median extraction interval passes 12
seconds. It recorded no pause. Its two opening lines, which name the target and
the directory watched, were typed in the language this work was discussed in
and are given in English.

## The host

These figures were measured on one host. The times do not transfer to other
hardware and the comparison between options is relative to this host. The peaks
depend less on the hardware and are recorded the same way. The hardware and
what it changes for this module are in `contrib/X2/results/HOST-NOTE.md`, with
the block itself in `contrib/X2/results/HOST.json`.
