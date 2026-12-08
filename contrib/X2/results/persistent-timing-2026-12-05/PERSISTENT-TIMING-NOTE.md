# What the persistent path costs per utterance

**Measured 5 December 2026, 04:42:02 to 04:45:50, in an announced exclusive
window.** 20 utterances of the training manifest, 4 threads, release option A0.

This figure did not exist. `persistent_timing.py` was written and self-checked
and had never been run, for any option, so every statement about what the
persistent path costs rested on the identity records, and those say in their own
note: *"Identity only. Both paths ran on a shared machine, so neither time here
is a measurement of either path."*

## The figure

| | seconds |
|---|---|
| the first utterance | **73.147** |
| each utterance after the first, mean of 19 | **7.534** |
| all twenty, mean | 10.814 |
| fastest and slowest of the 19 | 6.584 and 9.544 |

**The first utterance figure above is wrong as a property of the software, and
the correction is below.** Added 5 December 2026, an hour after this file was
written, because a second reading was taken on a quiet machine and the first
utterance moved by more than half.

This run was taken while the machine paged 638 MiB of other processes' memory,
which this file records further down and treated as making the per-utterance
figure pessimistic. It does make it slightly pessimistic. What it does **not**
leave alone is the first utterance:

| | first utterance | each utterance after |
| --- | --- | --- |
| this run, 04:30, 638 MiB paging out | 73.147 s | 7.534 s |
| `../persistent-timing-a0-replicate-2026-12-05/`, 05:24, quiet | **46.649 s** | 7.337 s |
| difference | **26.50 s, 56.8 per cent** | 0.197 s, 2.7 per cent |

Same twenty recordings, same committed code, same four threads, same ceiling.
The steady-state rate barely moved. The first utterance moved by 36 per cent of
its own value.

So **the figure to quote for the first utterance is 46.649 s, 6.4 times the
steady state**, and the 73.147 s above is that figure plus the state of the
machine it was read on. What this file said before the replicate, and what is
superseded: that the first utterance costs **65.6 s** more than a later one,
which is **9.7** times the steady-state cost. That arithmetic is still right
about this record, 73.147 against 7.534, and the record stays. It is the reading
of the path that does not stand, not the subtraction. The original sentence said the first utterance carries
two encoder builds, one phonetic build and the cold page cache, and that the
measurement cannot separate those three. The replicate separates one of them:
**at most 39.3 s of it is the builds, and 26.5 s of the first reading was the
page cache and the paging**, which is not a property of this path at all.

The narrow lesson, which is not the one this module already knew: a steady-state
rate survives a moderately dirty machine, and **a startup cost survives
nothing**, because startup is the part that touches cold pages and the disk. The
two halves of one run do not deserve the same confidence in the same conditions.

The record reports the first utterance beside the others rather than dropping
it, because dropping it would be a choice made inside the data.

**The path persisted, which is the control.** 38 encoder builds avoided against
2 done, and 19 phonetic builds avoided against 1. Over 20 utterances with two
encoders each that is every build after the first, and the tool refuses a figure
from a run that avoided none, because such a figure would be the per-call path
under another name.

**The 2.2 GiB phonetic re-hash is inside the 7.534 s.** `verify_once` was off,
which is what the release does: it re-hashes the phonetic weights on every call.
So this is the cost of the persistent path **as the release runs it**, not of the
best persistent path available.

## The condition of the machine, which is part of the figure

Whoever held the other half of this machine gave measured
confirmation before the window: no compute process on the card, no work of its
own running, the 397 MB it held in tmpfs deleted at its own offer.

**The machine paged 638 MiB during the measurement, and it was not my pages.**
Swap in use went from 2,214.7 MiB before to 2,852.6 MiB after. The run was
wrapped in `MemoryMax=11G` and **`MemorySwapMax=0`**, so this process could not
page at all, and `memory_available_without_us` rose from 11.446 to 12.427 GiB
across the run. So what happened is the kernel reclaiming other processes'
memory to make room, and the direction matters: reclaim costs processor and
disk, and it happened while this was measuring, so **7.534 s is if anything
pessimistic**. On a machine that had nothing to evict the figure would be the
same or smaller.

The card was idle before **and** after. The tool checks both ends, because a card
job starting halfway would spoil the second half of a measurement without
spoiling the first.

## What this figure must not be put beside

**It is seconds per utterance and not a rate per minute of audio**, and the two
are not interchangeable here. Every cost figure of this module's ladders is a
`seconds_per_minute_of_audio`, and the record of this run does not carry the
audio durations at all.

They can be recovered from the manifest, and doing so gives **152.66 s per
minute of audio** for the 19 utterances after the first, against the 158 to 187
the release arm reads on the ladders. **That number is arithmetically right and
it would be wrong to put in that table**, for a measured reason:

- These 20 recordings are **1.66 to 3.48 s** of audio each, and the ladders
  synthesize passes of 15 to 120 s.
- Across the 19, the correlation between a recording's duration and its time is
  **0.62**, so duration accounts for **39 per cent** of the variation and fixed
  per-call work accounts for the rest. At 7.5 s of compute for 3 s of
  audio, this path is dominated by what it does once per call.

A rate per minute of audio is a useful quantity when duration dominates, which
is the regime the ladders measure. Here it divides a mostly fixed cost by a
small denominator, and it would read as a speed. The 61 per cent that duration
does not explain is the part a reader of 152.66 would take for audio and is
not. So the figure of this file is
per utterance, the derived rate is recorded here and nowhere else, and it is
labelled derived rather than measured.

## What is still owed

**The same figure for A3.** That was what this window was requested for, and
preparing it showed the block was bigger than the module's own note said: the
tool installs the persistent path with **no option**, so it times the release.
Timing A3 needs the tool to apply the option, and the order is not free, since
A1 and A3 are global forward pre-hooks and A5 wraps `build_encoder`, which the
persistent cache wraps in turn.

**And the control for A3 is not a block comparison.** `UNTOUCHED_BY` gives `()`
for A3 because it replaces every linear layer, 145 in `xlsr` alone, so no block
stays as the release computes it and there is nothing a store comparison could
hold fixed. The control is the installer receipt, refused when it counts zero,
beside the feature digest against an existing A3 record.

The extension was written during this window and **deliberately taken back out
before the measurement ran**, so that the figure above comes from exactly the
code that was committed and self-checked. A measurement tool edited minutes
before it measures is how figures go wrong, and three modules of this project
had a figure corrected for a smaller reason on the same day.
