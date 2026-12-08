# A3's time on the persistent path, and why it reverses the card's figure

Measured on 5 December 2026, 05:20:01 to 05:23:54, in a window the other job on this machine
on this machine announced and held open. The gate was in the launcher and
measured rather than remembered: it waited past the window's opening time and
then required a one-minute load below 0.50 and no compute process on the card,
rechecking every 30 s, with a refusal rather than a figure if the machine never
settled. It passed at 05:20:01 with a load of 0.24.

## The figures

Twenty recordings, four threads, `MemoryMax=11G` and `MemorySwapMax=0`, the same
twenty recordings in all three readings below, same committed tool.

| reading | first utterance | each utterance after | machine |
| --- | --- | --- | --- |
| release, 04:30 | 73.147 s | 7.534 s | paging 638 MiB of other processes |
| release, 05:24 | 46.649 s | 7.337 s | quiet, load 0.24 at the gate |
| **A3, 05:20** | **89.599 s** | **6.681 s** | quiet, load 0.24 at the gate |

Against the quiet release reading, which is the conservative one for A3 because
it is the faster of the two:

- **A3 is 0.655 s faster per utterance after the first, 8.9 per cent**, and it is
  faster in **19 of 19** paired utterances. Its slowest, 7.242 s, is faster than
  the release's median.
- **A3's first utterance costs 42.95 s more, 92.1 per cent.** That is the
  quantization of 567 linear layers, paid once on this path instead of once per
  recording.
- The break-even is **65.5 utterances**. Over the 2,500 training recordings the
  option would save about **0.44 h**.

## This does not contradict the card, and it does not rescue A3

The card says A3 "costs 73.3 per cent more per recording on this host". That
figure is `../PER-UTTERANCE-NOTE.md`'s, 17.38 s against 10.03 s, and it is a
**per-call path** figure: on that path every recording rebuilds the encoders, so
every recording pays the quantization again. The penalty the card reports is
mostly that repeated payment, and the persistent path pays it once. The card's
figure and this one are the same option on two paths, not a disagreement, and
the card now says which path each belongs to.

**A3 remains rejected and this changes nothing about that.** It moves the scores
of the released heads by 35 to 49 times the acceptance margin on all three
constructs, zero of three heads inside it, worst change 4.8642e-01. An option
that moves the scores that far does not become eligible by being quick. The only
thing this measurement changes is the reason the card gives about time, which
was true of one path and stated as though it were true of the option.

## Why a quantized model would be faster here at all

`lscpu` on this host reports avx and avx2 and **no VNNI**, so int8 dot products
run without acceleration, which is why the per-call figure is as bad as it is.
Running faster in steady state despite that is consistent with the work being
bound by memory bandwidth rather than by integer throughput: int8 weights are a
quarter the size of float32 ones, so more of the model fits in cache and less of
it crosses the bus per utterance. **This note does not measure that.** It is the
explanation that fits, not a finding, and separating it would need counters this
measurement does not read.

## What the control is

The option's own receipt, because a block comparison cannot be A3's control:
`UNTOUCHED_BY` gives A3 an empty set, since it replaces every linear layer the
scorer reaches, so no block stays as the release computes it. The receipt reads
**567 linear layers named, 567 quantized and 567 replaced**, with 28,012 further
forwards finding an instance already converted, which is the corrected design
asking each instance about itself rather than keeping a set of `id(module)`.

The path persisted, which is the other control: **38 encoder builds avoided
against 2 done**, and 19 phonetic builds avoided against 1. The tool refuses a
figure from a run that avoided none, because such a figure would be the per-call
path under another name.

Bitwise identity between the two paths is not re-established here and does not
need to be: `../persistent-identity-pair/PERSISTENT-PAIR-NOTE.md` holds A0, A1
and A3 agreeing bitwise between the per-call path and the persistent one under
`--verify-once`, over twenty recordings and four blocks, with a planted
single-bit change detected to show the comparison can fail. This run had
`verify_once` off, which is what the release does.

## What this measurement cannot say

- **There is one A3 replicate.** Two readings of the release differ by 2.7 per
  cent in steady state, and the 8.9 per cent is 3.3 times that, which is better
  than a figure inside the noise and is not an interval. A second A3 ladder is
  owed before the 8.9 is quoted as a property of the option rather than of this
  run.
- **The break-even of 65.5 utterances inherits that.** It is a ratio of two
  differences, each from single runs, and the denominator is the small one.
- **These recordings are 1.66 to 3.48 s long.** The per-minute-of-audio rate is
  not comparable with this module's cost ladders, whose calls are 15 to 120 s,
  and duration explains only 39 per cent of the variation between recordings
  here. No figure of this note belongs in a table with a ladder figure.
- **No time figure here transfers off this host**, which reports avx and avx2
  and no VNNI, and a host with VNNI would be expected to change the per-call
  figure most.

## The reading order of the three records

The release reading of 04:30 came first and was taken while the machine paged.
Its steady-state rate survived that, moving 2.7 per cent, and **its first
utterance did not**, moving 56.8 per cent: 26.50 s of the 73.147 was the machine
and not the path. `../persistent-timing-2026-12-05/PERSISTENT-TIMING-NOTE.md`
carries that correction and keeps the superseded figure beside it. The A3 reading
is paired against the quiet release reading throughout this file, and where the
dirty one would flatter A3 the quiet one is used instead.
