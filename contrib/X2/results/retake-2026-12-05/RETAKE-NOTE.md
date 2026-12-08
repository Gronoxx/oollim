# The eight configuration 2 cost records, retaken on configuration 1

5 December 2026, 01:31 to 03:11. The machine ran nothing else for those two
hours, which is the condition a cost figure needs and the reason the window is
recorded here.

## Why this was done

Every memory figure of amendment 9 came from a host that no longer exists in
this project. Between 1 and 4 December the machine carried an RTX 5060 Ti with
23.37 GiB of memory, digest `82f98147`, and eight cost records were measured
there. The card came back on 4 December to the GTX 1660 SUPER with 15.52 GiB,
digest `6f52df75`, which is the host of the other fifty cost figures of this
module and of `results/HOST.json`.

The eligibility verdict of amendment 9 compares a measured peak against an
**absolute** target of 8 GB. A table whose rows come from two hosts invites the
reader to ask whether the verdict is a property of the software or of the
machine, and the answer cannot be argued. It has to be measured.

The seven predictions were written into `RETAKE-PROTOCOL.md` and committed, and
`retake_verdict.py` was written and committed, **before any figure of this
window existed**. The verdict program's own self-check plants nine violations
and requires each to be caught.

## What the retake establishes

**The peaks are a property of the software and the cgroup, not of the installed
memory.** This is the result the module needed, and it is strong:

- **46 of 46 `vector_sha256` digests are identical** across the two hosts. Had
  one differed, no figure of one host could be compared with a figure of the
  other, and the retake would not be a retake.
- The release arm at 120 s reads **8.228, 8.240 and 8.209 GiB** here against
  **8.257, 8.225 and 8.241** there, on a host with 7.85 GiB less memory.
- The arm closest to the ceiling, A0 without E1 at 60 s, reads **9.351**
  against **9.354**, a difference of three thousandths at 85 per cent of the
  ceiling.
- A3 at 120 s reads **8.996 and 9.160** against **9.010 and 9.014**, so A3
  stays above the 8.0000 GiB target on both hosts.
- A1 at 120 s reads **5.805 and 6.001** against **5.850 and 6.042**, so A1
  stays below 7.4506 GiB, the lower edge of the ambiguity band, on both hosts.

**Therefore the eligibility verdicts of amendment 9 hold on the host of every
other figure in this module, under both readings of the 8 GB unit.** A1 is
eligible and A3 is not, whether 8 GB means 8 GiB or 8 x 10^9 bytes, and whether
the figure comes from the host with 15.52 GiB or the one with 23.37.

`PEAKS-SIDE-BY-SIDE.md` holds every paired duration and is generated from the
records.

## Prediction by prediction

| # | prediction | result |
|---|---|---|
| 1 | every `vector_sha256` matches its counterpart | **held**, 46 of 46 |
| 2 | A1 at 120 s stays under 7.4506 GiB | **held**, 5.805 and 6.001 |
| 3 | A3 at 120 s stays above 8.0000 GiB | **held**, 8.996 and 9.160 |
| 4 | the release arm at 120 s stays above 8.0000 GiB | **FAILED**, one of three replicates read 7.708 |
| 5 | no peak reads higher than its counterpart by more than 0.1 GiB | **FAILED**, 2 of 46 pairs |
| 6 | every rate is within 10 per cent | **FAILED**, 23 of 46 rates |
| 7 | the A0 arm without E1 again loses 90 s and 120 s | **held**, SIGKILL at 02:44, exit 137, no record |

Four of seven held as written. `verdict.json` carries the machine readable
result. A failed prediction does not change the program's exit status, because
a program that fails when a prediction fails would make a reader prefer the
predictions that pass.

## Prediction 4 failed, and the cause is a defect in the protocol

The protocol fixed `MemoryMax=11G` with `MemorySwapMax=0` for seven arms and
said only "without the ceiling" for the eighth. **It did not fix the swap
condition of that eighth arm.** On configuration 2 the omission cost nothing,
because 23.37 GiB meant nothing needed to leave memory. The configuration 2
record cannot settle the question either, because `cgroup_memory_swap_max` was
not read by `environment()` until the morning of 5 December.

On this host the omission cost half a gibibyte. The arm as named read **7.708
GiB** at 120 s against 8.241, and 7.708 is below 8.0000, which places the
release arm inside the ambiguity band of amendment 9 and moves a verdict.

The diagnosis is in the delta, the peak minus the resident baseline before the
work begins, at 120 s:

| arm | swap | work resident at 120 s |
|---|---|---|
| configuration 2, no ceiling | not needed | 5.181 GiB |
| configuration 2, under the ceiling | denied | 5.062 |
| configuration 1, under the ceiling | denied | 5.115 |
| **configuration 1, no ceiling** | **permitted** | **4.403** |

The three arms where swap was denied or unnecessary agree inside 0.12 GiB. The
one where swap was permitted, on the host with less memory, holds **0.66 to 0.78
GiB less resident work** than those three. At 90 s the absolute peak is **6.086
GiB on both hosts, agreeing to within 0.00005 GiB**, because at 90 s the
footprint fits without swapping. The two are not bit identical and the note said
identical until a checker read the records. The machine
held 2.627 GiB in swap when the arm ended.

So that figure is a lower bound and not a peak. The same arm was then run again
with **no ceiling and swap denied**, which is the condition configuration 2
measured in effect, and read **8.209 GiB**, 0.032 below its counterpart and
consistent with every other arm of the night.

**Prediction 4 is still reported as failed.** It is failed over the arms the
protocol named. It is not rescued by an arm added after the first disagreed,
because a prediction judged against a measurement chosen once the first one
disappointed is not being judged. What the added arm establishes is the cause,
and the cause is the specification.

Both records are kept. `cost-A0-no-ceiling.json` is the measurement of what
happens when a peak is taken without denying swap on a machine that swaps, and
that is a result about method rather than an error to delete.

**What this changes going forward:** every cost measurement of this module
states both halves of the ceiling, and a run with no `MemoryMax` still sets
`MemorySwapMax=0`. The record now carries both, so a future reader does not
have to find the answer in prose.

## Prediction 5 failed in two places, both in A3

| arm | duration | retake | counterpart | higher by |
|---|---|---|---|---|
| A3 primary | 90 s | 7.247 | 6.964 | +0.284 |
| A3 replicate b | 120 s | 9.160 | 9.014 | +0.146 |

Forty four of the 46 pairs hold. Two facts belong beside the failure and
neither excuses it:

- The prediction rested on an argument about reclaim: with swap denied, only
  file backed pages can be evicted, so a retake should read equal or lower.
  That argument fits an arm whose peak is dominated by the 5.473 GiB of mapped
  weights. **A3 is the dynamic int8 quantization arm**, and its peak includes
  transient anonymous allocation while the Linear layers are quantized. The
  argument was applied to an arm it does not describe. This is a reading, not a
  measurement, and it is offered as such.
- A3's own replicates differ at 90 s by 0.098 on configuration 2 and by 0.131
  here, so **the 0.1 GiB tolerance is narrower than that arm's own spread at
  that duration**. The prediction did not account for it.

Neither failure touches a verdict: A3 is ineligible by a margin of about one
GiB at 120 s on both hosts.

## Prediction 6 failed in one direction, which is the useful part

The cost records of this reading and of the two the card compares it against,
`../a0-baseline-2026-12-02/cost-A0*.json` and
`../ladders-2026-12-02/cost-A0-no-e1.json`, were written by `cost_run.py`, one
file per arm per pass.

At 120 s, the duration the card states the peak at, the two replicates of each
arm read 89.80 and 84.43 s per minute of audio for A0, 69.66 and 67.71 for A1,
and 85.28 and 82.40 for A3. A1 is the fastest of the three in both replicates
and A0 and A3 are within a few per cent of each other.

Twenty three of 46 rates fall outside the 10 per cent band, and **22 of the 23
are negative**, from -10.2 to -19.4 per cent. Configuration 1 is systematically
faster than configuration 2 at every duration from 30 s upward and in every
arm. The single positive is the 15 s pass of the first arm, +13.1 per cent,
which is a cold page cache: across the night's first five arms the 15 s rate
fell 187.4, 163.2, 158.7, 159.0, 131.5 as the weights stayed resident.

The processor is the same i5-10400F in both configurations and the work is CPU
float32. Why the same processor runs this work 10 to 19 per cent faster under
one configuration than the other is **not established here**, and the two
hosts differ in more than the card.

The standing rule of this project is that no memory or time figure of one
machine shares a table with one of another. That rule now has a measured
magnitude rather than a prudential reason, and the magnitude is larger than
most readers would guess for an unchanged processor.

## What is in this directory

| file | what it is |
|---|---|
| `cost-A0.json`, `cost-A0-b.json` | the release arm, two replicates, under the ceiling |
| `cost-A0-no-e1.json` | the release arm without E1, four durations, by prediction 7 |
| `cost-A0-no-ceiling.json` | the arm as the protocol named it, swap permitted, **a lower bound** |
| `cost-A0-no-ceiling-swap-denied.json` | the comparable arm, not in the protocol |
| `cost-A0-no-ceiling-swap-denied-30s-redo.json` | one duration, by the hourly rule |
| `cost-A1.json`, `cost-A1-b.json` | A1, two replicates |
| `cost-A3.json`, `cost-A3-b.json` | A3, two replicates |
| `cost-A0-not-a-measurement.json` | the confirmation pass that gated the window, not a figure |
| `verdict.json` | the seven predictions applied by `retake_verdict.py` |
| `PEAKS-SIDE-BY-SIDE.md` | every paired duration, generated from the records |
| `WINDOW-DIARY.md` | every change of state inside the window, including two errors made here |
| `retake.log` | the driver's output, every line timestamped. Its one line from the shell, which reports the kill, was in the language of this machine's locale and is given in English |
| `retake-driver.sh` | the driver as it ran |
| `retake-gate-refusal-01-31.log`, `-01-34.log` | the two failed launches, kept as evidence |
| `first-attempt-wrong-output-path/` | where the second failure wrote its record |

## Figures derived here

- 23.37 GiB: the memory of the other host, from its own hardware digest. That
  host is not the one this reading was taken on and its record is not in this
  request. It appears here only to say which host a figure came from.
- 7.85 GiB: 23.37 minus the 15.52 GiB of the host of this reading.
- 7.4506 GiB: the lower edge of the ambiguity band, fixed in
  `../../RETAKE-PROTOCOL.md` before this run and not measured.
- 0.00005 GiB: the width within which two figures rounded to four decimals
  agree, which is half of the last place and not a measurement.
- 19.4 per cent: the largest of the paired rate differences between the two
  hosts, computed from the two hosts' cost records. The other host's records
  are not in this request.

## What this does not establish

- **It does not make a time figure of one host comparable with one of the
  other.** It measures how far from comparable they are.
- It does not retake `results/HOST-2026-12-01.json`. That file is a host block
  and describes configuration 2 correctly.
- It does not measure the A3 persistent rate, which needs a different block
  control because `UNTOUCHED_BY['A3']` is empty, and which is still owed in a
  later short window.
- The 30 s duration of the swap-denied arm **has no clean figure**. The ladder
  figure contained the instant 03:00:00 and the single-duration replacement is
  not positionally comparable: in a ladder the 30 s pass is the second measured
  pass, in a redo it is the first after the warmup. The two read 5.169 and
  5.364. Neither is chosen on the grounds of looking better, and the duration
  carries no verdict. A future protocol should repeat the whole arm or place the
  redone duration at the same position in a fresh ladder.
- Of the 53 measured durations, that one is the only one containing an hour
  instant. This was derived from the log timestamps, not remembered.
