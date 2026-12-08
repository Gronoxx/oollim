# The single reading of the official test partition, option by option

Written on 1 December 2026, before any further reading of that partition is
taken. The partition is read once per option and a reading cannot be taken back,
so this file is the account of which readings are spent, which are owed and
which were declined, with the clause behind each one.

Two clauses govern it, and they are not the same clause.

`contrib/X2/AMENDMENT-3.md` line 45: "The official test partition then evaluates
every option once, with the same equivalence tests, as confirmation. A test
result does not change the choice." It says every option, not every eligible
option, and it is why an option that failed equivalence on the training
predictions still owes a reading.

`contrib/X2/AMENDMENT-2.md` line 29: for each option that changes the features,
named there as A2, A3, A4, A5 and A7 if run, the change in the age CSD
coefficient against A0 on the official test partition, with a Holm adjustment
over the options that were run. Line 31 puts A1 and A6 outside that confirmatory
family and reports them descriptively, because their own acceptance criteria
expect the scores to be almost unchanged.

The second clause has a consequence the first does not. Its Holm adjustment is
over the options that were run, so which options are read changes the adjusted
intervals of the others. Leaving one of its five out is not a saving, it is a
change to the test family of the ones that stay.

## The account

| option | state | where, or what it needs |
|---|---|---|
| A0 | read, and not by this module | `contrib/X4/results/metrics.json` and `tables.md` |
| A1 | owed | a pass over the test rows, then the reading |
| A2 | owed | no extraction, the reading only |
| A3 | owed | a pass over the test rows, then the reading |
| A4 | owed | no extraction, the reading only |
| A5, 5 s and 10 s | read | `results/a5-test-reading/` and `results/a5-test-equivalence/` |
| A5, 20 s | declined by amendment | `contrib/X2/AMENDMENT-7.md` |
| A6 | blocked, not owed yet | the card the arm names |
| A6 with A1 | blocked with A6 | `contrib/X2/AMENDMENT-1.md` line 18 |
| A7 | owed, optional | a pass over the test rows, then the reading |

## What each row rests on

**A0 is read and this module will not read it again.** The card of this module
records that the X4 store is the A0 of X2, because the D2 of that module
installs the same hook on the same classes. The reading of the partition for
that arrangement is X4's, and this module checked that its own runner reproduces
that store rather than assuming it: ten test recordings by a rule fixed before
any figure was read, `test[::250][:10]`, nil difference in every column of every
block, in `results/a0-identity/identity-test.json`.

**A2 and A4 need no extraction, and that is a fact about the store and not an
assumption.** Both are reorganisations of blocks the X4 pass already saved, which
is what `refit.py` says in its first line, and the test store holds the
per-layer arrays those two options select from. So their readings cost a refit
and a reading each.

**A1, A3 and A7 each need a pass over the test rows first.** Their features do
not exist on that side. This is where one sentence of an amendment has gone
stale: `contrib/X2/AMENDMENT-2.md` line 36 says "No new extraction. The
predictions already exist for every option, so the measures take minutes." That
was written on 10 November 2026, before any option was measured, and it is true
today for A2 and A4 and false for A1, A3 and A7. The sentence stays where it is
and this paragraph is the correction.

**A3 is owed although it is rejected.** The rejection is final and rests on the
acceptance rule, which is a score margin on the development utterances, and
failing one half of that rule is enough. That says nothing about the group
statistic of amendment 2, which is a different question measured on a different
partition, and A3 is named in its confirmatory family. Two readings of the same
module therefore point the same way: the clause of amendment 3 says every
option, and the family of amendment 2 would have its adjustment changed by the
absence.

**A5 is the precedent for declining a reading, and it shows the form.** Amendment
7 declined the 20 s window, and the reason is in the corpus rather than in a
preference: one recording of the 5,000 exceeds 20 s, so the option reproduces
the release bit for bit everywhere else, which
`results/a5-test/features-identity.json` measured through the loader rather than
argued. A reading would have returned the release figures and spent the single
use of the partition on a question already answered. It was declined by a dated
amendment recorded before any figure of the partition was read for that option,
and not by a judgment made afterwards.

**A6 was blocked by its own text and not only by the device, and that is
superseded as of 4 December 2026.** Amendment 1 line 13 names the device as a
"GTX 1660 SUPER with 6 GiB (Turing, fp16 supported, no bf16, no FlashAttention
2)". That was the card of the host block of 18 November and not the card of this
host as it stood on 1 December, which `results/HOST-2026-12-01.json` records as
an RTX 5060 Ti of 16311 MiB at compute capability 12.0, and the conclusion drawn
here was that the arm could not run as written and that what it owed could not be
settled before an amendment said which card the arm is about. The card was
swapped back on 4 December and `results/HOST-2026-12-05.json` reproduces the
digest of the block of 18 November, `6f52df7545d5ad66`, fact for fact. So no
amendment is needed, the clause is satisfied by the card that is in the machine,
and A6 is **owed rather than blocked**: what it needs is a window on the card.
`results/check_device_clause.py` now reads that clause out of amendment 1 and the
card out of the driver, so this paragraph cannot go stale again in silence.

## What is not an X2 reading

Amendment 2 line 32 reports the same measures, descriptively, for the X13
windows, the X8 budgets and the X5c permissive configurations. Those are
configurations of other modules measured on top of this one as profiles, and
their readings of the partition belong to those modules. The only combination
this module names as its own is A6 with A1, in amendment 1 line 18.

## The count

Of ten rows, two are read, one is declined by a dated amendment, five are owed
and two are blocked. No reading is taken until the owed five are ordered, and
the order is not fixed here.

## The account above is of 1 December, and three of its owed rows are spent

Added 5 December 2026. The table is left as it was written, because it is the
account of what was owed when the readings started and a rewritten account
cannot be read against what was decided then. This section is what changed.

| row | state on 1 December | state on 5 December |
|---|---|---|
| A1 | owed, a pass then the reading | **read**, `results/a1-test-2026-12-04/` |
| A2 | owed, the reading only | **read**, `results/test-reading-2026-12-04/` |
| A4 | owed, the reading only | **read**, `results/test-reading-2026-12-04/` |
| A3 | owed, a pass then the reading | **read**, `results/a3-test-reading/` |
| A6 | blocked, not owed yet | **blocked**, by code and not by the card |
| A6 with A1 | blocked with A6 | **blocked** with A6, for the same reason |
| A7 | owed, optional | **not run**, by `AMENDMENT-10.md`: it has no specification |

The A2 and A4 readings were taken under the method `AMENDMENT-12.md` fixed
before them, which is why that amendment exists. A3's method is fixed by
amendment 13 in the same way, and for the same reason: the partition is read
once and a method chosen after a figure exists is not a method.

**The count is therefore six read, one declined, one not run, two blocked and
none owed**, corrected at 17:33 on 5 December 2026 and derived by
`check_test_readings_count.py` rather than counted by hand. **No reading of the
official test partition is owed any longer.** What closed it was A3, and what
took the two A6 rows out of the owed column was not a reading but a finding
about this module's code, below. It read **two blocked and one owed** until 4 December 2026 and that
is superseded: the two blocked rows were the two A6 rows, blocked by the card the
arm names, and the card returned to this host that day. The reproduced digest is
in `results/HOST-2026-12-05.json` and `results/check_device_clause.py` reads the
clause rather than trusting a sentence, so those two rows are owed now.
`results/check_test_readings_count.py` derives this census from the two tables
and refuses a count that does not close over the ten rows, which is the defect
the first attempt at this correction had: it counted the five rows of the delta
table and reported the number as the census of ten. The sentence above saying no reading is taken until the owed five
are ordered has been overtaken: the order the readings took was A1, then A2 and
A4 together, and A3 is last because it is the one that needs a pass over the
test rows and the only member of amendment 2's confirmatory family still
missing.

**What that family now waits on** is A3 alone. Amendment 13 fixes its
membership, the unit of its Holm adjustment and when it is computed, and records
the measurement that makes it safe to fix those after some members are read: of
the 66 age ΔCSD cells read so far, not one has an unadjusted interval that
excludes zero, and a Holm adjustment only widens an interval.

### Corrected at 17:33 on 5 December 2026: three rows of the table above

The time above is the instant of the commit that carried this section. Both
headings first said 18:02, which had not happened yet, for the
same reason the protocol of the quiet window first said 17:42: the time was
guessed from a sense of elapsed time instead of being read from
the clock in the command that wrote it. The figures are unaffected and the
practice is not.

Appended rather than written over the table, except in the table cells
themselves, which have to be right for `check_test_readings_count.py` to derive
anything. What each cell said before is quoted here.

**A1 pointed at the wrong directory.** The cell said `**read**,
results/equivalence-a1-2026-12-04/`. That directory holds the equivalence of A1
on the official **training** split, and its own note says in terms that it "also
does not touch the official test partition, which the protocol reads once". The
test reading of A1 is `results/a1-test-2026-12-04/`, committed on 4 December with
its metrics, its tables, its predictions and a provenance file whose
`what_this_is` reads "the single reading of the official test partition for
option A1". Until this correction **no document of this module cited that
directory at all**, which is how a pointer to the wrong reading survived beside
a card paragraph saying the reading had not been made.

**A3 is read.** The cell said "owed, and its method is now fixed by
`AMENDMENT-13.md`", which was true when it was written this morning and stopped
being true at 15:51. `results/a3-test-reading/` holds it.

**The two A6 rows are blocked, and not by the card.** They said "blocked, not
owed yet" and "blocked with A6", and `check_device_clause.py` turned them into
owed rows the moment the card came back on 4 December, because the clause it
reads is about the card. The clause is satisfied and the rows are still blocked,
for a reason no document of this module had checked: **nothing in this module
applies A6.** `cost_run.py` wires the installers of `extract_option.py` and the
dictionary holds two keys, A1 and A3, so `install_option('A6')` raises
`ValueError: A6 is not applied by this script. Only A0 and ['A1', 'A3'] are.`
The feature path has no device code at all, no `cuda`, no `.half()` and no
`to(device)`, and the `device='cuda'` field of the option in `options.py` is
written into the record and read by nothing. So A6 is where A2 and A4 were for
cost: the obstacle is code, and a window on the card buys nothing until it is
written. `check_device_clause.py` is extended to refuse prose that says
otherwise, because the first version of that program joined the prose to the
card and not to the code, and a module whose arm cannot run while its census
says the arm owes a reading is the same defect the program was written to catch,
facing the other way.

### Appended at 19:45 on 5 December 2026: the paired test the census could not see

This note's table is a census of **readings**, and it said none was owed. That
was right and it was not the whole question, because a reading and the paired
test over it are two things and this table counts one. The row for A1 said
**read** and pointed at a directory of metrics, and the test of amendment 3 over
that reading had never been computed. A2 and A4 had theirs and A5 had twenty
cells of its own, so the gap was in the one option the module adopted.

It is computed now, and the counts above do not change because no reading was
taken: `test-equivalence-a1-a3-2026-12-05/` is arithmetic over predictions these
readings already committed. **A1 passes every one of the 81 cells in all ten
runs**, five selection rules by the refitted and the released arm. A3 fails all
ten of its own, 4 to 7 cells refitted and 19 to 44 released.

What the census would have had to count to catch this is not a reading but a
verdict, so the table is left as a census of readings and this paragraph is the
pointer. `check_test_readings_count.py` derives its count from the rows above
and is unaffected.

### Appended at 03:46 on 6 December 2026: the family this note said was waiting is computed

The section above says "**What that family now waits on** is A3 alone" and gives
the census behind amendment 13: "of the 66 age ΔCSD cells read so far, not one
has an unadjusted interval that excludes zero". Both were true when written. A3
was read at 15:57 on 5 December 2026, its paired test ran the same evening, and
the family was computed at 03:44 on 6 December 2026 in
`csd-family-2026-12-06/`.

**It rejects nothing.** Three families of 13 tests, one per construct, alpha 0.10
and a first threshold of 0.10 / 13, every member's interval holding zero, so the
step down stops at the first rank and all 39 cells are inconclusive under
amendment 2's rule.

> **Correction, 6 December 2026, 23:58 -03.** That paragraph described the run as
> it stood when this note was written and it is no longer what the family
> record says. `csd-family-2026-12-06/csd_family.json` now rejects 4 of the
> 39 at B = 2,000: `A4 fluency`, `A5 w5 banded_3ratio_accuracy_mae prosody`, `A5 w5 banded_3ratio_spearman prosody`, `A5 w5 historical_grid_damae prosody`. Of the 39 cells 17 exclude zero,
> and by amendment 3's margin of 0.04 21 are equivalent, 1 is shown NOT
> equivalent and 17 are not shown either way. The sentence above is kept
> because it is what this note claimed, and this block is the correction
> rather than a rewrite of it.

The census this note quoted at 66 now stands at 126, of which 17 of the 39
family cells exclude zero (this clause said "still with none excluding zero",
which the family record contradicts), because the paired test of A1 and A3 added 60 cells over two arms and five
selection rules. Nothing in the table of readings above changes: a reading is
still spent once per option, and this was a computation over readings already
taken and not a reading of its own.
