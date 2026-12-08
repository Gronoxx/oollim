# Fact 4. Does the release memory hook change the features?

The last of the three facts, and the one that decides whether anything already
extracted has to be extracted again.

## How it was measured

The same three utterances through `extract_option.py` twice, option A1 both
times, once with the release memory hook installed and once with `--no-e1`,
and the two stores compared bit for bit by `feature_identity.py`.

The comparison is written so that it can fail, and is shown to fail on the cases
it must: two identical stores give the identical verdict, two stores one
representable step apart give the difference, and a store holding one NaN is
refused rather than ruled on. A nonfinite value makes `array_equal` false on a
pair of identical arrays, so without that refusal a NaN would have flipped the
verdict without saying why. A one-bit probe has to register on every measure the
verdict rests on before any verdict is given.

## The result

| | |
|---|---|
| utterances | 000010011, 000010115, 000260001 |
| features each | 6,161 |
| array_equal | true |
| bitwise equal | true |
| largest absolute difference | 0.0 |
| rows that differ | 0 |
| columns that differ | 0 |
| one-bit probe detected on | array_equal, bitwise, rows |

Identical, to the bit, on every one of the 18,483 values.

## What it means

The hook does not touch the arithmetic. It sets `attn` to None after an
attention module's forward has already returned its output, and this measures
that rather than arguing it. The E1 card reports the same for the four pooled
blocks and all 105 head outputs, which is a measurement of another module. This
is a measurement of the features this module writes, which is what the question
was about.

Nothing already extracted needs redoing. Every feature this module has written
was written with the hook installed, the hook being the release of this branch,
and the figures above say that choice has no effect on the values.

Written down before the comparison ran: had the two stores differed, the finding
would have been about E1 and not a re-extraction order, because it would
contradict the E1 card. That branch did not happen.

## Scope

Three utterances, not fifty. They are the first three rows of the development
sample, so they are short, between 2.5 and about 5 seconds. A hook that altered
the arithmetic would alter it on any recording that runs attention at all, and
all three run all 19 blocks of both espnet encoders, which the receipt in
`RECEIPT-NOTE.md` counts. A difference that appears only on long recordings is
not ruled out by this, and nothing in the mechanism suggests one.
