# The hardware these times are for

Every time and every cost in this module is a figure for one machine. They do
not transfer to other hardware, and the comparison between options is relative
to this host. The memory peaks depend less on the hardware and are recorded the
same way.

## This host

`contrib/X2/results/HOST.json`, read by `contrib/X2/host.py` on 18 November
2026:

- Intel Core i5-10400F, 1 socket, 6 cores, 12 threads
- avx, avx2, f16c and fma present. avx512f, avx512_vnni and avx_vnni absent
- 15.52 GiB of memory and 11.88 GiB of swap
- NVIDIA GeForce GTX 1660 SUPER, 6144 MiB, compute capability 7.5, driver
  610.57.04
- Linux 6.18.44-1-lts

The instruction sets are recorded as present or absent rather than as a list of
the ones that are there, because a list leaves the reader to infer the absence
and the absence is what matters below.

## Why it matters, in this module's own numbers

Remeasured on 19 November 2026 after the A3 conversion fix. The figures first
written here were taken through a hook that kept a set of `id(module)` as its
memory of what it had converted, and the release path frees every encoder after
every utterance, so a module landing on the address of a freed one was never
converted and the receipt counted the skip as a success. An unknown number of
linear layers were still in single precision in the model those figures
measured. The explanation below was held back until the corrected pass existed.
It survived.

Option A3 quantizes the encoders to int8 and is slower here than the baseline it
is meant to beat. The corrected pass reads 17.381 s per utterance against
10.032 s for the release, 73.3 per cent slower, over the same fifty utterances,
from `a1a3-redo/per-utterance-A3/extract-A3.json` and
`a1a3-redo/per-utterance-A0/extract-A0.json`. The pass with the defect read
16.081 s against 9.312 s, 72.7 per cent slower. Both arms got slower and the
ratio did not move, so the conclusion never depended on the layers the defect
left in single precision.

An int8 matrix multiply without the VNNI instructions is the explanation that
fits, and this host has none of the three VNNI flags. That is not a measurement
of the cause, because the cause cannot be measured on one machine: it would take
the same option on a processor that has them. The processor of the capacity test
of the manuscript does carry them, so the sign of that comparison is not safe to
carry over to it.

## How much this host's clock can resolve, which is less than it looks

The release control between those two passes moved by 7.7 per cent, from 9.312
to 10.032 s per utterance, with nothing changed but the day. The 120 s call says
the same thing more sharply. Across two passes and two thread counts the release
reads 165.0 and 184.8 s at three threads and 168.2 and 157.7 s at four, a span of
27.0 s or about 17 per cent of the lowest reading, and the ordering by thread
count even reverses between the passes. Sources: `cost-120s-A0-3.log`,
`cost-120s-A0-4.log` and `a1a3-redo/cost-120s-A0-3.json`,
`a1a3-redo/cost-120s-A0-4.json`.

That bears on the capacity comparison. The manuscript reports about 169 s for
the archived 120 s test on its own hardware, and 169 s sits inside the range this
host produces for the same call. The honest form of the agreement is therefore
that the baseline agrees to within the spread of this host's own replicates, and
that the spread is wide, not that the two numbers match. A3's 73 per cent is
more than four times that spread and is not threatened by it.

The reason this section exists is that the module's claims rest on memory
figures and not on time figures. A difference of a few per cent in seconds is
not a result on this host, and the replicate spread above is what says so.

## What the older result files carry

A result file written from 18 November 2026 onward carries the hardware block
inline, with the digest of `HOST.json`, so a reader never has to trust a
pointer. The files written before that date carry no block and point here
instead.

They are not stamped after the fact. The processor, the memory and the card
have not changed, but the kernel and the driver version are read at the moment
of the reading, and what they were on 13 November 2026 is not recorded by those
runs. Writing today's reading into a file from last week would assert something
this module cannot check, which is worse than a pointer that says plainly what
is known and what is not.
