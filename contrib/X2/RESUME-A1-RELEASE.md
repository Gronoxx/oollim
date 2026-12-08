# Resuming the released attention pass over the training partition

> **Done. This note is history as of 5 December 2026.** The resume ran on 4
> December and the log `work/x2-products/a1rel-train-2026-12-04.log` closes at
> 2500/2500 at 20:36 on 4 December 2026, with `features-A1.npz` and
> `extract-A1.json` written. The
> comparison this pass existed for is read, in
> `results/sdpa-compare-2026-12-05/`: exactly zero difference in every block and
> every construct. Two things below no longer hold. The runner digest it pins,
> whose sha256 begins `b12753e1f6a9ad11`, is not the current file, whose
> sha256 begins `5847f0df83ee22a7`, and
> the cache it protects has served its purpose. Nothing here needs rerunning.

Written 4 December 2026, when the machine was shut down on request with the pass
at 2403 of 2500 recordings. The pass was stopped with SIGTERM rather than left to
be killed by the shutdown, and it exited in two seconds.

## Nothing was lost, and that is a property of the cache and not of luck

`--cache` holds one `.npz` per recording, keyed by the recording identifier and
checked against the audio sha256 on the way back in. After the stop the cache
held 2403 vectors, every one of them loadable, none empty and none carrying a
non-finite value. A truncated file was planted to confirm the check could fail,
and it was refused with `BadZipFile`, so the clean result above is a reading and
not an empty check.

So the resume re-encodes 97 recordings, about six minutes at the 3.81 s per
utterance this pass was running at, instead of the two hours thirty one minutes
already spent.

## What must not change before the resume

The cache key hashes the runner and the extractor config:

    runner_sha256     b12753e1f6a9ad113bc1caa899540a4650e8a969fd2542c5072fed25b99924ca
      contrib/X2/extract_option.py
    extractor_sha256  c819c6af0cbff5ef591168580e2cdec02345d596cfd43f65c99c3f72cbfa71ee
      configs/extractor.json

Edit either file and the run refuses the cache by design, naming the field that
differs. The refusal is the correct behaviour and is what keeps a release pass
from mixing with a patch pass, but acting on it here means re-encoding 2403
recordings. Resume first, then edit.

Confirm both before launching:

    sha256sum contrib/X2/extract_option.py configs/extractor.json

## The command, as it was running

From `work/wt-x2`, one line, with the interpreter at
`<repo>/.venv/bin/python` and
`W=<repo>/work`:

    python contrib/X2/extract_option.py --option A1 --release-attention \
      --manifest "$W/X4/train-features/manifest.json" \
      --corpus-root "$W/corpus/extracted/speechocean762" \
      --resources <repo>/speech/resources \
      --extractor configs/extractor.json \
      --output "$W/x2-products/a1rel-train-2026-12-04" \
      --cache "$W/x2-products/a1rel-train-2026-12-04/cache" \
      --threads 4 --persistent --verify-once --trim \
      --reference-store "$W/X4/train-features" \
      --reference-every 200 --reference-blocks xlsr \
      --not-a-measurement "the released attention runtime over the same 2,500 recordings as the A1 equivalence pass, so the two implementations can be compared prediction by prediction. The product is wanted and the timing is not, on a machine shared with another project"

Redirect to a file and read the file. The previous log is at
`work/x2-products/a1rel-train-2026-12-04.log`, and appending to it keeps the
whole pass in one place, with the gap visible where the stop was.

On the resume the run prints `N of 2500 already in the cache`. If that line reads
anything far below 2403, stop and read the cache key before spending six hours
finding out why.

## The interruption costs no figure

The pass carries `--not-a-measurement`, so no timing from it was ever going into
a table. The 3.81 s per utterance above is a progress reading on a shared machine
and is quoted here only to size the remaining work. That is why stopping it
mid-pass is cheap: the product is the vectors, and the vectors are cached.

## What the pass is for, and what follows it

The product is the released attention implementation's features over the same
2,500 training recordings the A1 equivalence pass used, so the two
implementations can be compared prediction by prediction rather than by reading
the diff of the patch. After the vectors are complete:

1. `contrib/X2/sdpa_compare.py --self-check`, then the comparison itself against
   the A1 store. Four predictions are already committed in
   `contrib/X2/SDPA-COMPARISON-PROTOCOL.md` and were committed before any figure.
2. The result is read against those four predictions, and each verdict
   recorded, before any further work on this module.

## The card

The card in this machine is being replaced and comes back as a 6 GB one. This
pass is CPU only at four threads, so the resume is unaffected. What the new card
changes belongs to A6 and to every GPU figure, and is recorded outside this
module rather than here.
