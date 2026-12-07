# The first run of g2_lookup_share.py, kept as what the corrected one replaces

`g2-lookup-share.json` here is the record of the first run, written on
6 December 2026. The corrected record is at
`contrib/X9/results/pronunciation-2026-12-05/g2-lookup-share.json` in the
request, and this record is kept so that what the first run got wrong can be
read.

**What was wrong.** The program read the pinned dictionary with a loader of its
own, whose docstring said it did what the release does. It did not. The release
drops everything after a `#` on a line and that loader kept it, so the 16 words
of the pinned dictionary whose line carries a comment got the comment words as
reference phones. Both loaders return the same 126,052 words and the same
held-out draw of 6,303, which is why nothing else in the record moves.

**What it changed.** One of the 16 words, `tubbercurry`, is in the held-out draw
and among the 172 words g2p_en predicts. Its line is

    tubbercurry T AH2 B ER0 K AH1 R IY0 # place, irish

so `#`, `place,` and `irish` counted as three reference phones each model had to
get right, and neither did.

| figure | this record | the corrected run |
|---|---|---|
| reference phones | 1,181 | 1,178 |
| G1 phone edits | 98 | 95 |
| G1 phone error rate | 0.0830 | 0.0806 |
| G2 phone edits | 252 | 249 |
| G2 phone error rate | 0.2134 | 0.2114 |
| G2 rate over G1 rate | 2.57 | 2.62 |

Both word error rates are unchanged, 0.3372 and 0.6395, because both models got
`tubbercurry` wrong with or without the three comment words, and 58 and 110
words were already counted wrong.

**The conclusion does not move.** G1 was ahead by 2.57 times and is ahead by
2.62 times. The corrected figures are slightly worse for G2, so the reading the
first run was written to correct stands with a little more room.

The loader is the release function itself now, and the program refuses a
reference whose phones are not ARPAbet symbols, which is a check that fires on
the defect above. `--self-check` plants a dictionary line with a comment and
shows the refusal.
