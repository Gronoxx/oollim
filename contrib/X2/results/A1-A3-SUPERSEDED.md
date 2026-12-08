# Every A1 and A3 product, and what the conversion defect does to it

Two defects, found in that order, and the second is the larger.

**The memory of addresses.** Both options kept a set of `id(module)` as their
memory of what they had done. The release path builds and frees the three
encoders for every utterance, so a module that landed on the address of a freed
one was never reached, and the receipt counted the skip as a success. A1 now
asks the instance and A3 marks the module it walked. Both fixes and the
receipt totals with the per-visit check are in `extract_option.py` in this
branch.

**The moment the change was applied.** A1 replaced the attention forward from
the pre-hook of the instance itself. `Module._call_impl` binds `forward_call`
before it runs the pre-hooks, so an instance whose forward is replaced inside
its own pre-hook still runs the forward it was called with, and the replacement
only reaches the next call. The release path builds the encoder, runs one
forward and frees it, so **the replacement never ran at all** for the xeus
attention, which is the one of the two that has no flag to set. The phonetic
attention has a flag its forward reads, which takes effect immediately, so that
block was the only one A1 ever changed. A1 now applies the change from the
pre-hook of a module above the instance, before its forward is bound, which is
what A3 has always done. The fix is in `extract_option.py` in this branch, which binds the hook on the class and not on the instance.

What that second defect means is not a count: it is that no A1 figure is a
figure of A1. Every one of them measured the release's xeus attention with its
maps materialized and the sdpa path applied to the phonetic encoder alone.

How much was missed. A1 patched 748 attention instances over the twenty
recordings of the per-option identity proof where 760 exist, nineteen in the
xeus phase and nineteen in the phonetic one per utterance. That is 1.6 per cent
of them. For A3 the figure is not known: its receipt counted modules converted
and layers replaced and not modules skipped, and the check that refuses a
partly converted module was behind the early return, so a module the hook
skipped was never walked and never checked. A3 names 567 linear layers per
utterance, 210 in xeus, 145 in xlsr and 212 in phoneticxeus, from
`RECEIPT-NOTE.md`.

And A1 is not free of the arithmetic, which the identity proof showed for the
first time: where the change takes effect it moves the xeus block by up to
3.8e-06. `feature-identity.json` is not evidence against that. It compares the
features of a pass with the E1 hook against one without it, both under A1, and
under an A1 that was not changing the xeus forward in either arm, so it says
what it says about the E1 hook and nothing about A1.

## There is no store and no agreement table for either option

A5 is the only option of this module with a feature store and an agreement
note. There is no `features-A1.npz`, no `features-A3.npz`, no refit of either
and no equivalence report of either, so nothing of that kind is superseded. The
one agreement result for A1 is `score-check-A1.json`, over twenty development
utterances, and it compares scores and not features.

## The products, and what happens to each

Redone means the figure is cited where the rule applies, in a table of the
card, in a cost note or in the record, and a figure of a partly
applied option may not stand as a figure of the option.

## What has been redone so far, 19 November 2026

The identity of the two paths for the corrected A1 and A3, in
`persistent-identity-by-option/`: both options now apply the same change on the
per-call path and the persistent one, bitwise on twenty recordings and four
blocks, with the receipt agreeing per build on both paths. This says the two
paths apply the same option, not that the option agrees with the release.

The A1 peaks, in `a1-fixed/` with `A1-FIXED-NOTE.md`: the six duration ladder at
four, three and two threads, and the phase runs with and without E1. The xeus
phase at 120 s falls from 7.580 to 5.652 GiB, and the receipt shows 19
instances changed in the xeus phase and 19 in the phonetic phase on the first
measured call. `PHASE-NOTE.md` readings 3, 4 and 6 and the premise of
`ATTENTION-NOTE.md` are rewritten from these.

The score checks, the A0 ladder, the A3 figures and fact 4, in `a1a3-redo/`
with `A1A3-REDO-NOTE.md`. These answer the question the rest of the redo cannot:

The corrected A1 passes the score half of the rule on fifty development
utterances, three heads of three inside 0.01 against an A0 pass of the same
runner, worst change 1.0362e-06. Both conditions were then measured on all five
hundred development utterances, in `dev500/` with `DEV500-NOTE.md`, and both
pass: three heads of three inside the 0.01 score margin with a worst change of
1.5120e-06, and a Spearman change of exactly zero on all three constructs
against a margin of 0.001. **The corrected A1 meets the acceptance rule of this
module.** A3 fails the score half, zero heads of three, worst change
4.8642e-01, between 35 and 49 times the margin on every head, and that
rejection is final because failing one half is enough. The Spearman half was
never measured for A3 and is not owed.

A3 also raises the peak rather than lowering it, by about 0.95 GiB from 15 s to
60 s and 0.618 GiB at 120 s in the ladder, and by 0.563 GiB in the phases at
120 s, where it is the first arrangement in this module whose phonetic phase and
not whose xeus phase sets the peak.

Everything that was owed when this file was written has landed, all of it on 19
November. The Spearman half and the score half on all five hundred rows are in
`dev500/`. The A1 ladder remeasured on a quiet machine is
`a1a3-redo/cost-120s-A1-4-quiet.json` and agrees with the original to within
0.053 GiB with identical vector digests. The pair with `--persistent
--verify-once` is in `persistent-identity-pair/`. The arm without the release
hook is in `no-hook-arm/`, measured under a ceiling on the process, which is
what turned the configuration that took the host to zero on 19 November into a
recorded exit code.

| product | what it holds | cited in | what happens |
|---|---|---|---|
| `per-utterance/extract-A1.json`, `extract-A3.json`, `A1.log`, `A3.log` | the cost of one recording over fifty development recordings | `PER-UTTERANCE-NOTE.md`, `HOST-NOTE.md`, record section 4 and the X2 table | redone |
| `per-utterance/pass-projection.json` | the pass hours per option, from the two-term fit | `PER-UTTERANCE-NOTE.md` | redone, it is derived from the two above |
| `cost-120s-A1-{2,3,4}.log`, `cost-120s-A3-{2,3,4}.log` | the 120 s capacity target at two, three and four threads | `HOST-NOTE.md`, `README.md` | redone |
| `cost-with-e1.json`, `cost-without-e1.json` | the A1 and A3 cells of the cost table with and without E1 | `CALL-SPLIT-NOTE.md`, `PHASE-NOTE.md`, `TRIM-NOTE.md` | redone for those two cells |
| `phases-A1.json`, `phases-A3.json`, `phases-A1-no-e1.json`, `phases-A3-no-e1.json` | the peak per phase at 15, 60 and 120 s | `PHASE-NOTE.md` | redone |
| `receipt-phases-A1.json`, `receipt-phases-A3.json`, `receipt-A1.log`, `receipt-A3.log` | how many instances each option reached per phase | `RECEIPT-NOTE.md` | redone, and the new receipt has to show nothing already changed on the first build |
| `eligibility-cross.json` | the two by two table of eligibility, A1 and A3 cells | `A5-COST-NOTE.md`, `TRIM-NOTE.md`, `TRIM-CELL-NOTE.md`, `AMENDMENT-6.md`, `README.md` | redone with the cost runs it is derived from |
| `score-check-A1.json` | the score agreement of A1 over twenty development utterances | nothing | redone, and it is now the thing that decides whether A1 is accepted at all. It compared the release against an A1 that was not changing the xeus forward, so it is not evidence about the option. The corrected option moves the xeus block by up to 3.8e-06, which the protocol's tolerance of 0.01 on the score and 0.001 on Spearman very probably absorbs, and that has to be measured |
| `feature-identity.json` | the features of a pass with the E1 hook against one without it, both under A1 | `FACT4-NOTE.md` | kept for what it says about the E1 hook. Marked here because both of its arms ran under an A1 that was not reaching the xeus forward, so it is not a statement about A1 |
| the reading in `ATTENTION-NOTE.md` | that the sdpa kernel with an expanded mask falls back to a materializing path, which explains why A1 does not lower the peak | `ATTENTION-NOTE.md` | the measurement is kept and is now confirmed: it found that the kernel does not fall back, which meant A1 had a table to save, and the corrected option saves it. The premise is rewritten in the note, and the paragraph that concluded something other than the attention table sets the xeus peak is withdrawn |
| the peaks per phase of A1 and the A1 cells of the two by two table | the memory claim of the option | `PHASE-NOTE.md`, `A5-COST-NOTE.md`, `TRIM-CELL-NOTE.md`, `README.md` | the A1 peaks per phase are redone, in `a1-fixed/`, and the sdpa path does remove the transient: 1.928 GiB of the xeus stage at 120 s. The A1 cells of the two by two table wait on the ladder control and the score check |
| `fact4-extract-A1-{with,no}-e1.json` | three utterances through A1 twice, with and without the E1 hook | `FACT4-NOTE.md` | redone. Three utterances is where a collision is least likely and the figure may not move at all, which is worth having on record |

## What a new figure has to show

Every rerun carries its receipt beside its number. The receipt of A1 has to
show 38 instances reached per utterance, nineteen in the xeus phase and nineteen
in the phonetic one, nothing already patched on a first build, and the change in
force on the first forward of a fresh encoder, which is the property the
self-check of `persistent_check.py` reads from inside a parent's own forward. The receipt
of A3 has to show the linear layers it named and the linear layers it
quantized, equal, and nothing already converted on a first build. The per-option
identity proof compares the two paths on the figure per encoder build, so a
reach that differs between the per-call path and the persistent one is refused
there before any pass runs.

## What is not rewritten yet

The reading of the A3 figure, that an int8 matrix multiply without the VNNI
instructions is the explanation that fits, is marked as pending in
`HOST-NOTE.md` and `PER-UTTERANCE-NOTE.md` and is not rewritten ahead of the new
number. If the new figure moves, the sentence about VNNI moves with it.
