# Why this directory exists

A second reading of the release on the persistent path, taken on 5 December 2026
at 05:24:43, four minutes after the A3 reading in the same window.

It was not planned. The A3 reading came out **faster** than the release, which
contradicted the card, and before writing that down there was a confound to
remove: the first release reading had been taken at 04:30 while the machine
paged 638 MiB of other processes' memory, and the A3 reading was taken on a
machine at load 0.24. The confound pointed the same way as the finding, so the
pair was not a comparison.

Two things came out of it, and the second was the more useful.

**The A3 finding survived, smaller.** 8.9 per cent faster per utterance against
this reading, where it had been 11.3 against the first. The pairing used
everywhere is against this reading, because it is the faster of the two and so
the conservative one for A3. See `../persistent-timing-a3-2026-12-05/`.

**The first release reading's startup figure did not survive.** Steady state
moved 2.7 per cent between the two readings and the first utterance moved 56.8
per cent, from 73.147 s to 46.649 s. So 26.50 s of the published figure, 36 per
cent of it, was the state of the machine rather than the path. A steady-state
rate tolerates a moderately dirty machine; a startup cost tolerates nothing,
because startup is the part that touches cold pages and the disk. The correction
is in `../persistent-timing-2026-12-05/PERSISTENT-TIMING-NOTE.md`, which keeps
the superseded figure beside it.

## The condition this reading was taken in, including the part against it

Load 0.24 at the gate for the A3 run; **this run started at a one-minute load of
1.37**, which is the decay of the A3 run that had just finished, not competition:
that process was gone and the processor was idle. It is not the same starting
condition the A3 run had, and it is written here rather than left for someone to
find in the record. If it biased anything it biased this reading slow, which
would make A3 look better, and A3 is compared against this reading throughout.

Swap in use was 2,466 MiB before and the card was idle before and after. The
ceiling was `MemoryMax=11G` with `MemorySwapMax=0`, both halves, as every cost
measurement in this module now declares.

## No checker of its own

Every figure of this record is checked from the two notes that use it:
`../persistent-timing-2026-12-05/check_figures.py` reads it as the authority for
the correction of its own first-utterance figure, and
`../persistent-timing-a3-2026-12-05/check_figures.py` reads it as the baseline
of every A3 comparison. A third checker here would be a third copy of the same
expectations.
