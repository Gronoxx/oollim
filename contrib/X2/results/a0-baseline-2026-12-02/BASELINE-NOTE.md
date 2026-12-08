# The A0 baseline of this host, 2 December 2026

Every cost reading of this module taken from today on is compared against this
and not against the figures of the machine of 18 November. The comparability
rule of 1 December requires it, because the memory and the card changed while
the processor did not.

## What was run

Six durations from 15 to 120 s on the fixed recordings of the memory module,
whose sha256 values this run verified before measuring, four threads, one
process per ladder, a 15 s warmup call made and discarded.

Three ladders, one after another and never at the same time:

- `cost-A0.json`, under an 11 GiB ceiling with `MemorySwapMax=0`.
- `cost-A0-b.json`, a replicate of the same conditions.
- `cost-A0-no-ceiling.json`, the same ladder with no ceiling.

## The baseline

Read `cost-A0-b.json` as the baseline. It is the replicate taken under the
standing conditions with the host guard in place.

| audio | seconds | seconds per minute of audio | peak resident |
|---|---|---|---|
| 15 s | 34.64 | 138.54 | 5.156 GiB |
| 30 s | 51.79 | 103.58 | 5.170 GiB |
| 45 s | 71.13 | 94.84 | 5.240 GiB |
| 60 s | 92.25 | 92.25 | 5.303 GiB |
| 90 s | 142.97 | 95.31 | 6.117 GiB |
| 120 s | 200.72 | 100.36 | 8.225 GiB |

The 15 s figure is the outlier of the ladder and not a measurement error: a
fixed cost per call divided by a quarter of a minute of audio is four times the
same cost divided by a minute.

## A0 on this host does not meet the eligibility target of amendment 3

Amendment 3 makes an option eligible if it scores 120 s on CPU within 8 GB. A0
at 120 s peaks at 8,624,080 kB, which is 8.225 GiB or 8.831 GB, and that is over
the target **in both readings of the unit**: over 8 GiB and over 8 x 10^9 bytes.
The other two ladders agree, at 8.866 GB and 8.849 GB.

**The margin has to be weighed against the spread of the reading, because this
module already recorded that a peak margin of a few tenths of a gibibyte is not a
verdict.** That record rests on sixteen measurements on the host of 13 November
which spread 0.607 and 0.802 GiB. Here the three readings at 120 s are 8.225,
8.241 and 8.257 GiB, a spread of **0.033 GiB**, and the margin above 8 GiB is
0.225 to 0.257 GiB, which is 6.9 to 7.9 times that spread. So the verdict
holds on this host by the module's own convention, and it holds in three readings
of three.

The two spreads are not in conflict. The sixteen measurements were taken across
arms of the exploratory trim cell and not as replicates of one condition, which
is the likely reason they are some twenty times wider than three ladders taken
one after another on a quiet machine. Three readings bound a spread weakly and
nothing here is offered as a variance. It is offered as the comparison the rule
requires, which an unqualified "8.225 is over 8.000" would have skipped.

On the previous host this same verdict was ambiguous and the card says so: the
release was measured eight times at 120 s between 7.372 and 8.205 GiB, meeting an
8 GiB target in seven and missing it in one. Three of three here, with the margin
clear of the spread, is a different situation and not a contradiction of it.

The amendment does not say which of the two it means, and here it does not
matter because the figure fails either way. It would matter for an option that
landed between 8 x 10^9 bytes and 8 GiB, which is 7.451 to 8.000 GiB, a window
of 0.590 GB.

**That window is not hypothetical, and the release itself has already landed in
it.** `../a5-cost/a5-cost.json`, measured on 13 November on the host with
15.52 GiB, puts the peak of the release arm at 120 s at 7.703 GiB, which is
8.271 GB. Read as 8 GiB the release met the target there. Read as 8 x 10^9 bytes
it did not. So on one of the two hosts of this contribution the verdict on the
release's own eligibility depends on which reading of "8 GB" is taken, and the
amendment does not say.

**Amendment 3 needs its unit fixed before any option is called eligible**, and
this is the evidence that the need is real rather than pedantic. Fixing it does
not change the verdict on this host, where everything measured fails or passes
in both readings, and it would have changed the verdict on the other one.

**So A1, A2, A4, A5 and A7 are judged against a target the release does not
meet.** The target asks them for a reduction and not for parity, and an option
that merely matches A0 is not eligible.

## The ceiling does not distort the long durations, and this was measured

The peak reaches 8.225 GiB at 120 s. Under cgroup v2 the page cache is charged
to the cgroup, so an 11 GiB ceiling bounds the resident set and the cache
together, and 8.225 GiB beside 5.473 GiB of weights does not fit in 11 GiB.
So the rise in seconds per minute of audio from 60 s to 120 s could have been
the ceiling evicting weights and the process reading them again, rather than
the cost of longer audio.

It is not. The rise is there in all three ladders and it is the same size:

| | 60 s | 120 s | rise |
|---|---|---|---|
| under the ceiling | 95.27 | 102.19 | +6.93 |
| under the ceiling, replicate | 92.25 | 100.36 | +8.11 |
| **with no ceiling** | 92.22 | 99.76 | **+7.54** |

A ladder with no ceiling cannot be evicting anything through a ceiling, and it
rises by as much. The rise belongs to the audio, as attention over a longer
sequence predicts, and the ceiling costs nothing this ladder can measure. The
peaks agree to within 0.03 GiB across the three, and the feature vectors are
identical in all six durations of all three ladders.

## The noise floor, which the ladders ahead need

`cost-A0.json` and `cost-A0-b.json` are the same conditions measured twice. They
differ by up to **4.03 per cent** in seconds per minute of audio, at the 90 s
duration, and by 1.45 to 3.17 per cent elsewhere.

**So an arm that claims a gain under about 4 per cent is not distinguishable
from this baseline with a single replicate.** Any arm whose claimed saving is
smaller than that needs replicates before it is reported as a saving, and the
three ladders here are what that threshold rests on.

## Two conditions recorded rather than assumed

`environment.cgroup_memory_max` reads the real limit of the cgroup. It gives
11811160064 for the two ceiling ladders and `max` for the third. The older
`memory_cap` field says "not set by this process" in all three, which is true
and useless: it reports a cap the process was told about, and a ceiling imposed
from outside is invisible to it. Module X18 lost the ability to explain an
anomaly in its own profile for exactly that reason.

`host_block` and `host_digest` are in `cost-A0-b.json` and
`cost-A0-no-ceiling.json`. They are absent from `cost-A0.json`, which ran before
the cost ladder called the host guard at all.

## What is not clean about this run

The second and third ladders started while the load average still carried the
ladder that had just finished, 1.44 and 4.07 at their first lines. No other job
was running, and the three ladders agree to within 4 per cent, which is the
evidence that it did not bite. It is recorded because the rule is that a cost
measurement runs on a quiet machine, and a load average of 4.07 is not what a
quiet machine reads, whatever the cause.

In `a0-baseline.log` the lines around each ladder, which say when it started,
when it ended and what the machine's load was, were typed in the language this
work was discussed in and are given in English. Nothing a program printed is
touched.

## Figures derived here

Added at 12:46 on 5 December 2026. The records of this directory store
`peak_resident_gib`, which is gibibytes, and this note quotes gigabytes, because
the target of amendment 1 is stated in GB. The factor is 2^30/10^9, which is
1.073741824:

- 8.831 GB: `cost-A0-b.json` at 120 s reads 8.2246 GiB
- 8.866 GB: `cost-A0.json` at 120 s reads 8.2572 GiB
- 8.849 GB: `cost-A0-no-ceiling.json` at 120 s reads 8.2410 GiB

One thing about the third reading that this note did not say and that the census
of 5 December now does. Its arm was run without a ceiling, and the record
carries no `cgroup memory.swap.max`, so whether the process could swap is not
recorded. A peak measured with swap permitted is a lower bound and not a peak,
which is why `../rung-120s-spread-2026-12-05/` keeps a reading like this one out
of its headline tier and reports it in a second tier instead. The three readings
here agree to 0.035 GB, which is evidence that nothing swapped, and evidence
that a condition held is not a record of it holding.

The three readings are also all of **the other host configuration**, and that is
in the records rather than inferred. `cost-A0-b.json` and
`cost-A0-no-ceiling.json` carry `host_digest`
`82f98147e720227cdfced73c70b68421c6ac085701dc2b604a3c3ee6ed4e2ea6`, which is
configuration 2 and not the `6f52df7545d5ad66` of this host. `cost-A0.json`
carries no host block at all, and its `machine_before` reports 19.93 GiB
available without us on a host whose total is 15.52 GiB, which settles it the
other way. Amendment 14 allows a
memory figure to be paired across the two configurations of this machine, and
only with the retake that measured it: 46 of 46 feature digests identical and
the arm nearest the ceiling at 9.351 GiB against 9.354. It does not allow it for
a time figure, and the seconds in this note are therefore figures for that
configuration and not for this one.
