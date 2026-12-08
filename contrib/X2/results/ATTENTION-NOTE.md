# Does the scaled dot product path build the T by T table on this CPU?

**The premise of this test was false and the measurement in it was right.** The
premise, that A1 does not lower the peak, came from the phase and cost runs of
A1, and A1 did not reach the xeus forward on those runs: it replaced the forward
from the pre-hook of the instance itself, which PyTorch binds before it runs the
pre-hooks, so on a path that builds an encoder, runs one forward and frees it
the replacement never ran. The fix is in `extract_option.py` in this branch,
which binds the hook on the class and not on the instance. With the option
applied, the xeus
phase at 120 s falls from 7.580 to 5.652 GiB, 1.928 GiB, which is the figure
this note predicted and the premise denied. Source: `a1-fixed/A1-FIXED-NOTE.md`.

So the synthetic measurement below was never the thing in doubt. It found that
the kernel does not fall back to the mathematical path on this host, which meant
the table is not built, which meant A1 had something to save. It was read
against a model measurement that was measuring an option that was not applied,
and the conclusion drawn from the pair, that something other than the attention
table sets the xeus peak, was wrong. The two agree once the option is applied.

This is a short test of one hypothesis: that on the CPU, and
with the mask the model passes, `scaled_dot_product_attention` falls back to the
mathematical path, which materializes the attention matrix, and that this is why
A1 does not lower the peak. The test is of one synthetic layer and not of the
model, so the answer is about the kernel and the mask and nothing else.

Nothing here changes any option of X2. It is a measurement, and if it had found
a cheaper way of passing the mask the result would be a proposal.

## Setup

Shapes read from `xeus_config.yaml`: `output_size: 1024`, `attention_heads: 8`,
so 8 heads of 128, and `num_blocks: 19`. T is 6,000, which is the frame count of
a 120 second recording to within one frame. One table at that size is
8 by 6,000 by 6,000 by 4 bytes, which is 1.073 GiB.

The mask shapes are the ones the vendored forward can produce. It calls
`scaled_dot_product_attention(q, k, v, mask.unsqueeze(1) if mask is not None
else None)` and documents the incoming mask as (batch, 1, time2) or
(batch, time1, time2), so what reaches the kernel is (1, 1, 1, T) or (1, 1, T, T).

Two things make the figures mean what they say.

**One case per process.** Inside one process the allocator can serve a case out
of the memory the previous case freed, and that case reads a growth of zero
without having avoided anything. Each of the eight cases runs in a process of
its own, so a zero means the table was not built.

**A positive control.** Forcing the mathematical backend computes
`softmax(QK^T)` and has to hold it, so that one case has a known answer of about
one table. The run refuses to report anything if the control grows by less than
half a table, because a low reading there is a broken measurement and not a
cheap kernel, and the case most at risk of being published is a case that reads
zero.

## The table

Growth of resident memory across the one attention call, in GiB and in tables
worth, at T equal to 6,000. The full file is `attention-table.json`.

| case | grew GiB | tables | seconds |
|---|---|---|---|
| no mask, default backend | 0.036 | 0.03 | 0.42 |
| key padding mask (1,1,1,T) bool, default | 0.038 | 0.04 | 0.42 |
| key padding mask as float bias, default | 0.038 | 0.04 | 0.42 |
| expanded mask (1,1,T,T) bool, default | 0.172 | 0.16 | 0.44 |
| no mask, flash forced | 0.037 | 0.03 | 0.42 |
| key padding mask (1,1,1,T) bool, flash forced | 0.037 | 0.03 | 0.41 |
| no mask, math forced | 2.457 | 2.29 | 0.81 |
| key padding mask (1,1,1,T) bool, math forced | 2.459 | 2.29 | 0.92 |

The control measured 2.29 tables against a floor of 0.50, so the measurement
detects a materialized table when one is built.

## What it says

**The hypothesis does not hold on this host.** With the mask shape the vendored
forward passes, the default backend grows 0.038 GiB, which is 0.04 of a table,
in the same shapes where forcing the mathematical path grows 2.459 GiB. The
kernel does not fall back. The flash backend is available on this CPU and is
chosen, and forcing it explicitly costs the same 0.037 GiB.

**The mask shape does cost something, and it is not the mathematical path.**
Passing the mask already expanded to (1, 1, T, T) grows 0.172 GiB against 0.038
for the (1, 1, 1, T) form, four and a half times as much, which is the 36 MB
boolean matrix made contiguous and some working space. It is 0.16 of a table, so
it is a real cost and a small one. The vendored forward passes the narrow form,
so the release is already on the cheaper side of this.

**The mathematical path costs more than one table, not one.** 2.29 tables worth,
which is consistent with holding `QK^T` and its softmax at the same time rather
than in place. Worth recording because the arithmetic that sized A1's expected
saving assumed one.

**A float bias costs the same as a boolean mask**, 0.038 GiB for both, so the
choice between them is free on this host and is not a lever.

## What it does not say

It did not explain why A1 appeared to fail to lower the peak of the whole call,
and the explanation was not in the kernel or the mask at all: the option was not
reaching the forward it names. The paragraph below stands as it was measured,
because the counts in it are what later proved where the defect was. The installer patches only
`MultiHeadedAttention` in two named modules and refuses outright on the
relative-position subclasses, so a phase could in principle be untouched. It is
not: with the per-phase counter added to `phase_run.py`, A1 patches 19 instances
in the xeus phase, 19 in the phonetic phase and 0 in the xlsr phase, which is a
`transformers` model and not an espnet one. Nineteen is `num_blocks` in both
encoders, so A1 reaches every eligible block of the phase that sets the peak.

So the picture the two measurements agree on is this. In both phases A0 builds
the table through the classic vendored forward and A1 avoids it. In the phonetic
phase that is 1.949 GiB, from 7.578 to 5.629 GiB at 120 s, and in the xeus phase
1.928 GiB, from 7.580 to 5.652. The attention working table is what sets the
peak of both phases, which is what the kernel measurement said and what the
earlier reading of this paragraph denied, because the option it compared had the
flag set in the phonetic block and its forward unreplaced in the xeus one.

The size agrees to the order and not to the digit. One table at T equal to 6,000
is 1.073 GiB and the mathematical path holds 2.29 of them, 2.457 GiB, which is
the transient a layer of A0 pays and A1 does not. The model gives up 1.928 GiB
of peak, 0.53 less than that, which is what an allocator reusing freed pages
inside the call would do and is also within the frame count: a 120 s recording
is 5,999 frames and not 6,000. Reading the difference any closer than its order
would be reading one measurement per cell.

These counts also stand in for a receipt the committed phase table does not
have, and `RECEIPT-NOTE.md` carries them for all three options. The runner recorded the installer's record nowhere and had no refusal for
an option that never reached the model, which `cost_run.py` has had since the
day the dead `apply_option` was found. The A1 and A3 rows of that table were
therefore labelled by inference from their numbers differing from A0, which is
not a receipt. Both are in the runner now, and the counts above prove the label
for A1 in a separate run of the same code.

## The host

These figures were measured on one host. The times do not transfer to other
hardware and the comparison between options is relative to this host. The peaks
depend less on the hardware and are recorded the same way. The hardware and
what it changes for this module are in `contrib/X2/results/HOST-NOTE.md`, with
the block itself in `contrib/X2/results/HOST.json`.
