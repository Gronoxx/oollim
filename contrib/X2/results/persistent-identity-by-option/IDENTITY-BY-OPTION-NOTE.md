# The persistent encoder path, proved again for each option that will use it

The identity of the persistent path was proved once, for the release path alone
and compared in float32. It is owed per option, and the
reason is the one that made it matter: the options act where the encoder is
built, so building once and reusing changes how often the remedy fires and
whether it fires at all. An option whose remedy fires once on a held encoder
and once per utterance on a fresh one is two different options until the
features say otherwise.

Twenty fixed recordings, ten of the training partition and ten of the test one,
mean 4.007 s, listed in `../persistent-identity-manifest.json` and resolved by
`manifests.py` with the digest of each file checked. Both paths in one process,
the release per-call path first with the option installed, then the persistent
path with it installed again, compared in float64 per block, with the record of
the option read at both ends and a probe that flips one bit so the comparison
can fail.

## What each proof gave

| option | identical | what the receipt said |
|---|---|---|
| A0 | yes, all four blocks at 0.0 | nothing patched on either path, which is what the baseline has to say |
| A1, as it was | **no**, nineteen of twenty recordings, xeus block only, up to 3.8e-06 | 760 instances by call and 38 held, 12.667 per build on both |
| A1, corrected | yes, all four blocks at 0.0 | the same 760 and 38, and 80 models walked by call against 4 held |
| A3 | yes, all four blocks at 0.0 | 11,340 layers by call and 567 held, 189.000 per build on both, every one of them named and quantized, and nothing left plain |

## The two findings

**A1 failed, and the failure is the finding.** The first recording agreed and the
other nineteen did not, in the xeus block alone. `Module._call_impl` binds
`forward_call` before it runs the pre-hooks, so an instance whose forward is
replaced inside its own pre-hook still runs the forward it was called with. A1
replaced the forward from the instance's own pre-hook. The release path builds
the encoder, runs one forward and frees it, so the replacement never ran there
at all, while the persistent path held the encoder and ran it from the second
utterance on. The xeus attention of this release has no flag to set and is the
one that needs the forward replaced. The phonetic attention has a flag its own
forward reads, which is why that block agreed on all twenty.

A1 was then run again with the option changing the instances from the pre-hook
of a module above them, where their forwards are not yet bound, and **it
passes**: identical on all twenty recordings and all four blocks, at 0.0. Both
paths now apply the change to every forward, which is what the prediction was,
and the receipt shows the mechanism from the other side: 80 models walked
through the per-call path, four per utterance, against 4 in all on the
persistent path, because the marks stay on an encoder that is held.

What the proof does not say is whether the corrected option agrees with the
release. It says the two paths agree with each other. The difference of 3.8e-06
in the failed run was the difference between an A1 that reached the xeus forward
and one that did not, so a corrected A1 is expected to sit about that far from
A0, and the score check of the rerun queue is what decides whether the protocol
accepts it. The figures of A1 are superseded either way, which
`../A1-A3-SUPERSEDED.md` records product by product.

**A3 passed, and its receipt is now a receipt.** The per-call path replaced
11,340 linear layers over the twenty recordings and the persistent path 567,
which is 189 per encoder build on both, and the two totals the receipt carries
agree: every linear layer the option named came out quantized and none was left
in single precision. Before the correction the option kept a set of
module addresses as its memory of what it had converted, so a module that landed
on the address of a freed one was never walked and never checked. How much that
missed is not known, because this proof ran only after the correction, and the
inventory says so rather than guessing.

## What the numbers of the receipts mean

A1 names 38 attention instances per utterance, nineteen in the xeus phase and
nineteen in the phonetic one, and none in xlsr, which is a transformers model
outside the two modules A1 names. A3 names 567 linear layers per utterance, 210
in xeus, 145 in xlsr and 212 in phoneticxeus. The per-call path builds three
encoders per utterance and the persistent path builds three in all, which is
where the denominators 60 and 3 come from, and the figure per build is what the
two paths have to agree on.

`already_patched` and `already_converted` count the visits that found the change
already in place. They are large on the persistent path, 28,012 for A3, because
a held encoder is visited on every utterance, and that is the shape of the thing
being proved rather than a problem.

## What these proofs are not

They are not a measurement of either path. Both ran in one process on a machine
shared with the rest of the evening, so no time in the files is a time, which
each file says of itself. The clean pass timing is in `../hashing-cost/` and the
peak of a pass is not the peak here, because the release path ran first in the
same process and left its own high-water mark behind.

## Figures derived here

Added at 12:45 on 5 December 2026.

- 4.007 s: the mean `duration_s` of the 20 rows of
  `../persistent-identity-manifest.json`, which run from 2.400 to 10.500 s
