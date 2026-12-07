# The single reading of the official test partition, for this module

Written on 1 December 2026, before this module reads that partition at all. An account like it is kept for each protocol of the project that reads that
partition, and they are not interchangeable, because each rule reads it
differently. Taking one account as if it governed another protocol would either
spend a reading that is not owed or skip one that is. The others are not part
of this request, and what is said of them here is said to mark the difference:
no figure of this module depends on them.

## The rule here

`contrib/X7/PROTOCOL.md` lines 104 to 109:

> "Selection uses the 500 development utterances of SpeechOcean762 under the
> project promotion rule, which requires a gain of at least 0.01 and allows no
> corpus to lose more than 0.02. After selection, the official test partition is
> used exactly once, through the pipeline and the coverage rule of module X4,
> and carries the same PhoneticXeus upstream exposure caveat recorded there."

And `contrib/X7/AMENDMENT-1.md` line 6: "X7 keeps the pause and rate block for
fluency and prosody, with P_ref as the primary version on the test partition and
P_px as the secondary version, as specified before."

**The partition is used once for the module, not once per arm.** That is the
difference from the other accounts, which read once per option or once per
adopted version. This module selects among its seven arms on the development
utterances and then uses the partition exactly once, for what the selection
produced.

So the seven arms are not seven readings. They are a selection, and the reading
comes after it.

## The account

**Superseded on the same day, by amendment 3.** The selection ran, no arm was
promoted, and the arm of the module is F0, the release block set. The single use
of the partition is **not spent** and is declined with the reason, which
amendment 3 records: a reading of F0 would re-read a design the feature module
already reads and reports, differing by 21 of 2,000 training rows and by the
penalty rule, against an interval 0.126 wide. The table below is kept as it was written, before the
figures existed, and the state column is corrected in the row it affects.

| item | state | what it needs |
|---|---|---|
| the one use of the partition | **declined, not spent**, by amendment 3 | nothing, and it stays available if a candidate ever appears |
| F0 to F6, as arms | not readings | selected on the 500 development utterances |
| P_ref on the partition | part of the one use, as primary | the amendment fixes it |
| P_px on the partition | part of the one use, as secondary | the amendment fixes it |
| accuracy | not owed by this module | X7b moved to X14 as analysis D3 |

Nothing has been read. The module had no figure of any kind until 1 December
2026, and what it has now is the block over the training store, in
`PAUSES-D1-NOTE.md`, which reads no metric at all.

## Why extracting features over the test partition is not a reading

The pass that computes this block over the test store, which is owed, produces
features and reads no metric. That is not the single use and does not consume
it, and the distinction is not an interpretation made here: the project already
works that way. An identity check of a runner has been read over ten recordings
of the test partition without a reading being spent, and a feature extraction
has been run over that whole partition, with readings spent only for the
versions the rule adopted.

What spends the use is reading a metric against the human scores of those rows.
Writing the features of those rows does not, and nothing about the features
tells anyone how well a head would score with them.

That is the condition this account exists to hold: the arm is fixed on the
training and development data, the features of the test rows may be produced
whenever it is convenient, and the metric is read once after the arm is fixed.

## What was owed before the reading, and what became of it

**Step 1 is retired, not postponed**, by amendment 3: it existed to prepare a
reading of an arm that uses the pause block, and no such arm was promoted. Steps
2 and 3 are done and filed. Step 4 is declined. The list is kept as written.

1. The block over the test store, features only. Detector D1 and detector D2.
2. Detector D2 over the training store, which has since run and is reported in
   `PAUSES-D2-NOTE.md`. The protocol lets D2 require that each gap it finds is
   also silent by the energy criterion of D1, which is the confirmation it asks
   for, so D1 comes first and it did.
3. The fits of F0 to F6 on the training utterances and the selection among them
   on the 500 development utterances, under the promotion rule of two
   thresholds, a gain of at least 0.01 and no corpus losing more than 0.02.
4. Then the one use of the partition, with P_ref primary and P_px secondary,
   through the pipeline and coverage rule of the feature module and under its
   exposure caveat.

Steps 1 and 2 read no metric. Step 3 reads the development utterances, which is
what the protocol fixes them for. Only step 4 touches the partition.

## One figure that bears on the reading before it happens

The block is constant in four of its seven columns for 60.0 per cent of the
training store, because those recordings have no internal pause, which
`PAUSES-D1-NOTE.md` measures. If the test partition has a similar share, and
its durations are close enough that it probably does, then the arms that rest on
P alone, F5, and on P with one other block, F4 and F6, are being asked to score
a majority of rows from three features. That is not a reason to change any arm
or any rule, since both were fixed in advance. It is a reason the reading should
be reported with the share beside it.
