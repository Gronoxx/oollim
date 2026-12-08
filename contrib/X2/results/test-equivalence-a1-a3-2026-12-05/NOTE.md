# A1 passes every cell of amendment 3 on the test partition, and A3 fails 7 with a refit against 44 without

Read at 19:09 on 5 December 2026, against `PROTOCOL.md` in this directory, which
was committed before any cell was computed and corrected once, also before any
cell was computed, when the system labels turned out to be the wrong way round.

**The confirmation amendment 3 asks for the adopted option is now complete.** It
had been half done since 4 December: the reading of the official test partition
existed and the paired test over it had never been run, because the step that
tests refuses options needing extraction and the evaluator that read them does
not test. No new reading was taken here. This is arithmetic over the predictions
those readings committed, and amendment 3 fixes in advance that a test result
does not change the choice.

## The four verdicts

| reading | option | equivalent | cells not equivalent, of 81 | largest absolute difference |
|---|---|---|---|---|
| primary, heads refitted | A1 | **yes** | 0 | 1.11283e-06 |
| sensitivity, no refit | A1 | **yes** | 0 | 9.15874e-07 |
| primary, heads refitted | A3 | no | **7** | 0.0102931 |
| sensitivity, no refit | A3 | no | **44** | 0.11877 |

The primary reading is amendment 7's: the heads refitted on the option's own
training rows, which `contrib/X4/evaluate.py` calls `s2`, "the same blocks and
the same penalty, refitted on all 2,500 train rows". The sensitivity is its `s1`,
"the released heads, exactly as distributed". Both are reported because amendment
7 asks for both and says the sensitivity is never the headline.

**A1.** Every one of the 81 cells is equivalent in both readings, and the verdict
is not a near miss: the largest absolute difference anywhere is 1.11283e-06
against a smallest margin of 0.01, which is a factor of about nine thousand. That
agrees with the training partition, where A1 also failed none with a largest
difference of 1.680e-06. The option changes the attention arithmetic and not the
scores: over all 105 prediction arrays of the two readings the largest absolute
difference in a predicted score is 9.02414e-05 points on the 0 to 10 scale.

**A3.** It fails both readings, and the interesting figure is how differently.
With the heads refitted it fails 7 of 81 cells and its largest difference is
0.0102931, barely past the 0.01 margin. Without a refit it fails 44 and its
largest difference is 0.11877, eleven times the margin. The seven failures of the
primary reading are all by group and none is overall:

    accuracy/age/under 18/spearman     accuracy/gender/f/spearman (excludes zero)
    fluency/age/under 18/pearson       fluency/gender/m/pearson
    prosody/age/under 18/spearman      prosody/age/under 18/pearson
    prosody/gender/m/pearson

One of them, accuracy for female speakers, also excludes zero, which this module
reports as harm rather than as "not shown". Under the sensitivity 8 overall cells
and 32 group cells exclude zero.

So the account this module gave of A3 is confirmed and sharpened: the quantized
features carry the signal, and what fails is the released heads applied to them
without a refit. The refit recovers most but not all of it, and the residue is
concentrated in the groups rather than in the overall figures, which is the
pattern that disqualified A2 and is worth saying plainly about A3 too.

## All five selection rules, read at 19:42 on 5 December 2026

The table above is the `spearman` rule, and the choice of rule was this
program's and not the records'. The module's own precedent for a test partition
equivalence, `../a5-test-equivalence/`, reports every rule and both arms, twenty
cells, so the same was done here: the rules are now read out of the three
readings' key names and the three are required to carry the same set, which they
do, and every rule is paired.

Twenty cells, five rules by two arms by two options:

| rule | A1 refitted | A1 released | A3 refitted | A3 released |
|---|---|---|---|---|
| spearman | equivalent | equivalent | no, 7 cells | no, 44 cells |
| damae | equivalent | equivalent | no, 4 cells | no, 38 cells |
| historical grid damae | equivalent | equivalent | no, 5 cells | no, 35 cells |
| banded 3 ratio spearman | equivalent | equivalent | no, 5 cells | no, 19 cells |
| banded 3 ratio accuracy mae | equivalent | equivalent | no, 5 cells | no, 22 cells |

**Ten of ten for A1 and zero of ten for A3.** The headline does not depend on
the rule, and neither does the gap between the two arms: refitted the A3 failures
run from 4 to 7 of 81, released they run from 19 to 44. A1's largest absolute
difference over any of its ten runs is 2.89955e-06 and its smallest is
1.86265e-08, against the smallest margin of 0.01.

**The same cells fail every time**, which is more than the counts say. Under the
refit, in all five rules, the failing cells are accuracy and prosody correlations
in two groups: speakers under 18 and female speakers. `fluency/age/under
18/pearson` joins them in four rules of the five, and no overall cell fails in
any rule.

**And the one cell that shows harm shows it with the refit, not without.**
Accuracy for the 1,160 female speakers, Spearman: refitted the difference is
-0.0053 to -0.0060 with the interval excluding zero, [-0.0105, -0.0013] under
the first two rules and [-0.0120, -0.0012] under the other three. Released it is
-0.0024 to -0.0033 with the interval containing zero, so that cell is a "not
shown" rather than harm. A3 fails far more cells without a refit and the only
cell this test calls harm is one the refit produces. The refit moves the heads
towards the quantized features of the whole training set, and this says that for
one group it moves them away.

That is one group of one construct in a rejected option, so it changes nothing
about the choice, and it is the sort of thing the per-group half of amendment 3
exists to find.

## The predictions, scored

| prediction | outcome |
|---|---|
| 1. A1 equivalent in all 81 cells | held, in both readings |
| 2. A1's largest absolute difference below 1e-04 | held, 1.11283e-06 |
| 3. A3 fails at least 40 of the 81 cells | **failed** on the primary reading, 7, and on all five rules, 4 to 7 |
| 4. neither run refused by the program | held, 2,500 paired in every cell |

Prediction 3 is the failure and it is reported as one. It would have held on the
sensitivity, where A3 fails 44, and the protocol says in terms that it is scored
against the reading the amendment calls primary. The reasoning behind it was that
two different fits of these heads disagree by 0.0653 to 0.1966 points on average,
so the option would surely move the aggregate measures too. It does not: a shift
of the predicted score that is nearly constant within a group moves the mean and
leaves the ranking, and the test's correlation margins are what most of the 81
cells are made of.

## What was done to the predictions, and what was not

The protocol was corrected before any cell was computed, and the correction
changed which system is the headline and added no prediction. By the time it was
written the largest differences between the prediction arrays had been read,
9.02414e-05 for A1 and 4.99271 for A3, and a prediction formed after reading
those would not be a prediction. None was formed.

## The four runs repeated, read at 19:16 on 5 December 2026

Amendment 3 fixes seed 42 and 2,000 resamples, so the test should give the same
figure twice. That is a claim about this program and not an axiom, and the
cheapest way to check it was to run all four again from a different working
directory with the paths written differently.

Every one of the 300 cells of the four runs agrees **exactly**, difference zero,
and so does every interval bound and every verdict and failure count. The repeat
is not committed: it would be four more copies of these records, and what it
establishes is in this paragraph. The second run's logs are in
`x2-products/test-equivalence-2026-12-05/clean/`, which is not in the repository.

This also answers a smaller question. The records committed here carry the
absolute paths of this machine, as every record of this module does, and the
publication step rewrites them with the checker that refuses a path of one machine in a committed file. The repeat was run
with relative paths to see whether the figures depend on how the program is
invoked. They do not.

## Why the three readings may be paired at all

`../evaluator-against-refit-2026-12-05/` measured it rather than assuming it. The
test may not cross fitting paths: the step and the evaluator disagree by up to
1.7039 points on the same A0 recordings. All three arms here come from the
evaluator with the same head checkpoint, the same ridge and fusion code, the same
seed and the same coverage, and the evaluator's own code difference across the
three moves no figure by more than 9.857e-07.

`pair_from_readings.py` renamed three arrays per arm per system and changed no
value: it reads each store back after writing and refuses if a number moved, and
it refuses a reading that does not hold the same recordings in the same order as
A0 or that disagrees about the human scores.

## Files

- `PROTOCOL.md`, with its dated correction
- `pair_from_readings.py`, the conversion, and `stores.json`, its record with the
  digests of what it read and wrote
- `equivalence-S2-A1.json`, `equivalence-S2-A3.json`, the primary readings
- `equivalence-S1-A1.json`, `equivalence-S1-A3.json`, the sensitivities
- the four logs beside them
- the six stores themselves are not committed: they are renames of committed
  predictions, reproducible by the program here, and `stores.json` carries the
  sha256 of each

## Figures derived here

- 0, 0, 7 and 44, the cells not equivalent of 81, in the four runs
- 1.11283e-06, 9.15874e-07, 0.0102931 and 0.11877, the largest absolute
  difference in each run
- 8 and 32, the overall and group cells that also exclude zero in the
  sensitivity for A3, and 1 by group in the primary
- 2,500, the recordings paired in every cell
- 9.02414e-05 and 4.99271, the largest absolute difference between the A1 and the
  A3 prediction arrays and A0's, over all 105 arrays
- 0.01, the smallest margin of amendment 3, and about nine thousand, the factor
  by which A1's largest difference sits under it
- 1.680e-06, A1's largest difference on the training partition, quoted from the
  card
- 0.0653, 0.1966, 1.7039 and 9.857e-07, quoted from
  `../evaluator-against-refit-2026-12-05/`
- 300 and zero, the cells of the four runs compared against a repeat of all four
  and the worst disagreement between them, measured here and reported in the
  section on the repeat
- the twenty cells of the five rules: 0 failures in each of A1's ten runs and
  7, 4, 5, 5, 5 refitted and 44, 38, 35, 19, 22 released for A3, with 2.89955e-06
  and 1.86265e-08 the largest and smallest of A1's worst differences
- -0.0053, -0.0060, -0.0024, -0.0033 and the four interval bounds -0.0105,
  -0.0013, -0.0120, -0.0012, the one cell that excludes zero, accuracy for the
  1,160 female speakers
- 1,160, the female speakers of the test partition, from the records' own group
  counts
