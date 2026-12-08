# Where each option lands, phase by phase, and where the release hook fires

A receipt, not a cost figure. It answers two questions that the cost files and
the phase table assume rather than measure: whether an option reached the model
at all, and in which phase.

## Why it exists

`cost_run.py` has refused since the dead `apply_option` was found to write a
file for an option that never touched the model, because such a file holds the
figures of the unmodified release under another name. `phase_run.py` was written
later and did not inherit that refusal, and it also captured the installer's
record and wrote none of it. So the A1 and A3 rows of the first phase table were
labelled by inference, from their figures differing from A0. A figure that
differs is evidence, and it is not a receipt.

`phase_run.py` now reads a counter at every phase boundary and keeps the
difference across the phase, so a number belongs to a phase and not to the call.
Two counters are kept: instances the option patched, and attention forwards seen
by the release memory hook. A run of anything but A0 that patched nothing in any
phase of any duration refuses to write.

## The counts, at 15 s, one call each

| option | xeus | xlsr | phoneticxeus | installer record at the end |
|---|---|---|---|---|
| A0 | 0 | 0 | 0 | changed nothing |
| A1 | 19 | 0 | 19 | 76 patched, 0 refused |
| A3 | 210 | 145 | 212 | 1134 layers replaced, 6 modules converted, engine fbgemm |

Nineteen is `num_blocks` in both the XEUS encoder and PhoneticXeus, so A1
reaches every eligible block of both. The xlsr block is a `transformers`
Wav2Vec2 and not an espnet model, so it is outside the two modules A1 names and
is correctly untouched.

A3 reaches the xlsr block where A1 does not, 145 layers of it, because dynamic
quantization applies to a linear layer wherever it is and does not name a
module. The 567 of the measured call and the 1134 of the record are the same
thing counted over one call and over two, the discarded warm-up being the other.
Six modules converted is three encoders in each of the two calls.

A0 patching nothing in every phase is the control. Without it a nonzero count
elsewhere could be an artefact of the counter rather than of the option.

The installer's record is read at the end of the run and not where the report is
built. Read there it is a snapshot of the installer before any encoder exists,
and it came out as `patched 0` for A1 while the per-phase columns of the same
file summed to 38. A receipt that contradicts the measurement beside it is worse
than no receipt, because the zero is the number a reader trusts. The record now
says 76 for A1, which is 38 in the discarded warm-up call and 38 in the measured
one, and the run refuses to write if the record is below the sum of the phases,
since both read the same counter and that counter only grows.

## Where the release memory hook fires

Attention forwards seen by E1, per phase, in the same calls: 19 in the xeus
phase, 0 in the xlsr phase, 19 in the phonetic phase, in every option. The hook
covers the two espnet encoders and does not reach the xlsr block, for the same
reason A1 does not. That block is not where the peak is, so nothing follows for
the target, and it is recorded because an unqualified statement that the hook is
active in a scoring call would be too strong.

## The host

These figures were measured on one host. The times do not transfer to other
hardware and the comparison between options is relative to this host. The peaks
depend less on the hardware and are recorded the same way. The hardware and
what it changes for this module are in `contrib/X2/results/HOST-NOTE.md`, with
the block itself in `contrib/X2/results/HOST.json`.
