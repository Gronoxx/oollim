# A1 remeasured after the attention fix

Every A1 figure taken before 18 November 2026 measured an option that never
reached the xeus forward. `A1-A3-SUPERSEDED.md` lists them. PyTorch binds
`forward_call` before it runs the pre-hooks, so an instance whose forward is
replaced inside its own pre-hook runs the forward it was called with, and the
release path frees the encoder after one forward, so the replacement never ran.
The fix changes each attention from the pre-hook of the module above it. These
are the figures of the corrected option.

## The receipt, read before the numbers

The phase runner counts the instances it changed per block, on every call:

    15 s  patched  xeus 19  xlsr 0  phoneticxeus 19
    60 s  patched  xeus 19  xlsr 0  phoneticxeus 19
    120 s patched  xeus 19  xlsr 0  phoneticxeus 19

The first line is the first measured call, so the nineteen xeus attentions were
on the scaled dot product path from the first utterance and not from the second.
The xlsr block is zero because its attention is a transformers class that A1
does not name, which is the refusal working and not a miss.

The cost runner gives the same thing by its own arithmetic: `patched` 266 over
seven calls, 38 per call, `already_patched` 266, `refused` 0, `models_walked`
28, and from the E1 guard `attention_forwards` 266 with `retained_after_e1` 0.
The 266 that read as already patched are the same 266 seen a second time by
their own pre-hook, each one already carrying the change when its forward was
about to run, which is the proof stated from the other side.

## The peak by phase, three durations in one process, with the trim

Same runner and same shape as the committed A0, so this table is the comparison
that holds. Peak in GiB.

| option | 15 s xeus | 60 s xeus | 120 s xeus | 120 s phoneticxeus | sets the peak |
|---|---|---|---|---|---|
| A0, the release with E1 | 5.150 | 5.184 | 7.580 | 7.578 | xeus at all three |
| A1 as measured before the fix | 5.142 | 5.170 | 7.780 | 5.678 | xeus, phoneticxeus, xeus |
| A1 corrected, with E1 | 5.168 | 5.201 | 5.652 | 5.629 | xeus at all three |
| A1 corrected, without E1 | 5.169 | 5.198 | 5.653 | 5.635 | xeus at all three |

At 120 s the corrected option takes 1.928 GiB off the xeus phase, 25.4 per
cent, and 1.949 GiB off the phonetic phase, 25.7 per cent. The option that was
measured before took 1.900 GiB off the phonetic phase and nothing off xeus, and
that is the whole mechanism: the phonetic attention reads a flag inside its own
forward, so setting the flag was enough and that block was always being saved,
while the xeus attention of this release has no flag and needed its forward
replaced, which is exactly the half that never happened.

## The peak and the time by duration, the corrected option

Six durations in one process, the peak reset before each one.

| s | peak 4 threads | peak 3 | peak 2 | seconds 4 | seconds 3 | seconds 2 |
|---|---|---|---|---|---|---|
| 15 | 5.177 | 5.171 | 5.172 | 32.0 | 33.6 | 37.0 |
| 30 | 5.223 | 5.203 | 5.202 | 43.3 | 46.5 | 54.1 |
| 45 | 5.266 | 5.298 | 5.281 | 55.1 | 60.9 | 73.5 |
| 60 | 5.330 | 5.381 | 5.328 | 67.7 | 76.6 | 94.7 |
| 90 | 5.360 | 5.394 | 5.368 | 96.2 | 111.1 | 141.6 |
| 120 | 5.819 | 5.850 | 5.824 | 128.6 | 150.4 | 195.2 |

The peak is flat from 15 to 90 s, within 0.23 GiB, and rises 0.46 GiB at 120 s.
With A0 the same jump between 60 and 120 s is 2.40 GiB in the phase runner. So
the scaled dot product path removes about four fifths of the transient and does
not remove all of it.

## What this table does not say

The six durations are measured in one process here, and the committed A0 and A1
at 120 s were single-duration runs of their own, 7.731 and 7.667 GiB for A0 and
7.456 to 7.573 for A1. Two provenances cannot be put in one column, so the
ladder above had no A0 control of its own shape when it was written.

Both owed figures landed later the same day and are in `../a1a3-redo/` with
`A1A3-REDO-NOTE.md`.

The A0 ladder at the same six durations, in one process, reads 5.144, 5.179,
5.230, 5.278, 6.084 and 7.781 GiB at four threads. Against it the corrected A1
costs between 0.034 and 0.053 GiB more up to 60 s, and saves 0.723 GiB at 90 s
and 1.962 GiB at 120 s, which is 25.2 %. Those A1 figures were remeasured on a
quiet machine on 19 November, in `../a1a3-redo/cost-120s-A1-4-quiet.json`, where
the ladders agree to within 0.053 GiB with identical vector digests. Read
against that remeasurement the cost up to 60 s falls inside the replicate
spread, so the two are indistinguishable there, and the savings become 0.729 and
1.958 GiB. So the saving is not a constant and it
is not a saving at every duration: it appears only where the attention table is
what fixes the peak. A sentence that says A1 saves a quarter of the peak is true
of the 120 s call and of no shorter one.

The agreement of the corrected option with A0 on scores was the other owed
figure, and it is the one the protocol accepts on. The identity proof of 18
November shows the per-call and the persistent path of the corrected A1 agreeing
to the bit, which says the two paths apply the same option and not that the
option agrees with the release. The score check does say that, on a sample of
the rows the rule names: three heads of three inside the 0.01 margin, against an
A0 pass of the same runner, worst change 1.0362e-06 on accuracy, which the
margin exceeds by a factor of 9651. The rows were the fifty of
`dev50-manifest.json`, every tenth development utterance, with the Spearman half
unmeasured, so the standing of the option at that point was the score half on a
sample and not acceptance.

Both conditions were measured on all five hundred development utterances later
the same day, in `../dev500/` with `DEV500-NOTE.md`: three heads of three inside
0.01 with a worst change of 1.5120e-06, and a Spearman change of exactly zero on
all three constructs against a margin of 0.001. **The corrected A1 meets the
acceptance rule.** A3 was checked at the same time as the sample and misses the
score half on all three heads by between 35 and 49 times the margin.
