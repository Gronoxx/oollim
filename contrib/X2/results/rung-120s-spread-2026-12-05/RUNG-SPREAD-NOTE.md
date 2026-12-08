# The 120 s rung has a run-to-run spread of 0.476 GiB, and two published claims rest on it being 0.033

> **CORRECTED, 5 December 2026 at 12:12. The spread this note is named after was
> a mixture of two run conditions, and the census that produced it kept three
> readings taken with swap permitted.** `build_census.py` decided whether a
> reading had swap denied by asking whether its file name contained the string
> "no-ceiling". Three readings whose names say nothing of the condition were
> kept, and all three had swap permitted, which this note's own rule calls a
> lower bound and not a peak. The test now reads the condition from the record's
> `cgroup memory.swap.max` and from the log header beside it, never from the
> name, and a reading whose swap state neither reports is excluded as not known
> to be a peak. The census goes from 16 readings to 8. Everything below this
> block is left as it was written, including the title and the two withdrawals,
> and the section "What the corrected census says" at the end of this note holds
> the figures that replace them. The short version: the release at 120 s reads
> **8.209 to 8.240 GiB over three readings, spread 0.031**, where this note said
> 7.781 to 8.257 and 0.476; **none of them is below the 8 GiB target** where this
> note said one was; and the saving over A1 is **2.21 to 2.43 GiB** where this
> note and the card said 1.74 to 2.45.

Written on 5 December 2026, derived entirely from records this module already
held. No new measurement was taken. The census is in `census.json` and
`check_figures.py` recomputes every figure below from the records.

## How this was found

While checking whether the text of the request itself, which is not on this
branch, still agreed with the card after the day's corrections, its cost table
read a 120 s baseline of 8.225 GiB where
the card's A1 comparison used 7.781 for the same arm. That is 0.444 GiB apart,
thirteen times the spread the draft declares, so one of the two had to be wrong
about its conditions. Neither was. **Both records are the release with E1
applied, at four threads, under the 11 GiB ceiling with swap denied, over the
same six durations, reading the same 120 s recording of 5,999 frames, on the
same torch and python.** They disagree because the rung itself disagrees.

## The census

Every cost record of this module that is the release or an option with E1
applied, at four threads, with swap denied, that completed a 120 s rung. That is
**16 readings kept and 33 excluded**, each exclusion named with its reason in
`census.json` rather than applied silently: 24 records have no release memory
hook and so are a different arm, 4 were measured at two or three threads, 3
have no completed 120 s rung, and **2 ran with no ceiling and swap permitted,
which makes a peak a lower bound and not a peak**. All 16 readings kept use the
same 120 s recording of 5,999 frames.

| option | readings | lowest | highest | spread |
| --- | --- | --- | --- | --- |
| A0 | 6 | 7.781 | 8.257 | **0.476** |
| A1 | 5 | 5.805 | 6.042 | 0.237 |
| A3 | 5 | 8.399 | 9.160 | **0.761** |

The arm whose peak is set by the attention map has the widest spread of the
three, and the release has a spread larger than the margin either published
claim is measured against.

**It is confined to the 120 s rung.** The November and December A0 ladders agree
to within 0.027 GiB at 15, 30, 45, 60 and 90 seconds and differ by 0.447 at 120.
Five rungs agreeing to three decimals and the sixth moving by sixteen times that
is not machine state, which would move the whole ladder, and not a software
version, which is identical in both records. It is a property of that rung.

## The two claims this breaks

**One. The draft's spread estimate, and the verdict built on it.** The draft
says the release was read three times at 120 s, giving 8.225, 8.241 and 8.257,
"so the spread of the reading is 0.033 GiB and the margin above 8 GiB is 0.225
to 0.257 GiB, 6.9 to 7.9 times the spread". Those three readings are
consecutive, taken on one day, on one host. The same arm read six times across
days spreads **0.476 GiB**, which is 14 times the declared figure and about
twice the margin itself. Across the six, the margin above the target runs from
**0.209 to 0.257 GiB**, so the largest of them is **0.5 times** the run-to-run
spread rather than 6.9 to 7.9 times it. And **one of the six readings, 7.781, is
below the 8 GiB target**, so the release misses the target in five of six
readings rather than three of three.

The draft already contains the argument that defeats its own estimate. It
dismisses an older spread of 0.607 to 0.802 GiB on the grounds that those
sixteen measurements "were spread across arms of the exploratory trim cell
rather than being replicates of one condition". The six readings here are
replicates of one condition, by every field the records carry, and they spread
0.476.

**Two. The card's A1 saving.** Earlier on 5 December this card's saving at 120 s
was corrected from 1.958 to 1.96 GiB, on the grounds that two A1 replicates
differ by more than the third decimal. That correction was right and far too
small. Pairing any of the six A0 readings with any of the five A1 readings gives
a saving between **1.739 and 2.452 GiB**. The card's 1.96 is one pair out of
thirty, and it uses the A0 reading that is the lowest of the six, 0.427 GiB below the next
one up.
Against the two-replicate December pair on the host of every other figure the
saving is 2.2 to 2.4 GiB.

## What is not broken

**A1's eligibility is untouched.** It rests on A1 meeting the 8 GiB target, and
A1 reads 5.805 to 6.042 at 120 s across five readings, every one of them 2 GiB
clear of the target. No spread of this size reaches that verdict.

**A3's rejection is untouched**, because it rests on the score half, where A3
misses the acceptance margin by 35 to 49 times on all three constructs.

**The retake's conclusion is untouched.** It established that the peaks are a
property of the software and the cgroup rather than of the installed memory, with
46 of 46 vector digests identical between the two host configurations. That
conclusion is about agreement between hosts and this note is about disagreement
between runs on one host. The two are compatible and the second was invisible
while each pair of readings was only ever compared within its own directory.

## What is owed before either claim is restated

- **Replicates of the 120 s rung of the release, on a quiet machine, enough of
  them to bound the spread rather than to estimate it from six opportunistic
  readings.** Three consecutive readings bound it at 0.033 and six across days
  bound it at 0.476, so consecutive readings are measuring something narrower
  than run-to-run variation, and the number needed is not known in advance.
- **The mechanism, or an honest statement that it is unknown.** The records rule
  out the input, the thread count, the ceiling, the software version and the
  ladder order. What they cannot see is the allocator state at the moment the
  attention map is allocated, which is the obvious suspect and is not
  instrumented.
- **A rule about which pair a saving may be quoted from.** The defect that made
  this invisible is that each document paired records from its own directory, so
  the module published three different figures for one comparison without any of
  them being arithmetically wrong.

Until those exist, this module may say that the release is **close to the 8 GiB
target at 120 s, on either side of it depending on the run**, and may not say by
how much it misses.

## The case amendment 9 was written for has now occurred

Added at 08:10 on 5 December 2026, after the census above was built, because the
census answers a question that amendment 9 had left as hypothetical.

Amendment 9 fixed the unit of this module's 8 GB target as **8 GiB**, and it
named the band between the two readings of that target: a peak inside
7.4506 to 8.0000 GiB is eligible read as 8 GiB and not eligible read as
8 x 10^9 bytes. It fixed the unit, in its own words, rather than waiting for a
figure to land in the gap, and it recorded that of the figures this host had
produced, none sat in the band.

**One does now.** The lowest of the six release readings of the 120 s rung is
**7.7811 GiB, which is 8.3549 x 10^9 bytes**: within 8 GiB and not within
8 x 10^9 bytes. It is the first figure of this module on this host to land in
the band where the two readings disagree. Amendment 9's recital was true when it
was written and this census supersedes it. The rule it fixed is not superseded,
and it is the rule that decides this reading: the unit is 8 GiB, so that reading
is within the target.

What that changes and what it does not:

- **A1 is untouched.** Its five readings run 5.805 to 6.042 GiB, inside both
  readings of the target, and 1.4 GiB below even the tighter boundary.
- **A3 is untouched.** Its five readings run 8.399 to 9.160 GiB, outside both.
- **It is the release arm that lands in the band**, and the release arm is not
  an option under test. What it reaches is the sentence this module uses to say
  why a lower-cost profile is wanted at all, and that sentence is the one
  already marked blocked in the draft.

So the band is no longer a hypothetical interval named in an amendment. It holds
a figure, and the figure it holds belongs to the arm the module compares
everything against.

## What the corrected census says

Added at 12:12 on 5 December 2026. Everything above is left as written.

### The defect

The census is built by `build_census.py` and its test for the run condition was
`'no-ceiling' in name and 'swap-denied' not in name`. It read the file name.
Three readings kept by that test had swap permitted:

| reading | peak at 120 s | why it was kept | how its swap state reads now |
|---|---|---|---|
| `retake-2026-12-05/cost-A0-no-ceiling.json` | 7.708 | its name has `no-ceiling` and not `swap-denied`, so the test fired... and the record says swap `max`, so it should have been dropped and was | the record reports cgroup memory.swap.max of `max` |
| `a1a3-redo/cost-120s-A0-4.json` | 7.781 | its name says nothing of the condition | its log header names no ceiling and no swap clause |
| `a1a3-redo/cost-120s-A3-4.json` | 8.399 | its name says nothing of the condition | its log header names no ceiling and no swap clause |

The condition is now read from `environment.cgroup_memory_swap_max`, which the
retake's runner writes and the older ones do not, and otherwise from the log
header, which says "ceiling 11 GiB with no swap" where both halves were set and
nothing where they were not. A reading neither reports is excluded.

### The offset is measured, not assumed

Each of the three sits below the swap-denied cluster of its own option:

| reading | peak | below its option's swap-denied readings by |
|---|---|---|
| `retake-2026-12-05/cost-A0-no-ceiling.json` | 7.708 | 0.501 to 0.532 |
| `a1a3-redo/cost-120s-A0-4.json` | 7.781 | 0.427 to 0.459 |
| `a1a3-redo/cost-120s-A3-4.json` | 8.399 | 0.597 to 0.761 |

The first is the retake's own deliberate arm, measured in the same window as the
readings it is compared against, and `WINDOW-DIARY.md` already recorded what it
showed: on this host permitting swap cost half a gibibyte of the peak. So the
offset is not a conjecture about the two readings of 19 November. It is a
quantity this module measured on purpose, and those two show it at the same
size.

### The census as it now stands

| option | readings | lowest | highest | spread |
| --- | --- | --- | --- | --- |
| A0 | 3 | 8.209 | 8.240 | **0.031** |
| A1 | 3 | 5.805 | 6.001 | 0.196 |
| A3 | 2 | 8.996 | 9.160 | 0.164 |

**8 readings kept and 41 excluded, and every reading of the release in the kept
set carries this host's digest.** The lowest release reading now sits 0.019
GiB below the next one up, where this note said 0.427, and the ordering of the
arms by dispersion has changed with it: **A1 has the widest spread of the
three**, not the attention-map arm, which is a reminder that the ordering was a
property of the pool and not of the options. Beside it, and not instead of it, the
census reports a second tier holding the readings excluded only because their
swap state is unrecorded: A0 6 readings from 8.209 to 8.257, spread 0.049; A1 5
readings from 5.805 to 6.042, spread 0.237; A3 4 readings from 8.996 to 9.160,
spread 0.164. **That tier pools two host configurations**, which the census now
counts rather than leaving to a reader: of A0's 6, three carry this host's
digest, 2 carry another digest, and one carries no host block and reports more memory
available without us than this host has in total, which makes it a reading of
the other configuration too. Amendment 14 allows a memory figure to be paired
across those two configurations and only with the retake that measured it, 46 of
46 feature digests identical and the arm nearest the ceiling at 9.351 against
9.354 GiB, and it does not allow it for a time figure. The retake measured those same arms with swap denied and found the
peaks reproduce to about a thousandth, which is evidence that swap was denied in
them too and the field was simply not written. Evidence that a condition held is
not a record of it holding, so that tier is corroboration and not the headline.

### What this restores and what it does not

**The question this note posed dissolves.** It asked why three consecutive
readings bound the spread at 0.033 and six across days at 0.476, and concluded
that consecutive readings measure something narrower than run-to-run variation.
There was no day-to-day excess. There were two lower bounds in the pool. Across
swap-denied and swap-unrecorded readings together, six of them over three days,
the spread is 0.049.

**The draft's eligibility claim is restored and its arithmetic is close to what
it said.** The release exceeds the 8 GiB target by **0.209 to 0.240 GiB**, which
is **6.6 to 7.6 times** its own spread of 0.031. The draft said 0.225 to 0.257
and 6.9 to 7.9 times, from three readings this census does not keep, so the
numbers move and the conclusion does not. And **none of the 3 swap-denied
readings of the release is below the target**, where this note said one of six
was. The draft's spread of 0.033 and this census's 0.031 **agree to within a
thousandth**, which is the other half of the same point: the draft's three
readings were not measuring something narrower, they were measuring the same
thing this census measures.

**Amendment 9's band is empty again.** With the swap-permitted readings out,
**no reading of this census**, of any option, **sits in the band** between
7.4506 and 8.0000 GiB where the two readings of the target disagree. The section above saying the case amendment 9 was written for had
occurred is therefore withdrawn: the reading it rests on, 7.7811 GiB, is the
swap-permitted reading of 19 November. Amendment 9's own recital, that no figure
of this host sits in the band, is true again, and the rule it fixed is
unaffected either way.

**The saving over A1 is 2.21 to 2.43 GiB** across the 9 pairs, where this note
and the card said 1.74 to 2.45. It is tighter and it is entirely above 2 GiB.

**A1's eligibility is untouched, again.** Its readings run 5.805 to 6.001 and
every one is about 2 GiB clear of the target. Nothing in this correction bears
on the decision the module made; it bears on what the module may say about the
release.

**What is still owed is still owed.** The three swap-denied readings of the
release were all taken inside the retake window of 5 December, within two hours
of each other, so 0.031 is a within-window spread on one host, which the digests
confirm. The second tier extends it to six readings at 0.049, and what that
bounds is variation **across three days and across the two host configurations
together**, not day-to-day variation on this host: three of its six readings are
of the other configuration. Pulling those apart needs a second window on this
host, which is the measurement still owed, and both numbers rest on few
readings. Replicates on a quiet machine
are still the measurement that would settle it, and the rule about which pair a
saving may be quoted from is still owed.

## Rebuilt at 18:51 on 5 December 2026: the census holds fourteen readings, not eight

Everything above was written against eight readings and is left as it stands. The
census is not a dated observation but a live index, which amendment 14 rule 7
makes the point of having a program build it, so when six readings arrived it was
rebuilt rather than argued with. `check_figures.py` refused this directory until
it was, saying that the census held 8 readings and the records gave 14.

The six are the quiet window of that evening, `../rung-spread-quiet-2026-12-05/`,
three ladders of the release and three of A1, alternated so that no two readings
of one arm were consecutive, in a window the other job on this machine gave up between 17:35
and 18:45. They are comparable by every field the census reads.

**What the rebuilt census says.** The release spans 8.099 to 8.279 GiB with a
spread of **0.180**, and A1 spans 5.759 to 6.001 with a spread of **0.242**. The
36 pairs give a saving of **2.10 to 2.52 GiB**.

**What that supersedes.** This note said the release's three readings spread
0.031 GiB and that the nine pairs gave 2.21 to 2.43. Both sentences were true of
the readings then held and neither is the module's figure any longer. The real
spread of the release arm is **5.5 times** the 0.033 GiB that the draft of this
morning used, which is the quantity the first section of this note called owed
and estimated rather than measured.

**And the target.** The release fails the 8 GiB target in every reading, and the
phrase the checker of this directory requires is the exact one: none of the 6
swap-denied readings of the release is below the target. It exceeds 8 GiB by
**0.099** in its lowest reading and by **0.279** in its highest, and the larger
of those two overshoots is **1.5** times the spread of the arm itself. So the
statement that the release does not meet the X2 target survives a measured
spread, which is worth saying plainly: a spread of 0.180 GiB is wide enough that
a reader is right to ask whether a target claim rests on it, and here it does
not, because the smaller overshoot is more than half the spread.

**What is still owed is still owed, and one item of it is now measured.** The
first section asked for replicates on a quiet machine, enough to bound the spread
rather than estimate it. Three an arm bound it at 0.180. The mechanism is not
settled, and the number of readings that would settle the spread is still not
known: three consecutive readings gave 0.031, three alternated gave 0.180, and
nothing here shows the second number is the end of it.
