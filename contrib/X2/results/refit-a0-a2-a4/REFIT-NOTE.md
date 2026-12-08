# A2 and A4, the two options that need no pass, and what the group test says

Measured on 1 December 2026. These are the two options of this module that are
reorganisations of features the X4 pass already saved, so the whole cost was
ridges and a paired bootstrap, five minutes and forty-three seconds of
processor. A0 was refitted with them because the equivalence test pairs against
a baseline produced by the same code and the same folds.

What this is: the cross-validated predictions over the 2,000 training
utterances, with the measures and the equivalence tests of amendment 3 in each
speaker group. No test number, because the protocol says the choice of a default
profile uses none.

## The end to end check, before any figure here is read

This runner has no self-check of its own, so the check is a reproduction. The A0
cell of `refit.json` was compared against the A0 baseline filed on 13 November,
`../a5-refit/refit-a0-baseline.json`, leaf by leaf and demanding equality rather
than a tolerance, since both runs share the seed, the fold rule and the code.

All **179 leaves are identical**, and the two files name the same features store
by the same digest. That covers the three correlations, every measure in every
group, the fold figures and the block widths.

It is worth being clear about what that tests, because a deterministic rerun
reproducing itself would test nothing. The reference was produced on **another
machine**, the one of 15.52 GiB whose block is `../HOST.json`, and this run is
on the machine of `../HOST-2026-12-01.json`. So what the check establishes is
that the refit path gives the same numbers across the hardware change. That this
could have failed is not a hypothesis: the extraction path does not survive a
change of thread count on this same machine, which
`../store-probe-3t-2026-12-01/THREE-THREADS-NOTE.md` measures.

No row of the official test partition was read, and the reason is stronger than
the absence of one in the log. The store this run read, the training store of
X4, holds 2,500 rows and its manifest marks them 2,000 train and 500 validation.
There is no test row in it to read. The report accounts for exactly those rows,
2,000 training and 500 development, and carries
`choice_uses_no_test_number: true`.

## What the two options give overall

Spearman correlation over the 2,000 training utterances, from `refit.json`.

| option | blocks per construct | accuracy | fluency | prosody |
|---|---|---|---|---|
| A0, the release | xeus+phoneticxeus+ipa, xeus+xlsr, xeus+xlsr | 0.6821 | 0.7728 | 0.7658 |
| A2, one encoder | xeus+ipa, xeus, xeus | 0.6845 | 0.7809 | 0.7735 |
| A4, one layer | xeus@16+phoneticxeus@15+ipa, xeus@15+xlsr@11, xeus@15+xlsr@18 | 0.6748 | 0.7752 | 0.7732 |

A2 drops XLS-R from fluency and prosody and PhoneticXeus from accuracy, and its
Spearman correlation is **higher than the release in all three constructs**. A4
chooses one intermediate layer per encoder and construct, on the development
split, and its Spearman correlation is higher in two and lower in one.

Pearson does not follow Spearman everywhere, and the one place it does not
matters to how the sentence above is read. For A2 the accuracy Pearson is 0.7254
against 0.7255, which is a difference of -0.0001 and is the same number for any
purpose, while fluency and prosody rise by +0.0088 and +0.0037. For A4 the
accuracy Pearson falls by -0.0033 and the other two rise by +0.0080 and +0.0040.
So A2 gains on Spearman in three of three and on Pearson in two of three with
the third unchanged, and that is the exact form of the claim.

## Neither is shown to be equivalent, and A2 is the case the amendment predicted

The test is 66 cells per option: three constructs by four groups by five
measures, plus the group coefficient once per grouping.

| option | cells not shown | of those, excluding zero | cells equivalent, of the 60 by group |
|---|---|---|---|
| A2 | 48 | 15 | 18 |
| A4 | 40 | 9 | 25 |

A cell that is not shown is not a claim of harm. Amendment 3 says so and the
reason is visible in the intervals: in the child group the spread of the human
target and the agreement between raters are each about half the adult group's,
which the speaker-group module measures, so an interval there is wide before any
option touches it. The cells that also exclude zero are the ones that say
something moved.

**A2 is the case amendment 3 was written for, in the amendment's own words.** It
says a lower-cost option can keep the correlation while shifting the level of
the scores for one group, and that a correlation alone cannot show that. A2
gains Spearman correlation in every construct and fails 48 of the 66 cells, and the
largest departures are not correlations at all. They are the level of the scores
in the under 18 group: the signed error moves by -0.0691 against a margin of
0.04 for prosody and by -0.0649 for fluency, and the standardized difference by
-0.0902 and -0.0824 against a margin of 0.05, every one of those excluding zero.
Reading the overall table alone would have said adopt.

**A4 fails hardest where an argument in the amendment said to look.** Its two
largest departures are the accuracy correlations of the under 18 group, Pearson
-0.0381 and Spearman -0.0359, which are 3.8 and 3.6 times the margin and both
exclude zero. Amendment 3 added a layer curve by group because a report on
speech recognition found that removing encoder layers widens group gaps, and
this is one option with one layer per encoder rather than that curve, so the
agreement is consistent with that concern and is not a test of it. The curve is
a separate descriptive analysis.

## What this does not settle

Neither option is rejected here. The rule that picks a default lower-cost
profile needs eligibility, and eligibility includes a memory figure at 120 s
that these two options do not have on this host. No cost figure of either
option was measured in this run and no time in these files is a measurement:
the five minutes and forty-three seconds above is the duration of a job and not
a reading of anything.

The single reading of the official test partition for each option is a separate
step, afterwards, as confirmation, and it is not taken here.
