# Fact 3. Does malloc_trim between the phases change the peak?

The third of the three facts this module was asked for. The question as put was
whether A0 with `malloc_trim` between the phases fits on this host at 90 and
120 s. It does, and so does A0 without it, and the interesting part is what the
trim does and does not move.

## How it was measured

`phase_run.py` with `--trim`, which calls `malloc_trim(0)` at every phase
boundary and reads the resident size on both sides of the call at that boundary.
That pair is the memory the call actually returned, measured within one call,
and it needs no replicate to mean something.

Three replicates per duration in each arm, because the peak question does need
them. The fact 2 note records why: at 60 and 90 s the phase that sets the peak
changes between replicates of the same duration, so a single measurement there
is not a figure about the duration.

The trim arm is proved to have trimmed and not merely to be named: four
boundaries called per call, glibc reporting a release at all four, in every
replicate of every duration.

`trim_control.py` establishes beforehand that the reading can see a return of
hundreds of MiB when there is one, and its own note records that it predicted
the wrong thing about the model. In three synthetic patterns glibc returns the
memory on free and the explicit call finds 0.1 MiB of 375. Inside the model the
call returns gigabytes. A control says what an instrument can see, not what the
subject will do.

## What the trim returns

Per call, summed over the four boundaries, in GiB:

| duration | returned, per replicate | mean |
|---|---|---|
| 60 s | 5.964, 6.098, 5.947 | 6.003 |
| 90 s | 5.881, 6.206, 6.267 | 6.118 |
| 120 s | 5.724, 6.051, 5.730 | 5.835 |

And the resident floor at the boundaries falls by that much again, which is the
same thing seen from the other side:

| duration | floor without the trim | floor with it | fall |
|---|---|---|---|
| 60 s | about 3.01 | 0.855 | 2.12 to 2.18 per phase |
| 90 s | 1.76 to 2.72 | 0.51 to 0.64 | 1.73 to 2.14 per phase |
| 120 s | 2.64 to 2.90 | 0.34 to 0.53 | 2.42 to 2.60 per phase |

So there was between 1.7 and 2.6 GiB of heap the process was not returning
between phases, and the trim returns it. The fact 2 note said this premise was
unmeasured, which was right, and an earlier message of mine went further and
called the premise weak, which was not: it read a synthetic control as a
prediction.

## What the trim does to the peak

| duration | peak without | peak with trim | difference | against the spread | by order |
|---|---|---|---|---|---|
| 60 s | 5.210 | 5.170 | -0.040 | 0.90 times, not decidable | 9 of 9 pairs, disjoint |
| 90 s | 5.546 | 5.527 | -0.019 | 0.07 times, not decidable | 5 of 9 pairs, overlapping |
| 120 s | 7.540 | 7.206 | -0.334 | 0.97 times, not decidable | 9 of 9 pairs, disjoint |

Two readings, reported together because they do not agree and the disagreement
is the honest state of the measurement.

By the convention of `eligibility-cross.json`, a difference smaller than the
spread it rests on is not a verdict, and all three differences are inside the
spread. At 120 s it is 0.97 of the spread, which is as close to the line as a
figure can sit without crossing it.

By the order of the values, which does not use the spread, at 60 and 120 s every
trimmed peak is below every untrimmed one, nine pairs out of nine, with the two
sets disjoint. For two labelled groups of three there are twenty ways to split
six values and exactly one puts all of the first group below all of the second,
so complete separation in a stated direction has probability one in twenty under
random ordering. At 90 s the sets overlap and the order says nothing.

The two readings are not in conflict about the facts, only about what three
measurements license. The spread at 120 s is 0.345 GiB and is driven by the
untrimmed arm, whose peaks run 7.372 to 7.717, while the trimmed arm runs 7.126
to 7.302. A spread estimated from three values is a poor estimate, and the
convention takes the larger of the two arms' spreads, which is the untrimmed
one.

## The answer to the question as it was put

At 90 and 120 s A0 fits on this host with the trim and without it. Every
replicate of both arms completed. Without the E1 hook, 120 s does not complete
at all, which is recorded in `cost-without-e1.json`, so the hook and not the
trim is what makes the duration reachable.

The trim does not help the target. The target is about the peak of a scoring
call, the peak is set inside a phase, and the trim acts at the boundaries
between phases. The largest effect on the peak that these runs can show is
0.334 GiB at 120 s, and even taken at face value it does not change the standing
of A0 against 8 GB under either reading of the unit.

The trim does something else, and it is not small. It holds the resident floor
of a long-lived process at about 0.5 GiB instead of about 2.8, and returns
around 6 GiB per call. Nothing in the target asks for that, and a pass over the
corpus through `extract_option.py` does, which is why that runner already has a
`--trim` flag. What this measures is the size of what that flag buys.

## What would decide the 120 s cell

More replicates, and nothing else. The difference sits at 0.97 of the spread
with three measurements per arm. The cost is about eight minutes per replicate
per arm at that duration. Not spent, because a choice to spend it is a choice
made after seeing the figure it would decide, and that is a decision for the
card and not for the run.

## The host

These figures were measured on one host. The times do not transfer to other
hardware and the comparison between options is relative to this host. The peaks
depend less on the hardware and are recorded the same way. The hardware and
what it changes for this module are in `contrib/X2/results/HOST-NOTE.md`, with
the block itself in `contrib/X2/results/HOST.json`.
