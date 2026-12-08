# The two drivers of the A3 test reading

Committed at 15:00 on 5 December 2026, before the reading they run has produced
anything, so that what ran is on the record rather than described afterwards.

- `extract-driver.sh` writes A3 features. `SIDE=test` does the official test
  partition and `SIDE=train` the training partition. Both are needed: the
  scorer of this reading is fitted on features produced the same way as the ones
  it predicts on, so fitting on an A0 store and predicting on an A3 store would
  be a mismatched pipeline and not a reading of A3. The test side ran today and
  the train side is running.
- `reading-driver.sh` adapts the A3 train store, checks that both adapted sides
  were produced by the same extractor and wrapper, runs the evaluation matched to
  the A0 baseline, and then compares its own record against the A1 reading of 4
  December field by field.

## What the drivers refuse

Each guard is here because the thing it refuses can happen quietly.

- The extract driver refuses to start when `MemAvailable` is below the ceiling
  plus 1.5 GiB, because the ceiling can only threaten the other job on this machine's work if
  the machine is already short.
- The reading driver refuses when the two sides disagree on
  `extractor_sha256` or `wrapper_sha256`, naming both. The adapter is hashed
  into no cache key, so nothing else would notice.
- Both read an exit status with `${PIPESTATUS[0]}` and not `$?`, because
  the commands end in `tee` and `$?` is then tee's status. That was a live
  defect in the reading driver: a failed evaluation would have been recorded as
  exit 0 and then compared against an earlier run's `metrics.json`. Proven with
  `python3 -c 'raise SystemExit(5)' | tee /dev/null`, which gives `$?` 0 and
  `PIPESTATUS[0]` 5.

## What they do not produce

No timing and no memory figure. Both carry `--not-a-measurement` with a reason,
the machine is shared with another job and the logs say so. The ceiling is
set with both halves, `MemoryMax` and `MemorySwapMax=0`, because without the
second a peak is a lower bound.
