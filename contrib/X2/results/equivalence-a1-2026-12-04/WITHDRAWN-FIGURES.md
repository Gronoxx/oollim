# One figure of this note was wrong, and a correction of it was wrong too

This file is the history of one paragraph of `EQUIVALENCE-NOTE.md`, the one
about the precision of the prediction store. The paragraph as it stands is
right. What follows is how it got there, because two of the three steps were
mistakes of mine and a reader of the record deserves to know which.

## The figure that was wrong: the float32 step near 0.68

The paragraph stated the step as 8.1e-08, twice, and `check_figures.py`
derived the same figure as `2 ** -23 * 0.68`. That formula is an upper bound on
the relative error of a float32, not the distance between two of them. Every
float32 in the binade [0.5, 1) is `2 ** -24` apart, and 0.68 is in that binade,
so the step is 5.96e-08. `numpy.spacing(numpy.float32(0.68))` gives the same.

The sentence the figure carried was that the step is larger than every movement
measured, and 5.96e-08 is larger than every movement measured too, so the claim
survived and only the figure changed. The derivation in `check_figures.py` is
corrected as well, which is the part that matters: a checker computing the wrong
figure would have forced the note back to it.

## The correction that was wrong: calling three figures recordless

On 7 December 2026 this note carried a dated correction withdrawing three
figures of the same paragraph, on the ground that no record of the module
carried them: that the double-precision measures move in 70 of the 120
floating-point leaves by at most 2.144e-15, that two runs of the same commit
move 71 leaves by up to 2.220e-15, and that the smallest margin of amendment 3
is 4.5e12 times the larger of those moves.

That ground was false. All three are derived, by `check_figures.py` in this
directory, from `refit-A0.json` and `refit-A0-unpinned.json` here and from
`../equivalence-a2a4-2026-12-04/refit-A0.json`, and running it prints them.
The withdrawal was found by running the checker, which refused the note for no
longer carrying figures it derives.

The figures are back in the paragraph with the three records named beside them,
which is what should have happened instead of withdrawing them. The 4.5e12 is
0.01 divided by 2.220e-15, so it stands with the records the other two come
from and not on its own.
