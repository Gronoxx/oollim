# Does this runner reproduce the X4 store, and would the check that asks notice?

19 November 2026. Six recordings, four threads, held inside the same 11 GiB
process ceiling as the rest of the day's work.

## Why the probe exists

The pass over all five hundred development utterances was launched with
`--persistent --verify-once --trim` and died at second zero, refused by a guard
of the runner itself. `dev500-A0-refused.log` and `dev500-A1-refused.log` carry
its words: the identity of the persistent path is proved over twenty recordings,
a pass of hundreds re-checks it against the release store as it goes, and so
`--persistent` is refused without `--reference-store`.

Supplying the store is one argument. What comes with it is a bitwise demand. The
periodic check stops the pass when the gap on a block the option leaves alone is
above zero, not above a tolerance. A0 leaves all four blocks alone, so a pass of
it has to reproduce the X4 training store exactly on all four. If this runner and
the X4 wrapper disagreed in the last bit, the first pass would find out at
recording one and the second at recording fifty, and both would have paid for a
model build first. Six recordings answer the question for a fraction of that.

## The two readings

`probe-A0-agrees.log` and `probe-A0-report.json`: A0 over six recordings with the
check set to every recording. The report holds 24 readings, which is four blocks
times six recordings and equals the count the runner computed for itself in
`reference_checks_expected`. Every one of them is exactly 0.0. This runner
reproduces `X4/train-features` bitwise on `xeus`, `xlsr`, `phoneticxeus` and
`ipa`.

`probe-A1-caught.log`: the same six recordings of A1, forced with
`--reference-blocks` to check all four blocks rather than the one the table says
A1 leaves alone. It stopped at the first recording:

```
ValueError: the xeus block of 000010011 differs from the reference store by
1.907e-06, and A1 does not touch that block.
```

The second probe is there because a check that cannot fail is not a check. A
reading of 24 zeros means nothing on its own, since a comparison that always
returns zero would produce it too. The control shows the same comparison
stopping a pass, at the first opportunity it had, on a difference that is real
and already measured elsewhere.

That magnitude is worth noticing. 1.907e-06 on `xeus` sits in the same order as
the worst score change the acceptance check measured for A1 on the development
sample, 1.0362e-06 on the 0 to 10 scale. Both are the reach of one patch, seen
through two instruments.

## What the probe licenses, and what it does not

It licenses launching the pass. It is not itself the guarantee: the six
recordings are all from speaker 0001 and run between 2.56 and 3.42 seconds, so
they cover one speaker and the short end of the corpus. The guarantee is carried
by the pass, which checks every fiftieth recording across all twenty five
speakers and stops if any reading leaves zero. `--reference-every` is set to 50
rather than the default 200 because the comparison is a subtraction on a vector
already computed against a store already resident, so ten positions cost nothing
over four.

## One number in the report that reads worse than it is

`verify_once` reports `calls: 325, misses: 50`. Those are misses of the asset
hashing cache, not failures of a check. The flag hashes each asset once instead
of once per call, so fifty assets were hashed and the other 275 calls were
answered from the cache. The runner's own proof refuses the opposite case: a
cache that answered and hashed nothing would mean it was answering from something
it never filled.
