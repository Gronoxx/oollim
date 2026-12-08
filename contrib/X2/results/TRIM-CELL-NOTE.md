# The trim cell: does malloc_trim change the peak of the whole call?

AMENDMENT-6 fixed this before it was run: eight replicates per arm, A0 only,
120 s only, with and without `malloc_trim` at every phase boundary, every
replicate reported, labelled exploratory and outside the rule that picks the
default lower-cost profile. The quantity is the peak of the whole call, measured
with no probes, which is the quantity the eligibility question is about.

## The answer

| arm | n | min | max | mean | spread |
|---|---|---|---|---|---|
| without the trim | 8 | 7.401 | 8.008 | 7.705 | 0.607 |
| with the trim | 8 | 7.496 | 8.298 | 7.763 | 0.802 |

The difference of means is +0.058 GiB, that is the trim arm marginally higher,
against a spread of 0.802. By the convention of `eligibility-cross.json` that is
0.07 of the spread and not decidable. By the order of the values, 29 of the 64
pairs favour the trim, which is 45 per cent and is what two samples drawn from
the same thing look like.

So the trim does nothing to the peak of a scoring call. It is not that the effect
is small: there is no effect to measure, under either reading, with eight
replicates per arm.

## Why this needed a different measurement from fact 3

Fact 3 measured the same arms with `phase_run.py`, which resets the high-water
mark at every phase boundary so each phase can be attributed. There every
trimmed peak sat below every untrimmed one at 60 and 120 s, nine pairs of nine,
disjoint. Here, measuring the whole call, the arms overlap and the trim arm's
mean is the higher of the two.

Both are correct measurements of different quantities. The phase figure is the
maximum over the phases with the mark reset three times, which is a lower bound
on the peak of the call and excludes what the trim acts on and what it does not.
The eligibility question is about the peak of the call, so the whole-call figure
is the one that answers it, and the reason for changing the method was recorded
in AMENDMENT-6 before these runs rather than after seeing them.

## The sensitivity question, answered from the other side

What would it mean if the spread fell to the 0.075 GiB that three runs of
12 November showed at this duration? which would have meant
the first four replicates were affected by something the machine guard now
excludes.

It did not fall. Restricted to the twelve replicates whose machine conditions
were recorded, which is a subset defined by a condition and not by the figures,
since the guard was written after the first two of each arm:

| arm | n | mean | spread | paging | memory available without the run |
|---|---|---|---|---|---|
| without the trim | 6 | 7.705 | 0.344 | 0 pages/s | 13.11 to 13.60 GiB |
| with the trim | 6 | 7.718 | 0.476 | 0 pages/s | 13.25 to 13.55 GiB |

No paging at all, more than 13 GiB free of this process, no foreign process
above 1 GiB, and the spread is still 0.344 and 0.476 GiB. The difference of
means is +0.013 GiB, which is 0.03 of the spread.

So the first four replicates were not anomalous, and the three runs of 12
November that spanned 0.075 GiB were. No cause is proposed for that: the machine
was rebooted between them, and nothing about it was measured.

What does follow, and it bears on every peak figure in this module: the
variability of this measurement at 120 s is a few tenths of a gibibyte and not a
few hundredths. Any margin of that order is not a verdict, which is what the
convention already says and what three runs made look safer than it is.

## The host

These figures were measured on one host. The times do not transfer to other
hardware and the comparison between options is relative to this host. The peaks
depend less on the hardware and are recorded the same way. The hardware and
what it changes for this module are in `contrib/X2/results/HOST-NOTE.md`, with
the block itself in `contrib/X2/results/HOST.json`.
