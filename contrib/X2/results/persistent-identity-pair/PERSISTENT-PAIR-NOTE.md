# The two paths with the pair that the application actually uses

19 November 2026, 16:10 to 16:41, in `identity-pair-A0.json`,
`identity-pair-A1.json` and `identity-pair-A3.json`.

The identity proof of 18 November ran `--persistent` against the per-call path
without `--verify-once`. The application runs both together, so the pair is what
had to be proved, and `A1-A3-SUPERSEDED.md` listed it as owed.

All three options apply the same change on both paths, to the bit.

| option | identical | recordings | blocks | worst difference | recordings that differ | one bit probe detected | problems |
| --- | --- | --- | --- | --- | --- | --- | --- |
| A0 | yes | 20 | 4 | 0.0 | 0 | yes | none |
| A1 | yes | 20 | 4 | 0.0 | 0 | yes | none |
| A3 | yes | 20 | 4 | 0.0 | 0 | yes | none |

`one_bit_probe_detected` is the reading that makes the zeros worth having: the
comparison is shown to catch a single flipped bit before it is asked whether it
sees any difference. A check that cannot fail is not a check.

The receipts are not comparable as totals, because the per-call path builds an
encoder for every recording and the persistent path holds it. They are
comparable per build, and that is what the file reports:

| option | field | per call, per build | persistent, per build | agree |
| --- | --- | --- | --- | --- |
| A1 | `patched` | 12.667 | 12.667 | yes |
| A3 | `layers_replaced` | 189.0 | 189.0 | yes |

The persistent record of each run is the same: 2 builds done and 38 avoided for
the encoders, 1 done and 19 avoided for the phonetic one, 5.47 GiB of weights
held at the end.

Every one of the three started with between 12.77 and 12.87 GiB available and no
foreign process above 1 GiB. The times in these files are not a measurement and
say so: both paths run in one process on a shared machine, and the peak is not
the peak of a pass, because the release path runs first and leaves its own high
water mark behind.
