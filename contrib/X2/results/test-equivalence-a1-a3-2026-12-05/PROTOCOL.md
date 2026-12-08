# The paired test of amendment 3 on the test partition, for A1 and A3

Written at 18:57 on 5 December 2026 and committed before the test runs. No figure
of it exists yet.

## What this is, and what it is not

Amendment 3 reads the official test partition once for every option, **with the
same tests**, as confirmation. For A1 and A3 the reading happened, on 4 and 5
December, and the test never did. This computes it, from the predictions those
readings already committed.

**It is not a second reading of the partition.** The readings were spent and the
files are in the repository. Nothing here extracts a feature, refits a head or
touches a test label that was not already read. It is arithmetic over committed
predictions, and if it had to be run again tomorrow it would give the same
numbers.

**It cannot change any choice.** Amendment 3 says in terms that a test result is
confirmation. A1 is adopted and A3 is rejected before this runs, and both stay
that way whatever comes out. What this can do is tell the reader whether the
confirmation agrees with the training partition, which is the only thing a
confirmation is for.

## Why these three readings may be paired

Established in `../evaluator-against-refit-2026-12-05/` and not assumed here.
The paired test may not cross fitting paths: the step `test_reading.py` and the
released evaluator disagree by up to 1.7039 points on the same A0 recordings,
170 times the margin, so pairing a step arm against an evaluator arm would
measure the path. All three arms used here come from the evaluator, with the same
head checkpoint, the same ridge and fusion code, the same seed and the same
coverage, and the evaluator's own code difference across the three was measured
at no more than 9.857e-07 over 315 recomputed figures.

## The conversion, and what it refuses

`equivalence.py` reads a directory holding `refit_predictions.npz` with
`recording_ids`, `speakers`, `targets` and **exactly one** prediction array per
construct, named `<option>|<construct>`. The evaluator writes 110 arrays, so
`pair_from_readings.py` selects three and renames them.

The three are the `S1|spearman|...` arrays: accuracy from
`xeus+phoneticxeus+ipa`, fluency and prosody from `xeus+xlsr`. The `spearman`
selection is the released one, which is read rather than assumed: every record of
the A0 reading names its source as `models/selection-comparison-v1/spearman/...`.
The other four selection rules in those files are not the release and are not
tested here.

The converter refuses rather than repairs:

- if the three arms do not hold the same recording ids in the same order
- if they disagree about the targets, which are the human scores
- if any arm lacks exactly one array for a construct under the chosen rule
- if an output store would carry more than one array per construct, which is
  what `equivalence.py` itself refuses on

Its self-check plants a misaligned arm and requires the refusal, because a
converter that quietly aligned would hand the test a comparison between
different recordings and the test would report it as a result.

## The predictions

Committed before the run. Each can fail and a failure is reported as a failure.

1. **A1 is equivalent to A0 in all 81 cells.** On the training partition it
   failed none, with the largest absolute difference 1.680e-06 against a smallest
   margin of 0.01.
2. **A1's largest absolute difference over the 81 cells is below 1e-04.** This is
   the riskier form of the same claim: the test partition is other data and the
   heads here are refit on A1's own training features, so a difference a hundred
   times nearer the margin than the training one would still pass prediction 1
   and fail this.
3. **A3 is not equivalent to A0, and fails at least 40 of the 81 cells.** Its
   rejection rests on moving the released scores by 35 to 49 times the margin,
   and although the refit absorbs part of that, two different fits of these heads
   disagreed by 0.0653 to 0.1966 points on average in the comparison cited above,
   which is six to twenty times the margin.
4. **Neither run is refused by the program.** The 2,500 recordings pair by
   identifier with no mismatch and every speaker is found in the test partition's
   `spk2age` and `spk2gender`, so `groups_of` assigns a group to all of them.

## What is owed after this, whatever it says

Nothing about A5, A6 or A7, whose own obstacles are recorded elsewhere, and
nothing about the choice. If A1 fails a cell, the card will say so beside the
adoption, because the rule that a test result does not change the choice is a
rule fixed before the reading and not a response to the reading.

## Corrected at 19:01 on 5 December 2026, before any cell was computed

This protocol said the three arrays to test are the `S1|spearman|...` ones and
called that "the released configuration". **The selection rule is right and the
system is wrong**, and the difference matters because amendment 7 ranks the two.

`contrib/X4/evaluate.py` defines them in its own words. `s1` is "The released
heads, exactly as distributed, through the release scorer": it loads the
checkpoint and predicts, with no refit. `s2` is "The same blocks and the same
penalty, refitted on all 2,500 train rows". Amendment 7 calls the reading with
the heads refitted on the option's own features the **primary** one, and calls
the released heads applied without a refit a **sensitivity** that "is a
sensitivity and never the headline".

So S2 is the primary reading and S1 is the sensitivity, and this test runs both,
with S2 as the headline. The converter writes one store per system per option.

The same mislabel is in `../a3-test-reading/A3-TEST-READING-NOTE.md`, whose
headline table is S1 under a heading calling it refitted, and in the card and the
draft paragraphs written from it. Those are corrected separately and before this
test runs, because a note that presents the sensitivity as the primary reading is
the error amendment 7 exists to prevent.

**No prediction is added or changed.** Predictions 1, 2 and 4 are about A1 and
about the program refusing, and they stand as written. Prediction 3 says A3 fails
at least 40 of the 81 cells, and it stands as written too, although by the time
this correction was made the largest absolute difference between the A3 and A0
prediction arrays had been read, 4.99 points against A1's 9.02e-05, and so had
the S2 correlations. A prediction formed after seeing those numbers would not be
a prediction, so none is formed, and prediction 3 will be scored against whatever
the cells say for whichever system the amendment calls primary.

## Figures derived here

The heading is the one the checker that reads the figures of each note against the records beside it reads, and it overstates
this section: **this protocol derives nothing.** Every figure in it is quoted, and
the index is here because the tool asks a document to name where each figure it
carries comes from, which is the right question whether the answer is a
derivation or a source.

- 1.7039, 170, 9.857e-07 and 315, from `../evaluator-against-refit-2026-12-05/`
- 1.680e-06, A1's largest difference over the 81 training cells, from the card
- 0.0653 and 0.1966, the mean absolute disagreement of two fits, from the same
  comparison
- 4.99 and 9.02e-05, the largest absolute difference between the A3 and the A1
  prediction arrays and A0's, read before the correction above was written and
  recorded there for that reason
- 0.01 the margin, 1e-04 and 40 the bounds this protocol predicts against, and 81
  the cells of amendment 3
