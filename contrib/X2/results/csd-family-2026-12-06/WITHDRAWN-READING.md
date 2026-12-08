# The reading of 03:44 on 6 December 2026, withdrawn

This is the note as it stood before the correction of 19:49 the same day,
byte for byte from the head down to the correction. It rested on records
whose reference group was chosen inside each bootstrap draw, which put zero
inside every interval. It is kept because a withdrawn reading is still a
record of what was computed and when.

The reading that replaced it is `NOTE.md` in this directory.

---

# The confirmatory family of amendment 2 is computed, and it rejects four cells

**Everything from here to the dated correction at the end of this file is
withdrawn.** It is the reading of 03:44, which rested on records whose
reference group was chosen inside each bootstrap draw. It is left in place as
a dated record. The result is at the end.


Computed at 03:44 on 6 December 2026 by `csd_family.py` in this directory,
from records committed on 4 and 5 December 2026. **Nothing ran.** No model was
loaded, no corpus was read and no figure of time or of memory exists here. The
method is in `PROTOCOL.md`, committed before the computation.

Amendment 2 fixes the confirmatory statistic of this module as the change in the
age CSD coefficient against A0 on the official test partition, with a Holm
adjustment over the options that were run. Amendment 13 fixes the family at 13
primary cells per construct and says it "is computed once, after the last member
that will be run has been read, which is A3".
A3 was read at 15:57 on 5 December 2026, and this is that computation. It is the
last thing amendment 2 was waiting for.

The line above keeps the time and its date together on purpose.
the checker that reads every stated clock time against the commit that wrote it reads a line at a time, so a time whose date wraps
to the next line is read against today and refused as a moment that has not
happened, which is what it did to the first version of this paragraph.

## The three families

> **Superseded.** Everything in this section is the first computation, in which
> every reading had chosen the reference group inside each bootstrap draw. See
> the dated correction section further down this file, whose heading names
> the hour and the four cells. This block does not repeat that heading,
> because the checker of this note locates the live part by it and a second
> copy of it leaves the boundary ambiguous.
> The figures here are kept because they are what this note reported, and
> nothing in this section is the result.

| construct | tests | first threshold | rejected | largest movement in the family |
|---|---|---|---|---|
| accuracy | 13 | 0.0076923 | **0** | A5 damae, +0.0240 [-0.0390, +0.0411] |
| fluency | 13 | 0.0076923 | **0** | A4, +0.0842 [-0.1131, +0.1195] |
| prosody | 13 | 0.0076923 | **0** | A4, +0.0387 [-0.0643, +0.0733] |

The level of every interval is 0.90, read from `metrics.py` rather than written
into the program, so the two sided test of whether an interval excludes zero is
at alpha = 0.10 and Holm's first threshold is 0.10 / 13.

**Nothing is rejected in any of the three families, so every one of the 39 cells
is inconclusive under amendment 2's own rule.** [Superseded: the corrected
reading rejects four cells and the section below gives them.] That was the
result of the first computation, and it is the
result the module has been reporting unadjusted since 4 December. The adjustment
confirms it rather than changing it.

## A3's three cells, which are what the family was waiting for

Taken from `test-equivalence-a1-a3-2026-12-05/equivalence-S2-A3.json`, the
primary arm under the headline selection rule:

| construct | ΔCSD against A0 | interval |
|---|---|---|
| accuracy | -0.0076 | [-0.0153, +0.0147] |
| fluency | -0.0043 | [-0.0168, +0.0146] |
| prosody | -0.0021 | [-0.0155, +0.0152] |

Every one holds zero, and each is smaller in absolute value than the cell of A2
or A4 in the same construct. **A3 is the member that completed the family and it
is not the member that moves it.**

For comparison, the two options read on 4 December, same grouping and same
statistic:

| construct | A2 | A4 |
|---|---|---|
| accuracy | -0.0134 [-0.0352, +0.0321] | -0.0196 [-0.0389, +0.0347] |
| fluency | +0.0557 [-0.0901, +0.0911] | +0.0842 [-0.1131, +0.1195] |
| prosody | +0.0270 [-0.0592, +0.0626] | +0.0387 [-0.0643, +0.0733] |

## Why the conclusion is arithmetic and not a judgement

The records hold intervals and Holm is a procedure over p values, so the
protocol fixed the bridge before the computation: a 90 per cent percentile
interval that holds zero puts at least 5 per cent of the draws at or below zero
and at least 5 per cent at or above it, so that cell's two sided p value is at
least 0.10. Holm's first step compares the smallest p value of the family against
0.10 / 13, which is 0.0076923. A p value of at least 0.10 is not below that, so
the first step rejects nothing and the procedure stops.

That is why no draw had to be stored and why the adjustment needed no rerun. It
also means the conclusion could not have come out otherwise once the 39 intervals
were committed, which the protocol says plainly instead of presenting the
outcome as a prediction that held.

**Where that bridge does not reach, the program refuses.** A cell whose interval
excludes zero has a p value below 0.10 and the records do not say how far below,
so its rank in the step down cannot be derived from an interval. No member needs
that path, and if one ever does the program names the cell and says what is
owed: that cell's bootstrap rerun with its draws stored. The self-check plants
exactly that case and shows the refusal, along with a family where the step down
does reject.

## What the adjustment does not say

**Inconclusive is not equivalent.** The two questions have different rules and
the same cells answer them differently. Under amendment 3's CSD margin of 0.04,
26 of the 39 cells are equivalent and **13 are "not shown"**: 2 in accuracy,
6 in fluency and 5 in prosody. Those 13 have intervals wider than the margin
while still holding zero, so they are equivalent on neither reading and
conclusive on neither. A4 on fluency is the clearest case: its interval runs
from -0.1131 to +0.1195, nearly three times the margin on each side.

What follows from the whole family is therefore narrow and worth stating in the
narrow form: **no option this module ran has been shown to move the age CSD
coefficient**, and for 13 of the 39 cells the reason is that the interval is too
wide to show anything either way.

> **Superseded.** With the reference group fixed on the whole sample, four cells
> are rejected and one of them, A4 on fluency, has an interval entirely above
> amendment 3's margin. The sentence in bold above is false of the corrected
> reading and is kept as what this note claimed.

## The choice of A3's cell does not carry the result

Amendment 13 gives A3 one cell. Its reading produced five, one per selection
rule, and the cell used above is the one under the rule the module reports as its
headline. The program repeats the whole adjustment with each of the other four
rules in A3's place: **0 rejections in all three constructs under every one of
the five**, and it refuses if the five disagree. So the choice named in the
protocol is not doing any work, which is better than arguing that it was the
right choice.

## The census, and what it does to the fact amendment 13 rests on

Amendment 13 was allowed to fix the family after some of its members were read
only because that choice could not change an outcome already reported, and the
reason was a census: 66 age ΔCSD cells read on the test partition, not one of
them excluding zero.

That census now stands at **126 cells**, and still **none excludes zero**:
30 for A1, 3 for A2, 30 for A3, 3 for A4 and 60 for A5. The 60 cells added since
are the two arms and five rules of the A1 and A3 paired test of 5 December. The
largest movement among all 126 is still A4 on fluency at +0.0842, so A3's reading
added no cell larger than what was already there.

Amendment 13's fact is therefore not merely still true on its own date. It is
true over a census twice the size, which is the stronger statement and the one a
reader can re-derive from `csd_family.json`.

## What this closes, and what it does not

- **It closes amendment 2's confirmatory test**, which was the last open clause
  of the module's statistics. Every ΔCSD figure this module reports may now be
  described as adjusted, and the documents that said "unadjusted" carry a dated
  correction pointing here.
- It does not reopen A3's rejection, which rests on the score half of the
  acceptance rule on the development utterances. Amendment 3: a test result does
  not change the choice.
- It does not touch A1's eligibility or the default profile. A1 and A6 are
  outside this family by amendment 2 line 31 and are reported descriptively, and
  A1's 30 cells in the census are there as description and not as members.
- It does not touch the 81 cell equivalence tests of amendment 3, which are an
  intersection of tests and carry no multiplicity adjustment, as the rule field
  of every equivalence record states.

## Files

- `PROTOCOL.md`, the method, committed before the computation
- `csd_family.py`, which assembles the families from the records, applies the
  step down and refuses the cases the protocol names. Its `--self-check` needs
  no record
- `csd_family.json`, every cell of every family with its interval, the step down
  with each step's threshold and reason, the robustness over the five rules and
  the census
- `check_figures.py`, which derives every figure of this note from
  `csd_family.json` and requires each one to appear here

## Figures derived here

- 13, the tests in each construct's family, and 39 over the three
- 0, the rejections, in each construct and under each of the five rules
- 0.90 and 0.10, the interval level and the alpha it implies
- 0.0076923, Holm's first threshold, which is 0.10 / 13
- +0.0240 [-0.0390, +0.0411], the largest movement in the accuracy family
- +0.0842 [-0.1131, +0.1195], the largest in the fluency family and the largest
  of all 126 cells
- +0.0387 [-0.0643, +0.0733], the largest in the prosody family
- -0.0076 [-0.0153, +0.0147], -0.0043 [-0.0168, +0.0146] and
  -0.0021 [-0.0155, +0.0152], A3's three cells
- -0.0134 [-0.0352, +0.0321], +0.0557 [-0.0901, +0.0911] and
  +0.0270 [-0.0592, +0.0626], A2's three cells
- -0.0196 [-0.0389, +0.0347], +0.0842 [-0.1131, +0.1195] and
  +0.0387 [-0.0643, +0.0733], A4's three cells
- 26 and 13, the family cells that are equivalent and not shown under the CSD
  margin, and 2, 6 and 5, the not shown cells per construct
- 0.04, amendment 3's CSD margin, read from the margins of an equivalence record
- 126 and 0, the age ΔCSD cells read on the test partition and how many exclude
  zero, with 30, 3, 30, 3 and 60 by option
- 66, the census amendment 13 rests on, quoted from that amendment and not
  recomputed here
- 15:57 on 5 December 2026, when A3 was read, quoted from amendment 13

