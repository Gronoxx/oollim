# The ladders of 2 December 2026, and what they settle

Measured against `../a0-baseline-2026-12-02/cost-A0-b.json`, on the host of
`HOST-2026-12-01.json`, four threads, under the 11 GiB ceiling with
`MemorySwapMax=0`, one ladder at a time and never two at once.

## Only three arms could be measured, and that is a fact about the code

`cost_run.py` applies A0, A1 and A3. It refuses A2, A4, A5 and A7 with "is not
applied by this script", because those four are declared in `options.py` and
have no implementation. The refusal is the runner working: it will not produce
figures that belong to the unmodified release and call them an arm.

So the selection of amendment 3 can be decided today between A0, A1 and A3, or
it waits for four arms to be written. Nothing here chooses that.

## A1 is the only eligible arm

| | A0 baseline | A1 | A1 replicate |
|---|---|---|---|
| 60 s | 92.25 s/min, 5.303 GiB | 81.73, 5.287 | 80.01, 5.308 |
| 90 s | 95.31, 6.117 GiB | 79.10, 5.367 | 77.23, 5.412 |
| 120 s | 100.36, **8.225 GiB** | 78.77, **5.850** | 75.44, **6.042** |

At 120 s A1 peaks at 6.281 GB and 6.488 GB, inside the 8 GB target of amendment
3 **in both readings of the unit and in both ladders**, where A0 is outside it in
both. The target asks for a reduction and A1 delivers one.

Its peak also stops climbing with duration. A0 goes from 5.303 to 8.225 GiB
between 60 s and 120 s. A1 goes from 5.287 to 5.850.

**What this does not settle.** Eligibility in amendment 3 needs the memory
target *and* equivalence to A0 on every measure in every group. The feature
vectors of A1 differ from A0 at all six durations, which is expected of a
different attention kernel and is not in itself disqualifying, but the
equivalence test is a separate measurement and it has not been run here.

## A3 moves memory the wrong way

| | A0 baseline | A3 | A3 replicate |
|---|---|---|---|
| 60 s | 92.25 s/min, 5.303 GiB | 89.52, 6.310 | 85.01, 6.411 |
| 90 s | 95.31, 6.117 GiB | 89.26, 6.964 | 83.44, 7.061 |
| 120 s | 100.36, 8.225 GiB | 91.58, **9.010** | 88.78, **9.014** |

Dynamic int8 quantization of the linear layers raises the peak by about 1 GiB
across the ladder, and at 120 s it reaches 9.674 GB, outside the target and
worse than the release it was meant to shrink. It does buy time, 8.7 and 11.5
per cent at 120 s in the two ladders, but the criterion of amendment 3 is
memory. Both ladders agree on the memory and they are 3.1 per cent apart on the
time at 120 s, which is inside the noise floor of 4.03 per cent.

## The arm without E1 cannot reach 90 s under the ceiling, and that is the result

| audio | without E1 | with E1 |
|---|---|---|
| 15 s | 135.43 s/min, 5.145 GiB | 138.54, 5.156 GiB |
| 30 s | 98.59, 5.170 GiB | 103.58, 5.170 GiB |
| 45 s | 89.79, **6.648 GiB** | 94.84, 5.240 GiB |
| 60 s | 88.05, **9.354 GiB** | 92.25, 5.303 GiB |
| 90 s | killed by the ceiling | 95.31, 6.117 GiB |
| 120 s | not reached | 100.36, 8.225 GiB |

The arm without the hook is the faster of the two at every duration it reaches,
by 2.2 to 5.3 per cent, which is what not releasing memory between phases buys.
That is the trade E1 makes: it spends a few per cent of time to keep the peak
from climbing, and without it the ladder cannot finish at all.

Up to 30 s the two are indistinguishable. From 45 s the peak without the hook
climbs away, and at 90 s it passes the ceiling. The kernel names the cause:
`constraint=CONSTRAINT_MEMCG`, `anon-rss:11508612kB` at the kill, inside the
run's own scope, while `earlyoom` recorded the machine 78 per cent free. It was
the cgroup limit and not the machine.

**The two long durations are left unmeasured on purpose.** The ceiling holds its
value by the rule in force, and a run without one would climb toward 20 GiB and
put another job's work on this machine at risk. `durations_missing` carries
that reason in the file. A partial ladder with a recorded reason is worth more
than a complete one measured under conditions the rest of the ladder does not
share.

## What is missing from this directory

The second ladder of the arm without E1. The queue was stopped between runs, so
no measurement was lost, and the four durations of the first ladder stand.

## A label defect in two of these files

`cost-A1.json` and `cost-A3.json` carry `arm: "the release with E1 applied"`,
which describes the base and not the option. The field was corrected afterwards
and the replicates show the corrected form. In the two older files, `option`,
`applied` and `mechanism` are the fields to read.

## Figures derived here

Added at 12:45 on 5 December 2026. Every figure of this note that no record
carries is the same figure in the other reading of the unit, and the conversion
is the one thing this note does to its records.

The records store `peak_resident_gib`, which is gibibytes, and this note quotes
gigabytes, because the target of amendment 1 is stated in GB. The factor is
2^30/10^9, which is 1.073741824:

- 6.281 GB: `cost-A1.json` at 120 s reads 5.8500 GiB
- 6.488 GB: `cost-A1-b.json` at 120 s reads 6.0424 GiB
- 9.674 GB: `cost-A3.json` at 120 s reads 9.0096 GiB. The second A3 ladder,
  `cost-A3-b.json`, reads 9.0142 GiB, which is 9.679 GB, and this note quotes
  the first

That both units appear in this module is not tidiness. Amendment 9 exists
because a figure in the band between the two readings of 8 is above the target
in one unit and below it in the other, so a figure here is only readable with
the unit beside it.
