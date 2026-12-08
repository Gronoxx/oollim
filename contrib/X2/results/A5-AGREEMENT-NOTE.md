# The agreement of the fixed-window option, against the same baseline

Measured on 13 November 2026. The three passes over the corpus and the three
refits ran on the processor beside other work, and no time in those files is a
measurement.

## Why a baseline run was added

The three refits of the option ran with that option alone, so the difference
the margin of this module applies to existed in no file. A figure from another
module would not serve: the speaker-group module reports a fold-wise
correlation and this one reports a correlation over the pooled held-out
predictions, and those are different quantities. The baseline here is the
release features under the same code, the same folds and the same 2000
resamples, in `a5-refit/refit-a0-baseline.json`.

## The nine cells

Spearman correlation over the 2000 training utterances, with the margin this module fixes for a
correlation, 0.01.

| window | construct | the option | the release | difference | over the margin |
|---|---|---|---|---|---|
| 20 s | accuracy | 0.6821 | 0.6821 | -0.0000 | no |
| 20 s | fluency | 0.7729 | 0.7728 | +0.0000 | no |
| 20 s | prosody | 0.7658 | 0.7658 | +0.0000 | no |
| 10 s | accuracy | 0.6818 | 0.6821 | -0.0004 | no |
| 10 s | fluency | 0.7724 | 0.7728 | -0.0005 | no |
| 10 s | prosody | 0.7652 | 0.7658 | -0.0006 | no |
| 5 s | accuracy | 0.6845 | 0.6821 | +0.0024 | no |
| 5 s | fluency | 0.7600 | 0.7728 | -0.0129 | yes |
| 5 s | prosody | 0.7633 | 0.7658 | -0.0025 | no |

One cell of the nine is over the margin: the 5 s window on fluency, at
-0.0129. The eight others are inside it, and the 20 s window
agrees with the release to four decimal places in all three constructs.

## What this does not say

No conclusion about a default lower-cost profile follows from this file. That
rule turns on the equivalence by group and by construct, which is a separate
step with its own margins, and on questions of unit and provenance that are
not settled here.

The 20 s window agreeing to four decimals is what the corpus predicts rather
than a surprise: one recording of the 5,000 is longer than 20 s, so at that
window the option reduces to the release for every other row.
