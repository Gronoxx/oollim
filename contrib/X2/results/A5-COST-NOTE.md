# What arm A5 costs, and what it does to the peak

Item 5 of the queue, on a machine the guard declared clean. Six durations and
three windows, plus a control window longer than any recording, each duration
measured in one process with the release memory hook installed.

## The peak does not grow with the recording

Peak resident memory, GiB.

| window | 15 s | 30 s | 45 s | 60 s | 90 s | 120 s |
|---|---|---|---|---|---|---|
| 5 s | 5.485 | 5.530 | 5.514 | 5.566 | 5.522 | 5.521 |
| 10 s | 5.559 | 5.560 | 5.561 | 5.576 | 5.576 | 5.563 |
| 20 s | 5.629 | 5.665 | 5.741 | 5.694 | 5.710 | 5.710 |
| the release | 5.693 | 5.774 | 5.819 | 5.836 | 6.677 | 7.703 |

That is the arm doing what a fixed window is for, measured rather than argued.
With a 5 s window the peak of a 120 second recording is the peak of a 15 second
one, 5.52 GiB either way, while the release rises from 5.69 to 7.70. It is
consistent with the submodule measurement, where the per-layer transient grows
as the square of the duration: fixing the duration fixes that term, and what
remains is the floor.

Time per call follows, in seconds: at 120 s, 93.0 with a 5 s window, 96.5 with
10 s, 103.1 with 20 s, against 172.0 for the release. The phase that sets the
peak is the xeus phase under every window, as it is for the release.

So at 120 s, against the release: 28.3 per cent off the peak and 45.9 per cent
off the time, with a 5 s window.

## The control

A window longer than any recording gives one window per block, drops no frame,
and returns the release's features. Measured, not assumed: identical to the bit,
largest difference 0.0, with a one-bit probe required to register before any
verdict was given.

## Against the target, as arithmetic and not as a conclusion

PROTOCOL.md line 15 fixes the target at a 120 second recording within 8 GB, and
neither it nor AMENDMENT-3 says whether GB is 10^9 or 2^30.

| | GiB | GB | against 8 GiB | against 8 x 10^9 |
|---|---|---|---|---|
| A5, 5 s window | 5.521 | 5.928 | -2.479 | -2.072 |
| A5, 10 s window | 5.563 | 5.973 | -2.437 | -2.027 |
| A5, 20 s window | 5.710 | 6.131 | -2.290 | -1.869 |
| the release | 7.703 | 8.271 | -0.297 | +0.271 |

By cost alone, A5 is inside the target under both readings of the unit, with a
margin of about two gigabytes, where the release is inside it under one reading
and outside under the other.

The second open question of `eligibility-cross.json`, the provenance of the
120 s figure, does not separate the windows here. These six durations were
measured in one process, so they carry whatever the earlier durations left, and
the first duration of that process reads 5.485 GiB against 5.521 for the last.
The accumulation over a whole process is 0.036 GiB, so a measurement in a fresh
process could differ by no more than that. That is an argument from the figures
in this table rather than a second measurement, and it is the reason the
provenance question has no force for this arm while it had force for A0 and A1.

No conclusion about the default lower-cost profile is drawn here. That rule
turns on eligibility, which includes the change in correlation, and the
correlation of A5 is not measured yet. The two open questions, the unit and the
provenance, are with the people who own the card.

## What is not measured

The accuracy. The whole value of these savings depends on what the windows do
to the scores, and by the counts already in the card that rests on 832
recordings at a 5 s window, 79 at 10 s and one at 20 s. A window that changes
nothing cannot cost anything in correlation either, so the 20 s window is close
to free in both directions and the 5 s window is where the question lives.

## The host

These figures were measured on one host. The times do not transfer to other
hardware and the comparison between options is relative to this host. The peaks
depend less on the hardware and are recorded the same way. The hardware and
what it changes for this module are in `contrib/X2/results/HOST-NOTE.md`, with
the block itself in `contrib/X2/results/HOST.json`.
