# Whether any cost figure of this module was measured under memory pressure

Computed at 03:48 on 7 December 2026 by `pressure_census.py` in this
directory, from the cost records committed between 13 November and 5 December
2026. **Nothing ran.** No model was loaded, no corpus was read, and no figure
of time or of memory was taken here. Every number below is read out of a record
that already existed.

The line above keeps the time and its date together on purpose.

## The question, and why it is not about anonymous pages

A resident peak is a floor rather than a measurement only if the kernel could
have taken back pages the run would otherwise have held. The reasoning that
leads there runs: the machine is shared, so memory is contended, so the kernel
reclaims, so the peak the records hold is below what the run needed.

Two things are wrong with stopping at that. The first is that with swap denied
an anonymous page cannot be reclaimed at all, so only the file backed part of a
peak can be given back. The second is that `MemAvailable` is a conservative
estimate which counts reclaimable page cache as available, so a peak above it
does not mean the run could not allocate: it means the kernel freed cache,
which it is free to do and which costs the run nothing it was using.

So the question is about the peaks, and this module holds the experiment that
answers it. Several arms were read twice, once with gibibytes of headroom and
once with almost none. If the tight reading were suppressed it would come in
below the roomy one.

## What the records say

217 cost runs of this module hold a resident peak. 213 carry the machine
fields their runner writes, which are `MemAvailable` before and after, the
process's own resident size, the swap in use and the swap out rate, and a list
of foreign processes above a gibibyte.

- **No foreign process above a gibibyte appears in any run.** Not one of the
  213. Whatever else was on this machine while these figures were taken, no
  neighbour was holding a gibibyte when the runner looked.
- **No run was swapping.** Every sampled swap out rate is zero. 167 runs
  report swap already in use, from 0.3 to 3.98 GiB, and those are pages
  written before the run started by whatever wrote them: the rate during the
  run is what says whether the kernel was pushing anything out, and it is zero
  in every run that sampled it.
- **210 of the 213 had more memory available than the peak they reached.** The
  three that did not are named in `pressure-census.json` and are two readings
  of A3 at 120 s and one of the release arm without the E1 hook at 60 s.
- **4 runs carry no machine fields at all**, all four A0 at 120 s in
  `trim-cell/`, added on 13 November 2026 before the runner wrote them.
  Nothing in this census can be said about those four, which is why they are
  named rather than dropped.

## The paired reading, which is the figure that settles the direction

24 pairs of the same arm at the same duration exist with one side under a
gibibyte of headroom and the other above five. The cell is the option, the arm
and the duration read out of the record, not the run's label: keying on the
label alone paired the release arm without the E1 hook against the arm with
it, because both write `A0 at 60 s`, and reported a drop of 4.082 GiB that is
the gap between those two arms and not an effect of headroom.

| duration | pairs | tight minus roomy |
|---|---|---|
| 60 s | 1 | -0.003 |
| 90 s | 2 | +0.055 to +0.186 |
| 120 s | 21 | -0.611 to +0.146 |

**If reclaim were suppressing the tight readings, every pair would be below
zero. 8 of the 24 are above it.** The mean is -0.043 GiB and the median
-0.017.

Three single pairs carry the point, each the extreme of something.

- **The tightest run in the module** is the second replicate of A3 at 120 s. It
  peaks at 9.160 GiB with `MemAvailable` 1.323 GiB **below** that peak, and its
  twin with six gibibytes to spare reads 9.014. The tight reading is 0.146 GiB
  **above** the roomy one, which is the opposite of suppression.
- **The pair measured under the most different conditions** is A0 at 120 s with
  +0.270 GiB of headroom against the same arm with +8.562, a contrast of more
  than eight gibibytes. They read 8.279 and 8.241, and again the tight side is
  the higher, by 0.038.
- **The closest pair** is also A0 at 120 s, 8.240 against 8.241, a difference
  of -0.001.

**This is a description and not a test**, and the reason is in the pairs: 24
pairs come from fewer than 24 records, because a record with one tight reading
pairs with every roomy reading of its cell. The counts above are not
independent and no interval is computed from them.

## What this does and does not settle

It settles the reason the figures were doubted. No cost run of this module was
measured beside a neighbour holding a gibibyte, none was swapping, and the
readings taken with no headroom match the readings taken with plenty wherever
the module is stable. So the peaks are measurements of what the runs needed,
and the module's memory figures stand as figures rather than as floors.

It does not settle the 120 s rung. The card already reports that rung unstable
by **0.476 GiB** between runs of one declared condition, and the 21 pairs at
120 s spread **0.757**, which is the same phenomenon and larger. So at 120 s
the headroom and the instability cannot be told apart from these records, and
nothing here narrows the 120 s figures. What the card says about that rung is
unchanged: the saving at 120 s is a range and not a point, and the claim that
the release itself exceeds the 8 GiB target by a measurable margin stays
withdrawn.

It also does not reach the replicates on a quiet machine the card still owes.
Those were owed because the three swap-denied readings of the release were
taken inside one two-hour window, which is a question about when they were
taken and not about what else was running. This census answers the second and
leaves the first where it was.

## What is checked

`pressure_census.py --self-check` plants eight cases: the three ways a run
becomes a floor, a run whose record carries no machine fields, a peak exactly
at `MemAvailable`, which is the boundary a strict comparison gets wrong, the
closing count, two arms that share a run label and must not pair, and the same
arm at two headrooms that must. The census refuses a count that does not
account for every run the records hold.

## Figures derived here

Added at 03:54 on 7 December 2026, at the request of
the checker that reads the figures of each note against the records beside it, which asks that a figure no record carries be
named with its derivation. The census beside this note holds every reading in
full precision, and these two are differences this note takes from it.
`check_figures.py` derives both and refuses a document that states another
value for either.

- 1.323 GiB: `MemAvailable` minus the peak, for the tightest run of the module,
  the second replicate of A3 at 120 s. The census records the two readings and
  this is the gap between them.
- 4.082 GiB: the gap between the two arms that both write the run label `A0 at
  60 s`, which is what keying the pairs on the label alone compared. It is the
  largest peak minus the smallest among the runs carrying that label, and the
  note states it to say how big the defect was.
