# The single test reading of option A3

The reading ran from 15:38 to 15:51 on 5 December 2026 and this note was written
at 15:55 the same day. It is the reading amendment 3 allows once per option and
amendment 13 recorded as the last one owed. The products are here
with their digests in `provenance.json`, and the two drivers that produced them
are beside this note with `DRIVERS-NOTE.md`.

## It does not change the choice, and that is the rule and not a hedge

Amendment 3 fixes what a test reading is for: the test partition "evaluates
every option once, with the same equivalence tests, as confirmation. A test
result does not change the choice." **A3 is already rejected**, on the score
half of the acceptance rule, and the card gives that rejection with its
figures. Nothing below reopens it.

## What the reading cost in passes, which is why it was last

A3 had features on neither side. The scorer of this reading is fitted on
features produced the same way as the ones it predicts on, so the training
partition had to be extracted as well: two passes and not one. The test pass
ran earlier on 5 December 2026 and the training pass finished at 15:37 on the
same day, 2,500 of 2,500, with every running re-check at a difference of
exactly zero and 210 linear layers converted per model walk by the `fbgemm`
engine.

## The table below is the sensitivity and not the primary reading

**Corrected at 19:09 on 5 December 2026.** This heading read "The primary reading,
refitted on A3 own features" and the paragraph said "S1 is the released head
configuration under that refit". **The system is mislabelled and the label is the
one amendment 7 cares about.** `contrib/X4/evaluate.py` defines `s1` as "the
released heads, exactly as distributed, through the release scorer", which loads
the checkpoint and predicts with no refit, and `s2` as "the same blocks and the
same penalty, refitted on all 2,500 train rows". So S1 is amendment 7's
**sensitivity**, the reading it says "is a sensitivity and never the headline",
and S2 is the primary reading.

The figures in the table are right and they are S1's. What was wrong is the claim
that they are the refitted reading. The primary reading is in the section after
it, read from the same committed records, and the two tell different stories,
which is why the mislabel mattered rather than being a wording slip.

Amendment 7 defines the primary reading as the heads refitted on the option own
training features and evaluated on the option own test features. The table here
is therefore the deployment case: the released heads applied to A3 features
without a refit. Spearman rule, T-all, all 2,500 rows, against the A1 reading of
4 December read the same way:

| construct | blocks | A1 | A3 | difference |
|---|---|---|---|---|
| accuracy | `xeus+phoneticxeus+ipa` | +0.7047 | **+0.7026** [+0.6406, +0.7512] | -0.0021 |
| fluency | `xeus+xlsr` | +0.7882 | **+0.7777** [+0.7257, +0.8184] | -0.0105 |
| prosody | `xeus+xlsr` | +0.7859 | **+0.7751** [+0.7171, +0.8184] | -0.0108 |

Over all 105 keys of the reading, the difference from A1 at T-all:

| measure | keys | median difference | worst | best | A3 ahead in |
|---|---|---|---|---|---|
| pearson | 105 | -0.0007 | -0.0101 | +0.0440 | 40 |
| spearman | 105 | -0.0011 | -0.0108 | +0.0449 | 42 |
| mae | 105 | +0.0008 | +0.0386 | -0.0963 | 49 |

## The primary reading, added at 19:10 on 5 December 2026

Read from the same committed `metrics.json`, no new run. S2 is amendment 7's
primary reading, the heads refitted on the option's own 2,500 training rows.
Spearman rule, T-all, all 2,500 rows, against A0 as well as A1, because with the
heads refitted the comparison that matters is against the baseline:

| construct | A0 | A1 | A3 | A3 minus A0 |
|---|---|---|---|---|
| accuracy | +0.7050 | +0.7050 | +0.7026 | -0.0024 |
| fluency | +0.7884 | +0.7884 | **+0.7896** | **+0.0012** |
| prosody | +0.7817 | +0.7817 | +0.7808 | -0.0009 |

And the mean absolute error, where a lower figure is better:

| construct | A0 | A3 |
|---|---|---|
| accuracy | 0.7863 | **0.7861** |
| fluency | 0.6139 | **0.6112** |
| prosody | 0.6286 | 0.6306 |

**Under the primary reading A3 is level with the release**, ahead on fluency in
both measures and on accuracy in the error, behind by 0.0024 on accuracy
correlation. The sensitivity table above, which this note first presented as the
headline, shows it 0.0105 and 0.0108 behind A1 on fluency and prosody. The
difference between the two tables is the refit, and it is the whole of what this
reading has to say about A3.

The paired test over both readings was run later the same day and is in
`../test-equivalence-a1-a3-2026-12-05/`: A3 fails 7 of the 81 cells with the
refit and 44 without, so "level" above is level on the overall figures and not a
pass of the rule, and the residue is by group.

## What this does and does not establish

**It establishes that A3 features carry the signal.** Refitted on its own
store, A3 reads within a few thousandths of A1 on the released head
configuration, and over the whole reading it is ahead of A1 on 40 of 105
Pearson keys, 42 of 105 Spearman and 49 of 105 MAE. The rejection of A3 is
therefore not a statement that the quantized features are uninformative. It is
a statement about the released heads not transferring to them without a refit,
which is the sensitivity amendment 7 calls "deployment without refit" and the
reading the card quotes at 35 to 49 times the margin.

**It does not settle an equivalence test, and no verdict is claimed here.** The
fluency and prosody Spearman differences from A1 are -0.0105 and -0.0108, which
are just outside the 0.01 correlation margin of amendment 3 as point
differences. That is not the test. The test is a 90 per cent **paired**
bootstrap interval of the difference **from A0**, computed by
`contrib/X2/equivalence.py`, and this reading is against A1 rather than A0 and
carries no paired interval. Reading the two independent intervals as if they
were one paired interval is exactly the mistake amendment 14 exists to stop.
What is owed, if anyone wants that verdict, is a refit of A3 against the
committed A0 refit and one run of `equivalence.py`.

## Two digests that differ, and what each means

The driver compares its own run block against the A1 reading field by field.
Two fields differ and both are in the log.

- `code_sha256`: `61f9e9c382681d5d` for the A1 reading, `880cc11e15544b0c`
  here. The evaluator changed between the two readings. The diff over that
  range is **comments only**: every changed line in
  `contrib/X4/evaluate.py` between the two revisions begins with `#`. So the
  digest moved and the arithmetic did not. Checked rather than assumed,
  because "matched to the baseline" is a claim about what ran.
- `test_manifest_sha256`: differs by design, like the train manifest. Each
  option is read through an adapted manifest that names its own feature store,
  so two options cannot share one. `resamples`, `seed`, `smoke_test`,
  `ridge_code_sha256` and `fusion_code_sha256` are identical.

## What produced no figure

No timing and no memory figure. Both passes carried `--not-a-measurement` with
a reason, the machine was shared with another job throughout, and the
ceiling was set with both halves. The reading itself reports 823.4 s in its run
block; that is the duration of a job on a shared machine and not a cost figure.

## Files

- `metrics.json`, every figure and every interval, with the run block
- `tables.md`, the tables as the evaluator writes them
- `predictions.npz`, so the tables can be rebuilt without extracting again
- `reading.log`, the run, including the two digest comparisons
- `provenance.json`, the digests of the two uncommitted feature stores and of
  everything here
- `extract-driver.sh`, `reading-driver.sh`, `DRIVERS-NOTE.md`
- `check_figures.py`, which derives every figure of this note from
  `metrics.json` and the committed A1 reading of 4 December,
  `results/a1-test-2026-12-04/metrics.json`. The first version of it read the
  A1 metrics out of the work directory instead. The two files are byte
  identical, sha256 `df883247ca89466f`, so no figure of this note changes, but a
  checker that reads an uncommitted copy checks something that can disappear

