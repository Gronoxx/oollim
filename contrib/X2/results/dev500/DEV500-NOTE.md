# Both halves of the acceptance rule, on all five hundred development utterances

19 November 2026, 18:08 to 19:08. A0 and then A1 over `dev500-manifest.json`,
four threads, `--persistent --verify-once --trim`, the X4 training store as the
reference checked every fifty recordings, inside a process ceiling of 11 GiB
with swap denied.

## The rule, and why this pass was needed

`PROTOCOL.md` states acceptance as one sentence with two conditions and both of
them are on the development utterances: a score change of at most 0.01 on the 0
to 10 scale and a Spearman change of at most 0.001, with the heads unchanged.
The figure of 19 November measured the first condition on `dev50-manifest.json`,
which is `dev[::10]`, so it stood on fifty of the five hundred rows the rule
names. This pass is those rows without the sampling, and it measures both
conditions on them.

## The result

| construct | worst score change | spread of the release | Spearman, release | Spearman, option | change |
| --- | --- | --- | --- | --- | --- |
| accuracy | 1.5120e-06 | 6.215 | 0.816345709565359 | 0.816345709565359 | 0.0 |
| fluency | 4.4181e-07 | 6.084 | 0.886477346843281 | 0.886477346843281 | 0.0 |
| prosody | 5.3796e-07 | 5.791 | 0.890133944364107 | 0.890133944364107 | 0.0 |

Three heads of three inside the 0.01 score margin, three of three inside the
0.001 Spearman margin, 500 utterances, 500 rows matched against the targets the
manifest carries, with the order read from the manifest rather than assumed.
A1 meets the acceptance rule of this module.

The worst score change is 1.5120e-06 against a margin of 0.01, a factor of
6,614. The Spearman change is exactly zero on all three constructs, to every
digit the correlation is reported in.

## Why the zero is arithmetic and not luck

A Spearman change of exactly zero means no pair of utterances swapped order. A
swap needs two scores closer together than the perturbation, and the
perturbation is of order 1e-06 on a scale whose scores spread over about six
points. So the zero is what the first half of the rule implies on this many
rows, not a separate piece of luck.

The margin would survive a great deal of bad luck in any case. Inverting one
adjacent pair among 500 utterances moves Spearman by 12/(n(n squared minus 1)),
which is 9.600e-08, so the 0.001 margin tolerates about 10,400 inverted pairs
out of the 124,750 there are. The second half of the rule is not a knife edge
here.

## The heads are the same objects, not merely the same files

The third clause of the rule is that the heads are unchanged. The checker loads
one scorer per head and calls it twice, once on the option's features and once
on the release's, inside one process, so the two predictions come from the same
weights by construction rather than by a comparison of digests. The digests are
recorded anyway: the sha256 `4d8e4985c059` for accuracy, which reads xeus,
phoneticxeus and
ipa, and the sha256 `1986b9c694d4` for fluency and prosody, which read xeus
and xlsr.

The cut of the flat vector into blocks is verified bitwise in both files, which
rules out a report that compares one block against another, and the per-block
judgement is bounded by the declared reach of A1 with no problems raised.

## The release half reproduced the X4 store, eleven times over

A0 is the release and must agree with `X4/train-features` exactly on all four
blocks. The pass checked it at eleven positions across the five hundred
recordings, 44 readings in all, every one exactly 0.0. The A1 pass checked
`xlsr`, the block the module's table says A1 leaves alone, at the same positions:
11 readings, all exactly 0.0.

This is the strong form of what `../store-probe/STORE-PROBE-NOTE.md` established
on six recordings of one speaker before the pass was launched. It now holds
across twenty five speakers and the whole development partition.

## Two readings about cost that this pass settles in passing

The persistent encoder path was projected to remove the encoder construction
from each recording, and this is the first pass long enough to measure it. A0
cost 3.604 s per recording over the five hundred, against 9.095 s per recording
that `../a1a3-redo/projection-A0.json` projects for this partition on the
per-call path. The difference is 5.491 s and the fixed cost the projection fits
is 5.951 s, so the thing removed is the thing the fit called fixed, to within
0.46 s. Two encoders and one phonetic encoder were built twice over the pass
and 998 builds were avoided, holding 5.47 GiB of weights.

What is left after the construction should be the part that depends on the
audio. The median recording of the other 499 cost 2.973 s and the fitted rate of
0.6628 s per second of audio over this partition's mean of 4.728 s predicts
3.134 s, which agree to 5 per cent. The decomposition of a call into a fixed
construction and an audio-dependent inference is now measured three ways: by
timing the steps in place, by fitting fifty recordings, and by removing the
construction over five hundred.

A1 cost 3.546 s per recording against A0's 3.604, which is 1.6 per cent and is
far inside what this host resolves. The time figures continue not to separate A1
from the release.

## What this pass does not say

A3 is absent and stays rejected: it fails the score half on the sample by
between 35 and 49 times the margin, and failing one half of the rule is enough,
so nothing the full set could add would change that answer. The memory figures
of this pass are not comparable with the ladder, because the ceiling and the
persistent path both apply here and neither applies there. Nothing here is a
statement about which profile the release should carry by default.

The two features files are 26 MB each and are not committed;
`FEATURES-NOT-COMMITTED.txt` records their digests, their paths on the measuring
host and how each half is reproducible.

## Figures derived here

Added at 12:45 on 5 December 2026, because the checker that reads the figures of each note against the records beside it asks
for the arithmetic of a note to be written where a reader can follow it. None of
these three is stored in a record.

- 9.600e-08: the note states its own formula, 12/(n(n squared minus 1)) with n
  of 500, which is 12 over 124,999,500. The 124,750 pairs beside it is 500 times
  499 over 2, and the 10,400 the margin tolerates is 0.001 over 9.600e-08,
  which is 10,417 and is written as about 10,400
- 9.095 s per recording: `../a1a3-redo/projection-A0.json` gives
  `by_option.A0.derived_pass_seconds_without_the_first_utterance.validation` of
  4547.5953 over the 500 utterances `audio_by_split.validation` counts. The two
  figures it is compared against, the fixed 5.951 s and the rate of 0.6628 s per
  second of audio, are `fit_without_the_first_utterance` in that same record,
  and not the `fit` beside it, which gives 8.696 and 0.2864 over 50 points
  including the first utterance of the process. The without-the-first pair is
  the one this paragraph compares, which matters because the whole paragraph is
  about what removing the construction cost
- 4.728 s: the mean `audio_seconds` of the 500 rows of this pass

The 3.604 s and the 2.973 s are in `extract-A0.json` and `extract-A1.json` as
`seconds_per_utterance` and the median, and the 5.491 s and 0.46 s are
differences of figures above.
