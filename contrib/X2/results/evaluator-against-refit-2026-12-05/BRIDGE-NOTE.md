# The evaluator's predictions are not the refit step's, measured at 17:50 on 5 December 2026

Read because of a gap found an hour earlier: the equivalence test of A1 against
A0 on the official test partition has never been computed, and the same is true
of A3. Both were read on that partition by the released evaluator, which returns
correlations and per-arm intervals and no paired test. `equivalence.py` reads a
store written by `test_reading.py`, whose file is `refit_predictions.npz`, and
the readings of A1 and A3 wrote `predictions.npz` instead.

So the convenient question was whether the one file can be read into the other's
shape, which would close both options with one run each. **It cannot**, and A0
settles it, because A0 is the only arm that has been through both paths over the
same 2,500 recordings.

## What was compared

`x2-products/test-reading-2026-12-04/A0/refit_predictions.npz`, which
`test_reading.py` wrote on 4 December with the alphas its inner cross-validation
chose over training rows only, 10, 1 and 1 for accuracy, fluency and prosody,
against `wt-x4/contrib/X4/results/predictions.npz`, which the released evaluator
wrote for the same partition under the released head configuration.

The alignment is not assumed. `bridge.py` refuses unless the two files hold the
same recordings in the same order and agree about the human scores, and both
hold: the 2,500 recording ids are equal element by element and so are the
targets. A reversed order is refused rather than sorted, because a misaligned
pair would produce figures that look like a result.

## The answer

| construct | pearson | max abs difference | mean abs difference | times the margin |
|---|---|---|---|---|
| accuracy | 0.970526 | 1.7039 | 0.1966 | 170 |
| fluency | 0.997005 | 0.3884 | 0.0689 | 39 |
| prosody | 0.997098 | 0.3055 | 0.0653 | 31 |

Amendment 3's score margin is 0.01 points on the 0 to 10 scale. The worst
disagreement between the two paths is 1.7039 points, which is 170 times that
margin, and even the mean disagreement in accuracy, 0.1966, is nearly twenty
times it. The two paths are different models of the same data, not two writings
of one model.

**Why this matters more than the inconvenience.** Had the files been bridged and
tested, the equivalence test would have paired an option fitted one way against a
baseline fitted another, and the difference between the fitting procedures, up to
1.7039 points, would have swamped the difference the option makes, which for A1
is at most 1.680e-06 over the 81 training cells. The test would have reported
mass non-equivalence, and the module would have had a result saying A1 fails on
the test partition. It would have been an artefact of the pairing, and nothing in
the output would have said so.

## What this leaves owed

Not what the first version of this section said, which was that A1 and A3 each
need predictions from the refit path. **They cannot have them.** `test_reading.py`
refuses any option whose `needs_extraction` is true, which A1, A3, A5, A6 and A7
all are, in its own words: "its test reading is a store carried through the
baseline evaluation path and not this step. This step is for the options that change a
block set or a layer". So the paired test of amendment 3 has no implemented path
for these options: the step that tests refuses them, the evaluator that reads
them does not test, and the two cannot be mixed, which is what is measured above.

The route that remains is to pair **two arms from the same path**, which is a
different thing from bridging across paths and is not refuted by anything here.
A0 has an evaluator reading in `wt-x4/contrib/X4/results/predictions.npz`, A1 has
one, A3 has one, and all three cover the same 2,500 recordings in the same order
with the same human scores. Converting those three into the shape
`equivalence.py` reads is mechanical, since each file already holds the ids, the
speakers, the targets and one prediction array per construct.

What had to be established before that is run was whether the three evaluator
readings fit their heads the same way, since a pairing of two different
procedures would repeat the mistake above one level down. It was read at 18:10
on 5 December 2026, out of the three readings' own run blocks and records, and
the answer is yes on everything that decides the model:

- the same head checkpoint, sha256 `4d8e4985c059e9d5` in all three, with the
  same
  `source` and the same alpha per construct
- the same `ridge_code_sha256`, `071ce2bd21b49a83`, and the same
  `fusion_code_sha256`, `df6abf011b72b17d`
- the same seed, 42, the same 2,000 resamples, the same four systems, the same
  exposed blocks and the same S4 configuration
- the same coverage, 2,500 rows with 2,483 covered, in all three

Each reading has its own `train_manifest_sha256` and `test_manifest_sha256`,
which is the point: the heads come from one checkpoint and are refit on each
option's own features, which is what amendment 7 calls the primary reading.

**That last item is now read, at 18:55 on 5 December 2026, and it closes.** The
evaluator's own `code_sha256` differs across the three, `1ce776739c79b17d` for
the A0 reading in X4 against sha256 `61f9e9c382681d5d` for A1 and sha256
`880cc11e15544b0c` for A3. Each digest was matched to a revision by hashing the
file at every revision of its history rather than by reading dates, and the
three revisions are distinct.

The A1 to A3 difference is comments only, which was read when A3 was and re-read
here: filtering out every changed line that begins with a hash leaves nothing.

The X4 to A1 difference is not comments only, and that is worth stating rather
than smoothing. One change is real: the correlation helper gained `.ravel()` on
both inputs and a refusal when the two shapes differ, which is the correction
the twenty four arms of X14 forced on every copy of that function on 3 December
2026. The rest is semicolons becoming full stops in the strings that caption the
output tables.

Whether that change moves the figures was measured and not reasoned about. The
315 figures the X4 reading reports were recomputed from X4's own committed
predictions with the **current** evaluator, and the worst absolute difference is
**9.857e-07**, which is the round trip of a float32 store and not the signature
of a behaviour change. The prediction path is identical by digest in any case,
since `ridge_code_sha256` is the same in all three readings.

So the three readings may be pooled, and the pairing of two arms from the same
path is available. Nothing in this note licenses pairing across paths, which is
what it measured and refused.

## Figures derived here

Every figure above comes from `bridge.json`, written by `bridge.py` in this
directory, over the two files it names.

- 0.970526, 0.997005 and 0.997098, the pearson correlation of the two A0
  prediction sets in accuracy, fluency and prosody
- 1.7039, 0.3884 and 0.3055, the largest absolute difference in points
- 0.1966, 0.0689 and 0.0653, the mean absolute difference in points
- 170, 39 and 31, each largest difference as a multiple of the 0.01 margin
- 0.01, amendment 3's score margin, which `bridge.py` carries as `MARGIN`
- 2,500, the recordings compared, and the ids and targets equal element by
  element
- 10, 1 and 1, the alphas `test_reading.py` chose for the A0 refit, quoted from
  `results/test-reading-2026-12-04/TEST-READING-NOTE.md` and not measured here
- 1.680e-06, the largest difference A1 makes over the 81 training cells, quoted
  from the card and not measured here
- 315 and 9.857e-07, the figures of the X4 reading recomputed from its own
  committed predictions with the current evaluator, and the worst absolute
  difference, measured here
- 42, 2,000, 2,500 and 2,483, the seed, the resamples and the coverage that the
  three evaluator readings' run blocks carry identically, read from
  `metrics.json` in `wt-x4/contrib/X4/results/`, `results/a1-test-2026-12-04/`
  and `results/a3-test-reading/`, with the digests beside them read from the same
  blocks
