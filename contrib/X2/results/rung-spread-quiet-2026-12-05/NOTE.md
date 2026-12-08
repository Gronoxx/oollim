# The quiet window of 5 December 2026: five of seven predictions failed

Written at 18:48 on 5 December 2026, after the six ladders of `PROTOCOL.md` and
against the records they wrote. The protocol and the driver were committed at
17:29, before the first arm ran, and the predictions in it have not been edited
since. Five of the seven are wrong, and the five that are wrong are the ones that
said this morning's measurement was stable.

The protocol of this reading names the other job that shared the machine. In
the version committed before the window ran, words naming that job and this
work are replaced in 4 places there and in 1 place in this note, and the word
naming what that job's cell was for is removed in 1 place in each. No
prediction changed.

## What ran

Six ladders of the six durations, alternating the release and A1, in a window the
other job gave up: it stopped its test suite, its cell on the card,
its training and its half-hourly copy at 17:35 and started nothing until 18:45.
The gate arm, declared not a measurement, ran first and its figures are
discarded. The six ladders then ran from 17:37:52 to 18:45:38, every one exit 0.

Two witnesses that the window was what it claims. Every one of the six records
reports `foreign_processes_above_1_gib` empty before and after every duration.
And the pod watch's hourly connection touched no ladder: the hour gate waited 755
seconds at 17:47 and moved the next ladder to 18:00:25, so 18:00 fell between
ladders, as the design intended.

**The control held.** Within each arm all three replicates wrote the same feature
vector digest at 120 s, sha256 `6a3c5259cd2c` three times for the release and
sha256 `65ff43138456` three times for A1. The replicates differ in cost and not in what
was computed, which is what makes a spread between them a spread and not a
difference of work.

## The readings

Peak resident memory in GiB, by arm and replicate:

| arm | 15 s | 30 s | 45 s | 60 s | 90 s | 120 s |
|---|---|---|---|---|---|---|
| release q1 | 5.159 | 5.158 | 5.226 | 5.278 | 6.027 | 8.126 |
| release q2 | 5.141 | 5.177 | 5.272 | 5.307 | 6.118 | 8.279 |
| release q3 | 5.153 | 5.168 | 5.228 | 5.282 | 6.075 | 8.099 |
| A1 q1 | 5.149 | 5.187 | 5.252 | 5.323 | 5.413 | 5.759 |
| A1 q2 | 5.157 | 5.178 | 5.273 | 5.330 | 5.387 | 5.871 |
| A1 q3 | 5.156 | 5.194 | 5.293 | 5.282 | 5.322 | 5.880 |

At 120 s the release reads 8.099, 8.126 and 8.279, a spread of 0.180 GiB, and A1
reads 5.759, 5.871 and 5.880, a spread of 0.121. The nine pairs of this window
give savings from 2.22 to 2.52 GiB.

## The predictions, scored

| prediction | outcome |
|---|---|
| 1. every new release reading between 8.15 and 8.30 | **failed**, 8.099 and 8.126 are below it |
| 2. the three release readings spread at most 0.10 | **failed**, 0.180 |
| 3. A1 spreads more than the release | **failed**, and the other way round: 0.121 against 0.180 |
| 4. every new pair's saving inside 2.21 to 2.43 | **failed**, the widest pair is 2.52 |
| 5. A1 within 0.06 of the release at 15 to 60 s | **failed**, by 0.005: the worst is 0.065 at 45 s in q3 |
| 6. no arm ended by the ceiling | held, six of six exit 0 |
| 7. the peak does not track memory available before the run | held, -0.21 for the release and -0.03 for A1 |

Prediction 3 is the one worth dwelling on. The existing A1 spread was 0.196
against the release's 0.031, six times larger, and the prediction was that this
is a property of the arm. It is not: in this window the release is the noisier of
the two. Three readings of an arm do not establish how noisy that arm is, which
is the same lesson as prediction 2 arriving from the other side.

## What this does to the published figure

**The saving at 120 s can no longer be quoted as 2.21 to 2.43 GiB.** Over every
comparable reading this module now holds, fourteen of them admitted by the census
of `../rung-120s-spread-2026-12-05/`, the release spans 8.099 to 8.279 and A1
spans 5.759 to 6.001, so the 36 pairs give **2.10 to 2.52 GiB**. That supersedes
the 2.21 to 2.43 of this morning, which was itself the third correction of the
day, and it is wider rather than narrower because the readings that widen it are
the quiet ones.

Nothing qualitative moves. A1 still saves about two and a half gibibytes at
120 s, still meets the 8 GiB target with its worst pooled reading at 6.001 GiB,
and is still the only eligible option. What moves is any sentence that treats the
difference between two readings of this arm as resolvable below a tenth of a
gibibyte.

One downstream figure needs the same correction: the card says the margin by
which A1 clears the target is 58 times the 0.033 GiB spread of the release arm.
With the spread at 0.180 that ratio is about 11, which is still a comfortable
margin and no longer a dramatic one.

## An observation that is not a finding

Looking for the mechanism after seeing the data, the release peak correlates
-0.62 with the swap in use before the run over its six readings, while A1's is
+0.02. That was not predicted, it is six points, nothing corrects for having
looked at several candidates, and it is reported here only so the next window
knows where to look. It is not evidence of anything and no document should quote
it as a cause.

## What is still owed

The mechanism, which this window does not settle. The records rule out the input,
the thread count, the ceiling, the software version, the ladder order and now the
machine's coarse free memory, and the allocator state at the moment the attention
map is allocated remains uninstrumented.

And the number of readings needed is still not known. Three an arm bounded the
spread at 0.180 where three consecutive readings this morning bounded it at
0.031, so the next three could widen it again. A reading of how many are enough
has to come from the readings themselves rather than from a count chosen in
advance, and this note does not pretend six settles it.

## Figures derived here

Every figure above comes from the six records in this directory, read by
`check_figures.py`, and the pooled figures come from the census program named
above.

- 8.099, 8.126 and 8.279, the release at 120 s, and 0.180, their spread
- 5.759, 5.871 and 5.880, A1 at 120 s, and 0.121, their spread
- 2.22 and 2.52, the ends of the saving over the 9 pairs of this window
- 2.10 and 2.52, the ends of the saving over the 36 pairs of all 14 comparable
  readings, with 6.001 the worst pooled A1 reading
- 0.065, the worst difference between the arms at 15 to 60 s, at 45 s in q3
- -0.21 and -0.03, the correlation of the 120 s peak with memory available
  before the run, pooled by arm
- -0.62 and +0.02, the same against swap in use, which prediction 7 did not name
- 8.15, 8.30, 0.10, 0.06, 2.21 and 2.43, the bounds the predictions used, quoted
  from `PROTOCOL.md`
- 0.196, 0.031 and 0.033, the earlier spreads, and 58, the earlier ratio, quoted
  from the card and from `../rung-120s-spread-2026-12-05/`
- 11, the same ratio recomputed as 1.96 divided by 0.180
- the digests `6a3c5259cd2c` and `65ff43138456`, each read from three records
