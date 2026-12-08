# The A0 control, the A3 redo, and the two score checks

19 November 2026. Everything here was measured on this host, digest
6f52df7545d5ad6653d2b023c36240ab4293767b214580292e283534a9e0afd6, on the cpu,
with the interpreter at .venv/bin/python, 3.11.15 and torch 2.11.0+cu130.

A1-A3-SUPERSEDED.md asked for these figures. The A1 ones are in a1-fixed and
this directory holds what that note still owed: an A0 pass of the same runner to
compare against, the A0 ladder in the same shape as the A1 ladder, A3 remeasured
after the engine correction, and the score checks that decide whether either
option is acceptable at all.

## The two verdicts

The protocol accepts an option on two conditions, both of them on the
development utterances: a score change of at most 0.01 on the 0 to 10 scale and
a Spearman change of at most 0.001, with the heads unchanged. PROTOCOL.md states
them in one sentence and neither half is optional.

Only the score half is measured here, and it is measured on fifty development
utterances rather than on all of them. `dev50-manifest.json` is every tenth
development utterance of the X4 training store, `dev[::10]`, so these fifty rows
are a sample of the set the rule names and not that set. The baseline is an A0
pass of the same runner over the same rows, which is what makes the comparison
protocol grade. The reports record `spearman_condition_measured` as false.

| option | heads inside 0.01 | worst score change | mean | worst as a share of the score spread |
| --- | --- | --- | --- | --- |
| A1 corrected | 3 of 3 | 1.0362e-06 (accuracy) | 1.53e-07 | 2.4e-07 |
| A3 | 0 of 3 | 4.8642e-01 (fluency) | 1.75e-01 | 8.5e-02 |

A1 passes the score half on these fifty development utterances with four orders
of magnitude to spare: the margin is 9651 times its worst change. That is not
acceptance. Until both halves are measured on the development utterances against
an A0 pass of the same runner, the standing of A1 at the time of this note was
**the score half passed on fifty development utterances, full acceptance
pending**. Both halves were measured on all five hundred rows later the same
day, in `../dev500/`, and both pass, so A1 now meets the rule. The acceptance
rests on that pass and not on the figure in this note, which is a sample of its
rows and one of its two conditions.

A3 misses the score half by between 35 and 49 times the margin on all three
heads. **That rejection is final**, because failing one half of the rule is
enough, so the Spearman half is not measured for A3 and does not need to be.

Both reports come from the same version of the checker and both record that
the
cut of the flat vector into blocks was verified bitwise against the blocks each
npz carries separately, in the option file and in the baseline file.
SCORE-CHECK-GUARD-NOTE.md says why that check replaced a guard on the size of
the difference, and states what did not change about the acceptance criterion.

## The ladder, with the A0 control in the same shape

Six durations in one process, warmup discarded, peak resident per duration, four
threads. The A0 column is new: the committed A0 at 120 s was a single duration
run and could not share a column with a six duration one.

| duration | A0 | A1 corrected | A1 against A0 | A3 | A3 against A0 |
| --- | --- | --- | --- | --- | --- |
| 15 s | 5.144 | 5.177 | +0.034, +0.7 % | 6.109 | +0.965, +18.8 % |
| 30 s | 5.179 | 5.223 | +0.044, +0.8 % | 6.131 | +0.952, +18.4 % |
| 45 s | 5.230 | 5.266 | +0.036, +0.7 % | 6.152 | +0.922, +17.6 % |
| 60 s | 5.278 | 5.330 | +0.053, +1.0 % | 6.174 | +0.896, +17.0 % |
| 90 s | 6.084 | 5.360 | -0.723, -11.9 % | 7.122 | +1.039, +17.1 % |
| 120 s | 7.781 | 5.819 | -1.962, -25.2 % | 8.399 | +0.618, +7.9 % |

Two readings follow, and the first one corrects the shape of the claim this
module has been making about A1.

**The saving is not a constant and it is not a saving at every duration.** Up to
60 s the corrected A1 costs between 0.034 and 0.053 GiB more than the release.
The gain appears at 90 s and is large at 120 s, which are the durations where the
attention table is what fixes the peak. A sentence that says A1 saves a quarter
of the peak is true only of the 120 s call.

**A3 does not reduce the peak. It raises it, at every duration measured.** The
rise is about 0.95 GiB from 15 s to 60 s and 0.618 GiB at 120 s, where the
attention table dominates the total and the quantized weights are a smaller
share of it. The resident set each call already carries before its measured work begins,
averaged over the five durations after the first, is 2.992 GiB under A0 and
3.996 GiB under A3. That gap of 1.004 GiB is the same gap the ladder reports,
seen from the other side. Under A1 the same average is 2.827 GiB, and its series
is the irregular one: 1.654 and 1.767 GiB at the first two durations against
2.997 and 2.958 under A0, which is what a path that never materializes the map
leaves behind.

**Which record each column of that table is.** Added 5 December 2026, because
the card of this module reported 1.958 GiB for the 120 s saving where this table
reports 1.962, and neither document said which record it read. The A0 and A3
columns are `cost-120s-A0-4.json` and `cost-120s-A3-4.json` of this directory.
**The A1 column is `../a1-fixed/cost-120s-A1-4.json`**, which is in another
directory, and a second A1 ladder at four threads exists here as
`cost-120s-A1-4-quiet.json`. The card had read that one.

**Neither is wrong and the third decimal is not real.** Against the quiet
replicate the 120 s saving is 1.958 and the short durations run from 0.009 below
to 0.024 above; against the one tabulated here it is 1.962 and they run from
0.034 to 0.053 above. The two A1 replicates differ by up to **0.053 GiB** across
the six durations, at 30 s, and the difference changes sign with the duration, so
it is not a condition of one record that could be corrected for. The saving at
120 s is **1.96 GiB** and this module should quote two decimals.

The three records were also taken in measurably different machine states, which
is a second reason: swap in use was **297 MiB** for the A0, **972 MiB** for the
quiet A1 and **2,037 MiB** for the A1 tabulated here. A peak taken while the
kernel is reclaiming is a lower bound, so the dirtier record is the one whose
peak is least trustworthy, and at 120 s it is also the one that makes A1 look
better. **And the claim this module had been making about the short durations does not
survive the choice of replicate.** Comparing each short duration against the
replicate spread **at that same duration**, rather than against the largest
spread anywhere:

| duration | A1 against A0, tabulated | A1 against A0, quiet | spread of the two A1 runs |
| --- | --- | --- | --- |
| 15 s | +0.0338 | +0.0065 | 0.0273 |
| 30 s | +0.0440 | -0.0085 | 0.0525 |
| 45 s | +0.0359 | +0.0022 | 0.0336 |
| 60 s | +0.0525 | +0.0242 | 0.0284 |

Against the quiet replicate all four differences are inside the spread. Against
the one tabulated above, three of the four are outside it. So "indistinguishable
up to 60 s" was true of one replicate and false of the other, and the card was
asserting it from the one that gives it.

What both replicates support is only this: at these durations the difference
between A1 and the release is the same size as the disagreement between two runs
of A1, 0.002 to 0.053 GiB against 0.004 to 0.053. A difference of that size is
below what two replicates can resolve, and **two replicates cannot bound that
noise either**. A third and fourth A1 ladder at four threads is what this module
owes before it says anything firmer, and until then the honest statement is
about the resolution of the instrument and not about A1.

Three thread counts were run, so the figures above have company rather than
replicates. At 120 s A0 reads 7.781 at four threads, 7.660 at three and 8.205 at
two, and A1 reads 5.819, 5.850 and 5.824, the first of those from
`../a1-fixed/`. The three A0 replicates at 120 s
committed earlier spread over 0.345 GiB, so the 1.962 GiB gap at 120 s is 5.7
times the spread of the control.

Times are recorded in the products and are not a measurement on this host. For
what it is worth, the corrected A1 is faster than the release at the long
durations, by 18.5 % per minute of audio at 120 s, and A3 is slower at the short
ones, by 21.1 % at 15 s.

## The phases

Peak per phase, trim at every boundary, four threads. The A3 rows are new. The
A0 and A1 rows are repeated from phases-A0.json and a1-fixed for comparison.

| arrangement | duration | xeus | xlsr | phoneticxeus | peak | phase that sets it |
| --- | --- | --- | --- | --- | --- | --- |
| A0 release | 15 s | 5.150 | 4.138 | 5.115 | 5.150 | xeus |
| A0 release | 60 s | 5.184 | 4.195 | 5.177 | 5.184 | xeus |
| A0 release | 120 s | 7.580 | 5.224 | 7.578 | 7.580 | xeus |
| A1 corrected, with E1 | 15 s | 5.168 | 3.038 | 5.140 | 5.168 | xeus |
| A1 corrected, with E1 | 60 s | 5.201 | 3.780 | 5.175 | 5.201 | xeus |
| A1 corrected, with E1 | 120 s | 5.652 | 3.698 | 5.629 | 5.652 | xeus |
| A3, with E1 | 15 s | 5.156 | 3.933 | 5.127 | 5.156 | xeus |
| A3, with E1 | 60 s | 5.334 | 4.504 | 5.178 | 5.334 | xeus |
| A3, with E1 | 120 s | 7.978 | 4.778 | 8.143 | 8.143 | phoneticxeus |
| A3, no E1 | 15 s | 5.183 | 3.945 | 5.150 | 5.183 | xeus |
| A3, no E1 | 60 s | 7.972 | 3.971 | 9.659 | 9.659 | phoneticxeus |

A3 at 120 s is the first arrangement in this module where the phonetic phase and
not the xeus phase sets the peak, and it is above the release by 0.563 GiB.

The A3 arm without the E1 hook was asked for at 15 s, 60 s and 120 s and the
120 s run never produced a figure. It is in the table only for the two durations
that completed, and the next section says why.

## A peak measured while the host is reclaiming is a lower bound

The A3 no E1 run of 15:48 took the host's available memory to zero at the 120 s
duration and earlyoom sent it SIGTERM at 16:00:48, with swap free down to 9.9 %.
It had written 15 s and 60 s into a partial file first, which is kept here as
phases-A3-no-e1-killed.partial.json.

That partial reads 8.410 GiB for the 60 s phonetic phase. The same duration in
the same arm, rerun at 16:04 on a quiet machine, reads 9.659 GiB. The difference
is 1.249 GiB and the direction is the one that matters: while the kernel is
reclaiming, the resident high water mark of a process is held down by the
reclaim, so the figure it reports is smaller than the figure it would have
reached. The partial is kept as evidence of the size of that effect and its 60 s
number is not used anywhere.

phases-A3-no-e1-short.json is the figure that stands, and it was taken with
13.06 GiB available at the start and no foreign process above 1 GiB.

## Every figure here was taken on a quiet machine

Asked and answered, product by product, from the fields the runners write rather
than from the surrounding logs. No run below carried a foreign process above 1
GiB at its start or its end.

| product | window | available at start | at end |
| --- | --- | --- | --- |
| per-utterance A0 | 14:07 to 14:15 | 12.29 | 11.23 |
| per-utterance A1 | 14:15 to 14:23 | 12.16 | 11.35 |
| per-utterance A3 | 14:23 to 14:38 | 12.18 | 11.22 |
| A0 ladder, 4 threads | 14:38 to 14:47 | 11.47 | 9.99 |
| A0 ladder, 3 and 2 threads | 14:47 to 15:10 | 12.98 and 13.21 | clean |
| A3 ladder, 4 threads | 15:10 to 15:19 | 11.91 | 9.22 |
| A3 ladder, 3 and 2 threads | 15:19 to 15:42 | 13.20 and 13.36 | clean |
| A3 phases, with E1 | 15:42 to 15:48 | 13.31 | clean |
| A3 phases, no E1, short | 16:04 to 16:08 | 13.06 | clean |
| fact 4, A1 with E1 | 16:08 | 12.89 | 12.51 |
| fact 4, A1 no E1 | 16:09 | 12.80 | 12.53 |
| score check A1 and A3 | 16:12 to 16:14 | 10.34 | clean |

earlyoom reports the host's state every five minutes and its readings from 14:03
to 15:48 are between 65 % and 99 % available with swap at or above 83 % free. The
only window of pressure in this boot is 15:53 to 16:00, and the only run inside
it is the A3 no E1 run that caused it and died in it. Every figure in the tables
above lies outside that window.

The A1 ladder and the A1 phases in a1-fixed were measured on 18 November between
20:22 and 20:59, when the host reported between 49.7 % and 94.3 % available and
swap between 70.7 % and 83.2 % free. That is far from pressure and no kill
happened, but it was not the same quiet as today's A0 and A3 figures, which ran
with swap at or above 92 % free, so the ladder was remeasured rather than
defended.

## The A1 ladder remeasured, and what the agreement means

`cost-120s-A1-4-quiet.json` is the A1 ladder at four threads taken on 19 November
at 16:56, after a wait for a machine that was free and above a floor of 11.5 GiB
and that reported 13.25 GiB available when the wait ended. It carries
`replicate: quiet machine of 19 November`, so it cannot be confused with the file
it replicates.

| duration | 18 November | 19 November, quiet | difference | vector sha256 |
| --- | --- | --- | --- | --- |
| 15 s | 5.177 | 5.150 | -0.027 | identical |
| 30 s | 5.223 | 5.170 | -0.053 | identical |
| 45 s | 5.266 | 5.232 | -0.034 | identical |
| 60 s | 5.330 | 5.302 | -0.028 | identical |
| 90 s | 5.360 | 5.355 | -0.006 | identical |
| 120 s | 5.819 | 5.823 | +0.004 | identical |

All six vector digests match, so the two ladders measured the same arithmetic and
differ only in what the machine was doing around them. The largest disagreement
is 0.053 GiB.

The direction is the informative part. A peak measured while the kernel is
reclaiming is a lower bound rather than a peak, which this module learned the
hard way from one configuration that read 8.410 GiB under pressure and 9.659 GiB
quiet. If the ladder of 18 November had been suppressed that way, the quiet
remeasurement would read higher. Five of its six readings are lower, by at most
0.053. The reason is that the suppression needs reclaim and reclaim needs the
host near its limit, and A1 at 5.2 to 5.8 GiB on a host with 15.52 GiB never put
it there. The caveat applied to the configurations that crowd the ceiling, A0 at
7.4 to 8.2 and A3 at 8.1 to 9.7, and not to this one. It is withdrawn for the A1
ladder on the strength of the remeasurement rather than on that argument alone.

This also gives the module its first replicate spread for A1 at a fixed thread
count, 0.053 GiB, which is what the no-hook arm uses to judge whether its own
small differences are above the noise.

## Fact 4

Three recordings through the corrected A1, with and without the E1 hook, trim
on, verify once on. Both arms completed and neither failed a reference check.
With the hook, 61.0 s for the three and 46.1 s for the first. Without it, 35.8 s
and 20.9 s. The hook costs time on this path and the corrected option does not
need it to keep the peak down, which is the reading the no E1 ladder is being
asked for.

## What is still owed

The Spearman half of the acceptance rule, on the five hundred utterance
development set, for A1. That pass closed at 19:08 on 19 November and both
halves passed: `../dev500/DEV500-NOTE.md`. The probe recorded in
`../store-probe/` was its precondition, and the pass itself held the release arm
to the X4 store at eleven positions with every reading exactly zero.

HOST-NOTE.md and PER-UTTERANCE-NOTE.md still carry readings that depend on the
superseded A3 figures and have to be rewritten against these.

Two items on this list are now closed. The A1 ladder was remeasured on a quiet
machine and the section above holds the comparison. The arm without the E1 hook
was measured for A0 and A1 under a ceiling of 11 GiB with swap denied, and
results/no-hook-arm/NO-HOOK-NOTE.md holds it: the baseline without the hook does
not complete at 120 s under that ceiling and dies with 137, A1 completes at
5.631 GiB, and the hook adds 0.130 to 0.192 GiB when taken on top of A1 rather
than saving anything, because both work on the same memory.

## Both halves on the fifty rows, as an early reading

Added later on 19 November 2026, in `score-check-A1-both-halves-dev50.json`.

`score_check.py` now takes `--targets` and measures the Spearman half on the
same rows as the score half, from the human scores the manifest carries. The
order of the target columns is read from the manifest and never assumed, and a
manifest that does not declare it is refused, because a correlation computed
against the wrong construct would look like a result.

On these fifty rows, with the targets of the X4 training manifest, the corrected
A1 passes both halves:

| construct | Spearman of the release | Spearman of A1 | change | inside 0.001 |
| --- | --- | --- | --- | --- |
| accuracy | 0.857930 | 0.857930 | 0 | yes |
| fluency | 0.862817 | 0.862817 | 0 | yes |
| prosody | 0.822763 | 0.822763 | 0 | yes |

The change is zero and not merely small, which is worth saying plainly: the
score differences are of order 1e-06 on a 0 to 10 scale, so no pair of
utterances changes places and the rank correlation cannot move. Where the score
half passes by this margin the Spearman half follows, so on this evidence the
second condition adds little for A1. It is still part of the rule and it is
still owed on the full set.

This is fifty of the five hundred development utterances. The standing of A1 is
both halves passed on fifty development utterances, which the five hundred later confirmed
the same two halves over all of them, which `dev500-manifest.json` and the pass
queued behind the remeasured A1 ladder will give. A3 is not measured here: it
fails the score half by between 35 and 49 times the margin and failing one half
is enough.

## What the A0 ladder does to the 8 GiB target

The target of this module is 8 GB and the record carries a table of the release
against it, 7.703 GiB, which is 0.297 GiB under 8 GiB and 0.271 GB over 8 x
10^9. The A0 ladder measured here puts a figure above the target on the board
for the first time: 8.205 GiB at two threads, against 7.781 at four and 7.660 at
three.

Every measurement of the release at 120 s on this host, in one place:

| provenance | GiB |
| --- | --- |
| three replicates, 13 November | 7.372, 7.531, 7.717 |
| by stage, `phases-A0.json` | 7.580 |
| the row in the record, from `a5-cost` | 7.703 |
| this ladder, four threads | 7.781 |
| this ladder, three threads | 7.660 |
| this ladder, two threads | 8.205 |

The spread is 0.833 GiB and the margin the record reports is 0.297 GiB, so the
margin is a third of the spread and its sign is not stable. The release meets an
8 GiB target in seven of these eight measurements and misses it in one, and the
thing that changed in the one is a thread count. This is not a new finding about
the release so much as the existing caveat of this module arriving at a
particular number: the variability of a peak at 120 s here is a few tenths of a
gibibyte, so a margin of that order is not a verdict. The record now says so
beside the table.

The A5 figure of 5.521 GiB is unaffected, being 2.479 GiB under the target.
