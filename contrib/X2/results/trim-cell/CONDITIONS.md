# The four replicates measured before the guard existed

Amendment 6 fixed eight replicates per arm. Four were measured on the night of
13 November 2026 and the run was then suspended, because another project's work
started on the same machine. These four are kept, and the conditions they were
taken under are recorded here rather than assumed to be the same as the rest.

## What was measured

| replicate | arm | started | ended | peak GiB | seconds |
|---|---|---|---|---|---|
| 1 | without the trim | 01:30:42 | 01:34:24 | 7.401 | 173.0 |
| 1 | with the trim | 01:34:24 | 01:38:20 | 8.298 | 176.5 |
| 2 | without the trim | 01:38:20 | 01:42:38 | 8.008 | 186.3 |
| 2 | with the trim | 01:42:38 | 01:47:02 | 7.496 | 191.3 |

A fifth, replicate 3 without the trim, started at 01:47:02 and was stopped by me
before it wrote anything. Its log is kept as the interrupted one.

## The conditions, as far as they are known

These four finished at 01:47:02 and the other project's first process appeared at
about 01:49, so none of them overlapped it. That is the one thing that is known
cleanly, from the process start times and the run logs.

What is known and was not controlled:

- The machine had been rebooted about an hour before, so the page cache was
  colder than on the runs of 12 November, and warming through the sequence.
- Swap was already in use. The reading was not recorded at the time, which is
  the gap the guard now closes, and a measurement taken minutes later showed
  about 1.4 GiB in use.
- No reading of MemAvailable or of foreign processes was recorded per run,
  because nothing recorded them until the guard was written.

## The open point

The spread inside an arm is 0.607 GiB without the trim and 0.802 with it. The
four runs of 12 November that measured the same quantity at the same duration
had a spread of 0.075 GiB. That is an order of magnitude, and no cause for it is
proposed here. The reboot, the colder cache and the swap already in use are all
candidates and none of them is measured.

If the eight replicates per arm, measured with the guard satisfied, come back
with a spread of the order of 0.075 GiB, then these four were affected by
something the guard now excludes. That is reported as a sensitivity, with both
sets shown, and not as a reason to delete them.

## What the four say, and what they do not

They do not decide anything: two measurements per arm, and the arms overlap.
What they do show is that the whole-call peak does not separate the two arms the
way the phase runs did, where every trimmed peak sat below every untrimmed one.
Here the highest of the four is a trimmed one. That is the reason the method was
changed before these runs rather than after, and it is recorded in
`AMENDMENT-6.md`.
