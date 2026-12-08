# X2: figures the README used to derive in its own prose

Kept for the record and no longer part of the README. Until 7 December 2026 the
README quoted figures from across the module, and a section of it named, in
prose, how each figure that no record carried had been arrived at. A list of
derivations written by hand is the thing a checker is for.

`contrib/X2/check_card.py` reads the README and ties every figure of it to the
record it comes from, refusing one it cannot tie, so the README needs no list.

The entries below still have a job, and it is not the README's. Each names how
a figure that no record carries was arrived at, and the notes beside the
records state those figures: 17 of them, over five readings. The checker that
reads the figures of each note against the records beside it reads the
accounting of this module's root documents, so this is where they live now.
Nothing here was computed for this file: every line is the line the README
carried, with its date.

Added at 13:44 on 5 December 2026, at the request of
the checker that reads the figures of each note against the records beside it, which asks that a figure no record carries be
named with its derivation. The card quotes figures from across the module, so
this names only the steps the card itself takes.

## Figures derived here

- 1.323 GiB, added at 03:54 on 7 December 2026: how far `MemAvailable` was
  below the peak of the tightest cost run of the module. The census
  `results/pressure-census-2026-12-07/pressure-census.json` records that run's
  peak and the memory available beside it in full precision, and
  `results/pressure-census-2026-12-07/check_figures.py` derives the difference
  and refuses a document that states another one.

- 9.857e-07 and 315, the worst absolute difference when the 315 figures of the X4 reading are recomputed from its own committed predictions with the current evaluator, and their count. Measured by the comparison in `results/evaluator-against-refit-2026-12-05/`, whose note indexes both, and quoted here because the card states the conclusion
- 6.281, 6.488 and 9.674 GB: the records store gibibytes and amendment 1 states
  the target in gigabytes, so these are 5.850, 6.042 and 9.010 GiB times
  2^30/10^9. The card gives the gibibyte value beside each of the first two
- 26.9 to 29.5 per cent: the saving of each of the nine pairs of
  `results/rung-120s-spread-2026-12-05/census.json` as a share of that pair's
  own release reading
- 2.21 to 2.43 GiB: the same nine pairs, to the two decimals amendment 14 rule 4
  allows
- 0.209 to 0.240 GiB and 6.6 to 7.6 times: the three swap-denied release
  readings of that census against the 8 GiB target, and against their own spread
- 0.297 and 0.271 GiB: the margins of the release against the two readings of
  the 8 GB target, 8 less 7.703 GiB and 8.271 less 8 in units of 10^9 bytes.
  Both are in the table of `results/A5-COST-NOTE.md`, which is where this
  paragraph's account of the eligibility table of 13 November 2026 comes from
- 42.95 s and 26.50 s: both in `results/hashing-cost/` and in
  `results/persistent-timing-2026-12-05/`, which hold the arithmetic for them in
  sections of their own
- 1.11283e-06 and 9.02414e-05: the largest absolute difference A1 makes over the
  81 cells of the test partition and over the 105 prediction arrays of the two
  readings, both in `results/test-equivalence-a1-a3-2026-12-05/`, whose note
  derives them and whose records hold them
- -0.0076, -0.0043 and -0.0021: A3's three age ΔCSD cells against A0 on the test
  partition, and 13, 39, 26, 0.10, 0.04 and the first threshold of 0.10 over 13:
  all in `results/csd-family-2026-12-06/csd_family.json`, whose note derives each
  one and whose checker requires it to appear there

## Figures the two amendments derived, before they went back to their registered versions

Added to `AMENDMENT-6.md` and `AMENDMENT-9.md` at 13:52 on 5 December 2026, at
the request of the checker that reads the figures of each note against the
records beside it, which asks that a figure no record carries be named with
its derivation. Both amendments are documents registered before the reading
they govern, so each is published as the version committed before that
reading, and these sections are not part of it. The figures are in the body of
both, and this is their accounting.

From `AMENDMENT-6.md`:

- 7.351 GiB: a projection and not a measurement, which the paragraph says
  twice. It is the mean of the three probe-free whole-call runs, 7.6566, 7.6671
  and 7.7314 GiB, which is 7.685, less the trim effect the phase runs measured,
  which is 7.5400 against 7.2063 at 120 s in
  `results/fact3-phases-A0-notrim.json` and `results/fact3-phases-A0-trim.json`,
  a difference of 0.334. That gives 7.3513. The 0.145 GiB gap the paragraph
  quotes is the same 7.685 less the same 7.5400, so both figures of the sentence
  come from one pair of means
- 7.893 GB: 7.351 GiB times 2^30/10^9
- 1.34 per cent: 8 less 7.893 over 8, the distance of that projection below
  the 10^9 reading of the target. It is quoted only to say the projection
  cannot settle the cell, because the variability of every peak in this module
  is larger than it

From `AMENDMENT-9.md`:

- 8.2707 GB: the 7.7027 GiB peak of `results/a5-cost/a5-cost.json` times
  2^30/10^9
- 0.2707 GB: that figure less 8, the amount by which the release missed the
  10^9 reading of the target on the host of 13 November 2026

## The two dated corrections of 5 December that publication leaves out

Added at 16:56 on 7 December 2026. `AMENDMENT-8.md` and `AMENDMENT-13.md` are
published without the two sections below, which say how a pointer that resolved
to nothing and a figure with no record were found. A registered document is not
rewritten in order to publish it, so the two sections are dropped in the build
and kept here with the text they had on 5 December 2026. Each names the program
that found the defect by what it does rather than by its path, because that
program is not on this branch: the words naming a program are replaced in 1
place in each of the two sections, and nothing else is changed. Each section
stood under the paragraph of its own amendment that it corrects, so "the
paragraph above" in them is that paragraph: in `AMENDMENT-8.md` the one that
names `results/HOST-NOTE.md` and the redo note, and in `AMENDMENT-13.md` the
one that quoted the rate withdrawn here.

### CORRECTED at 12:33 on 5 December 2026: a pointer that resolved to nothing

The paragraph above says **"`results/HOST-NOTE.md` and
`results/A1A3-REDO-NOTE.md` state it"**. The first is right. The second names no
file of this repository: the note is at
`results/a1a3-redo/A1A3-REDO-NOTE.md`, a directory deeper. No commit of this
repository carries the path as written.

The sentence it supports is unaffected, and both notes do state what it says
they state. What was wrong is the pointer, and a pointer that resolves to
nothing is the one claim in a document a reader cannot check by reading the
document.

Found by the checker of code pointers, which until today resolved only
pointers carrying a line number, of the form `<file>` line `<n>`. It now
resolves a bare backticked file name too, and asks git whether a name it cannot
find on disk exists in any commit, so a pointer into another branch is told from
a pointer into nothing. The same pass found one more, in
`results/hashing-cost/HASHING-NOTE.md`, which attributed its opening figure to
`call_split.json` where the record is `call-split.json`: the underscore came
from `call_split.py`, the program that writes it. Both had been in the tree for
days and neither cost anything to find once something looked.

### CORRECTED at 13:50 on 5 December 2026: the 52.4 s has no record and is withdrawn

Found by the program that reads the figures of a document against the
records of its module and marks one no record carries. It marked
**52.4 s a recording over 13 recordings**, and the search for the record behind
it came back empty: the per-call attempt left no log in
`x2-products/a3-test-2026-12-05/`, where the two logs that are there are both of
the persistent route, and no task output, no scratchpad log and no result file of
this module carries the figure. It was read off a terminal this morning and
written into prose, and prose is now the only place it exists.

So it is **withdrawn**, with the 36.4 h for 2,500 recordings that follows from
it. Neither is restated anywhere and neither may be quoted.

What the paragraph was arguing survives without them, because the reason the
per-call route was abandoned is structural rather than numerical: **every
recording rebuilds four encoders and re-quantizes 567 linear layers**, which the
receipt of the completed pass confirms at 567 of 567 across 3 modules, and the
persistent route does that once for the whole pass. That is a statement about
what the code does per call and it needs no rate. The decision it supported, to
add `--recheck-first-every N` rather than run per call, is unchanged.

Two things this makes clearer than the paragraph above did. A figure described
as "a scheduling estimate, not a measurement" is still a figure a reader will
carry away, and the only protection against that is a record it can be read back
from. And the rule this module applies to peaks, that a reading absent from the
record is excluded rather than inferred, applies to its own prose: a number with
no record is not a weak figure, it is not a figure.
