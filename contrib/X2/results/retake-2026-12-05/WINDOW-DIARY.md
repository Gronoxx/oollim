# The window of 5 December 2026, and every change of state inside it

Kept because a cost figure belongs to the machine it was measured on, and a
machine that changed during the window is two machines unless the change is
written down.

## The window

- Opened 01:31 by the other job on this machine, for two hours, exclusive.
- `MemAvailable` 10.77 GiB measured by that job at the open, against the
  10 GiB floor that `machine.refuse_unless_clean` enforces. A margin of 0.77.
- Retake started 01:31:12, confirmation pass first as the gate.

## What was resident and stayed resident, deliberately

- The graphical environment, idle, holding 485 MiB of the card. No compute
  process on the card.
- The user's browser, about 2.5 GiB across its processes, idle.

Neither was stopped and neither should have been. The figures this retake
replaces were measured on this machine on 18 and 19 November with the desktop
up and idle, and what a retake needs is not an empty machine but the same
machine. The standard the figure has to meet is the runner's own guard, which
refuses under 10 GiB available and samples the paging rate before deciding, and
that guard is what admits or rejects each arm rather than a judgement of mine
about how November looked.

## Changes of state inside the window

| when | what | by whom | size |
|---|---|---|---|
| before the first arm | `/tmp/pytest-of-user/pytest-41` deleted | the other job on this machine | 1.1 GiB of tmpfs released |

That deletion is why the floor was cleared. It happened before the first arm
and not during one. Two other directories of the same suite remain,
`pytest-42` at 22 MB and `pytest-43` at 134 MB, and were offered if the floor
is lost mid-window.

## The periodic event, and how it is handled

The other job on this machine checks a remote pod once an hour on the minute :00, an `ssh`
of two or three seconds. Inside this window that is 02:00 and 03:00. The
protocol's rule, fixed before the window: the start and end of every duration
is in the log, the durations that contained a :00 are computed afterwards, and
only those durations are measured again. A duration that contained the event
and was not redone is not reported.

If that job has to act rather than only read, it warns, and then every
duration overlapping its work is redone.

## What is not in this window

The no-ceiling arm runs only after the other job on this machine confirms nothing of its
own is resident, because it is the one arm of the eight with no `MemoryMax` and
on this host nothing would bound it but the 15.52 GiB installed.

## The guard does not read the load average, and the window opened 96 s after a heavy run

`machine.refuse_unless_clean` reads `MemAvailable` and samples the paging rate.
It does **not** read the load average. The first pass started with a one minute
load average of **2.61**.

**Where that came from is not established, and the first explanation written
here was wrong.** This note first attributed it to the other job's training
of 400 networks, which ended at 01:29:55, decaying. That job then measured
the load itself: 0.83 / 1.17 / 1.29 at 01:30:16 and 0.84 / 1.14 / 1.27 at
01:30:49, with nothing of its own running. So the one minute average was
already at 0.84 twenty three seconds before the reading of 2.61, and the
training was not what pushed it back up.

What is left as a candidate is the work done here. Between 01:30:49 and
01:31:12 the only things that ran were a Python edit of the driver script, a
syntax check of it and the launch itself, all of which are this work's own tool
calls rather than the measurement. An `easyeffects` audio daemon also restarted
at 01:30. **The work that drives the machine is itself load on the
machine**, and that is the part worth carrying forward: while a timed duration
is in flight, the fewer and lighter the commands issued here, the better.

The two confirmation passes read 46.8 s and 40.8 s for the 15 s recording,
**187.4 and 163.2 s per minute of audio**,
against a configuration 1 historical range of 125.5 to 148.0 for the same arm
and duration, and against 135.4 to 140.6 on configuration 2. It is 27 per cent
above anything this host has ever recorded for that pass. It is also the
confirmation pass, whose figures are discarded by design, so nothing rests on
it. Its warmup took 66.3 s against about 37 on configuration 2.

Checked rather than assumed, at 01:34: only the measured process is in state
`R`, `procs_running` is 2 counting the `ps` that read it, and the load averages
seen since are that process and the decay of the refused first attempt. An
`easyeffects` daemon started during the window and is not in state `R`.

The first measured arm therefore starts about five minutes after the training
ended rather than ninety seconds, and A0 has a replicate, so a first arm
slowed by residue would show as a disagreement between A0 and A0-b.

## A problem with prediction 6 as it was written, recorded before the figures exist

Prediction 6 asks that every `seconds_per_minute_of_audio` of the retake be
within 10 per cent of its configuration 2 counterpart. Read across every cost
figure of this module, **configuration 1's own figures vary by much more than
that among themselves**, where configuration 2's window is tight:

| arm | duration | configuration 1 range | n | configuration 2 range | n |
|---|---|---|---|---|---|
| A0 | 120 s | 77.3 to 116.7 | 19 | 99.8 to 102.2 | 3 |
| A1 | 120 s | 63.7 to 97.6 | 5 | 75.4 to 78.8 | 2 |
| A3 | 120 s | 77.4 to 117.5 | 3 | 88.8 to 91.6 | 2 |
| A0 | 15 s | 125.5 to 148.0 | 3 | 135.4 to 140.6 | 4 |

So a 10 per cent band against configuration 2 is narrower than configuration
1's own spread at the same arm and duration, and prediction 6 could fail on
this host's variance rather than on a difference between the hosts.

**Read after the seven arms: that is not what happened, and this paragraph had
the weaker explanation.** Prediction 6 failed on 19 of 40 paired durations and
**18 of the 19 are negative**, from -10.2 to -15.9 per cent. Configuration 1 is
systematically faster than configuration 2 at every duration from 30 s upward
and in every arm, not variable around it. The single positive is the 15 s pass
of the first arm, +13.1 per cent, which is the cold page cache described above.

A systematic one-directional difference of 10 to 16 per cent between two hosts
with the same i5-10400F is a stronger finding than variance and a more useful
one: the standing rule that no time figure of one machine shares a table with
one of another now has a measured magnitude instead of a prudential reason. The prediction
is not changed, because it was committed before the window and a prediction
edited once figures are arriving is not a prediction. If it fails, it is
reported as failed, **with this as the reading of why**: the peaks are what the
eligibility verdict rests on and they are stable to a thousandth across hosts,
while the times on this host have never been stable to 10 per cent.

That configuration 2's window is tighter than configuration 1's whole history
is itself worth saying: it was one quiet evening of consecutive ladders, and
configuration 1's figures were taken across three weeks under conditions that
the records do not all describe.

## The window closed at 03:11, and what ran in it

Ten arms, **53 measured durations**, and one pass that is not a measurement.
The confirmation pass has a duration of its own and is not one of the 53, which
is a distinction this file got wrong until a figure checker counted the runs of
the records instead of the lines of the log.

| arm | ceiling | swap | start | seconds | note |
|---|---|---|---|---|---|
| confirmation | 11G | denied | 01:38:08 | 41 | one duration, a gate, not a figure |
| A0 | 11G | denied | 01:38:49 | 613 | |
| A0-b | 11G | denied | 01:49:03 | 606 | |
| A0-no-e1 | 11G | denied | 01:59:10 | 325 | four durations, by prediction 7 |
| A1 | 11G | denied | 02:04:36 | 540 | |
| A1-b | 11G | denied | 02:13:33 | 516 | |
| A3 | 11G | denied | 02:22:09 | 601 | |
| A3-b | 11G | denied | 02:32:10 | 617 | |
| A0-no-e1 90 s attempt | 11G | denied | 02:42:27 | 107 | SIGKILL, exit 137, no record, as predicted |
| A0-no-ceiling | none | **permitted** | 02:45:26 | 644 | the arm the protocol named |
| A0-no-ceiling-swap-denied | none | denied | 02:57:41 | 599 | not in the protocol, and the reason is below |
| 30 s redo of that arm | none | denied | 03:08:08 | 118 | the hourly rule |

The eight arms the protocol asked for cost 4,148 s of runner time against the
4,463.9 s predicted, which is 7 per cent under. That prediction is stated and
derived in `RETAKE-PROTOCOL.md`, which registered it before the window opened. The two extra arms and the redo
cost a further 1,361 s. The whole window ran 01:31 to 03:11, and the two hours
granted were enough with 20 minutes to spare, which the 43-minute figure the
protocol first carried would not have been.

## The arm the protocol under-specified, which is the result of the night

The protocol fixed `MemoryMax=11G` with `MemorySwapMax=0` for seven arms and
said only "without the ceiling" for the eighth. It did not fix the swap
condition of that eighth arm, and on configuration 2 that omission cost
nothing, because 23.37 GiB of memory meant nothing needed to leave memory. The
record of that arm cannot settle the question either, because
`cgroup_memory_swap_max` did not exist in `environment()` until this morning.

On this host the omission cost half a gibibyte. The arm as named read **7.708
GiB** at 120 s against 8.2572 on configuration 2, and 7.708 is below 8.0000,
which would have put the release arm inside the ambiguity band of amendment 9
and moved an eligibility verdict.

The diagnosis is in the deltas, the peak minus the resident baseline before the
work starts, at 120 s:

| arm | swap | work resident |
|---|---|---|
| configuration 2, no ceiling | not needed | 5.181 GiB |
| configuration 2, ceiling | denied | 5.062 |
| configuration 1, ceiling, tonight | denied | 5.115 |
| **configuration 1, no ceiling, tonight** | **permitted** | **4.403** |

The three arms where swap was denied or unnecessary agree inside 0.12 GiB. The
one where it was permitted, on the host with 8 GiB less, loses 0.78 GiB of
resident work. At 90 s the absolute peak is 6.086 GiB on both hosts, identical,
because at 90 s the footprint fits. The machine had 2.627 GiB in swap when the
arm finished.

So the figure is a lower bound and not a peak, which is a rule this project
already recorded, and the same arm repeated with swap denied and still no
ceiling read **8.209 GiB**, 0.048 below configuration 2 and consistent with
every other arm of the night.

Both records are kept. The first one is the measurement of what happens when a
peak is taken without denying swap on a machine that swaps, and that is a
result about the method rather than an error to be deleted.

**Prediction 4 is reported as failed.** It is failed over the arms the protocol
named, because the arm the protocol named read 7.708. It is not rescued by the
arm that was added afterwards, because a prediction that is judged against a
measurement chosen after the first one disagreed is not being judged at all.
What the added arm establishes is the cause, and the cause is a defect of the
specification rather than a difference between the hosts.

## The hourly rule fired once, and the redo is not comparable to what it replaced

Derived from the log rather than remembered, which matters because remembering
which arm was in the air is exactly how a contaminated figure gets reported as
clean: of the 53 measured durations, **one** contains an hour instant. The 30 s
pass of the swap-denied arm ran 02:59:29 to 03:00:15 and so contains 03:00:00,
when the other job on this machine wakes for a 2 to 3 second check of a remote pod. The
02:00:00 instant fell inside the warmup of the no-E1 arm, which is discarded by
construction.

The redone duration reads **5.364 GiB** against the 5.169 it replaces, which is
0.195 GiB higher, and 0.176 above every other 30 s figure of the night. The
redo is the outlier, not the figure that contained the event.

The likely reason is a defect that this diary's own rule introduced. In a
ladder the 30 s pass is the **second** measured pass, after a 15 s pass. In a
single-duration redo it is the **first** after the warmup, with a different
allocator and page cache state. When the rule was changed from "discard and
repeat the arm" to "repeat only the duration", the cost fell by fourteen
fifteenths and positional comparability was sold to pay for it.

The honest statement is that this 30 s duration has no clean figure. The ladder
figure contained a short event and the replacement is not positionally
comparable, and neither is chosen over the other on the grounds of looking
better. It carries no verdict: eligibility is decided at 120 s, where the three
comparable release replicates read 8.228, 8.240 and 8.209.

A future protocol should either repeat the whole arm or place the redone
duration at the same position in a fresh ladder. Repeating one duration in
isolation measures a different thing.
