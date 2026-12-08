#!/usr/bin/env bash
# The single test reading of A3 of amendment 13, in two steps.
#
# Step one adapts the A3 train store into a manifest the evaluator can read.
# Step two fits on that train store and predicts the adapted test store, matched
# to the A0 baseline: S1 to S4, 2000 resamples, seed 42, 6 threads, 300 epochs
# for S4. The ceiling carries both halves, as every measurement in this module
# does, even though nothing here is a cost figure.
#
# No figure of this run is a timing figure. The machine is shared with another
# job on this machine and the log says so, which is the condition amendment 13 requires to
# be recorded rather than assumed.
set -u
# The root below was a literal path of the machine this ran on until 6
# December 2026. It is derived now, from the location of this script, so
# the file names no machine. Same root, same run, nothing else changed.
ROOT="$(dirname "$(dirname "$(git -C "$(dirname "${BASH_SOURCE[0]}")" rev-parse --show-toplevel)")")"
PY="$ROOT/.venv/bin/python"
X2="$ROOT/work/wt-x2/contrib/X2"
X4="$ROOT/work/wt-x4/contrib/X4"
TRAIN_PRODUCT="$ROOT/work/x2-products/a3-train-2026-12-05"
TEST_ADAPTED="$ROOT/work/x2-products/a3-test-2026-12-05/adapted/manifest.json"
OUT="$ROOT/work/x2-products/a3-test-reading"
LOG="$OUT/a3-test-reading.log"
CAP_GIB="${CAP_GIB:-8}"

mkdir -p "$OUT"
export OOLLIM_X4_MODULE="$X4"

avail() { awk '/^MemAvailable:/ {printf "%.2f", $2/1048576}' /proc/meminfo; }

{
 echo "=== A3 test reading start $(date -Is), MemAvailable $(avail) GiB ==="
 echo "=== matched to the A0 baseline: systems S1,S2,S3,S4, resamples 2000, seed 42, threads 6, s4 epochs 300 ==="
 echo "=== the machine is shared with another job on this machine. No figure here is a timing figure ==="
 echo "=== ceiling ${CAP_GIB} GiB with no swap, both halves, though nothing here is a cost figure ==="
} | tee -a "$LOG"

if [ ! -f "$TRAIN_PRODUCT/features/features-A3.npz" ]; then
 echo "the train store is not there yet: $TRAIN_PRODUCT/features/features-A3.npz" | tee -a "$LOG"
 exit 2
fi

# The adapter is not hashed into any cache key, so nothing refuses if it changed
# between the test side and this one. That makes it worth recording by hand: the
# test side was adapted earlier today and this side is adapted now.
echo "adapter $X2/x4_cache_adapter.py sha256 $(sha256sum "$X2/x4_cache_adapter.py" | cut -d' ' -f1)" | tee -a "$LOG"
echo "evaluator $X4/evaluate.py sha256 $(sha256sum "$X4/evaluate.py" | cut -d' ' -f1)" | tee -a "$LOG"

echo "--- adapting the A3 train store ---" | tee -a "$LOG"
"$PY" "$X2/x4_cache_adapter.py" \
  --manifest "$ROOT/work/X4/train-features/manifest.json" \
  --store "$TRAIN_PRODUCT/features/features-A3.npz" \
  --output "$TRAIN_PRODUCT/adapted" 2>&1 | tee -a "$LOG"
TRAIN_ADAPTED="$TRAIN_PRODUCT/adapted/manifest.json"
if [ ! -f "$TRAIN_ADAPTED" ]; then
 echo "the adapter wrote no manifest at $TRAIN_ADAPTED" | tee -a "$LOG"
 exit 3
fi

for m in "$TRAIN_ADAPTED" "$TEST_ADAPTED"; do
 echo "manifest $m sha256 $(sha256sum "$m" | cut -d' ' -f1)" | tee -a "$LOG"
done

# The adapter writes a contract beside each adapted manifest. The two sides have
# to agree on the extractor and the wrapper, or the scorer is fitted on features
# produced one way and applied to features produced another.
"$PY" - "$TRAIN_PRODUCT/adapted/contract.json" \
        "$ROOT/work/x2-products/a3-test-2026-12-05/adapted/contract.json" <<'INNER' 2>&1 | tee -a "$LOG"
import json, sys
train, test = (json.load(open(p)) for p in sys.argv[1:3])
for field in ('extractor_sha256', 'wrapper_sha256'):
    same = train.get(field) == test.get(field)
    print('%-18s %s  train %s  test %s'
          % (field, 'same' if same else 'DIFFERS', train.get(field),
             test.get(field)))
    if not same:
        raise SystemExit('the two sides were produced by different code, so a '
                         'scorer fitted on one does not describe the other')
print('the manifests differ by design, train %s against test %s'
      % (train.get('manifest_sha256'), test.get('manifest_sha256')))
INNER
# PIPESTATUS and not $?: the pipe ends in tee, which succeeds whatever python
# did, so reading $? here would make this guard unable to fire.
if [ "${PIPESTATUS[0]}" -ne 0 ]; then
 echo "ABORTED: the two halves do not agree on the code that made them" | tee -a "$LOG"
 exit 5
fi

echo "--- the reading ---" | tee -a "$LOG"
systemd-run --user --scope -p "MemoryMax=${CAP_GIB}G" -p MemorySwapMax=0 -- \
 "$PY" "$X4/evaluate.py" \
  --train "$TRAIN_ADAPTED" \
  --test "$TEST_ADAPTED" \
  --systems S1,S2,S3,S4 \
  --resamples 2000 \
  --seed 42 \
  --threads 6 \
  --s4-epochs 300 \
  --output "$OUT/evaluation" 2>&1 | tee -a "$LOG"
# Same trap as the guard below: the pipe ends in tee, so $? is tee's status and
# a failed reading would be recorded as a success and then compared against a
# metrics.json from an earlier run.
code=${PIPESTATUS[0]}
# Matched is a claim about two records, so it is read from them rather than
# asserted. The A1 reading of 4 December is the comparison this module already
# published, and its run block carries the resamples, the seed, the smoke flag
# and the digest of the evaluator.
A1="$ROOT/work/x2-products/a1-test-reading/evaluation/metrics.json"
A3="$OUT/evaluation/metrics.json"
if [ "$code" -eq 0 ] && [ -f "$A3" ] && [ -f "$A1" ]; then
 "$PY" - "$A1" "$A3" <<'INNER' 2>&1 | tee -a "$LOG"
import json, sys
a, b = (json.load(open(p))['run'] for p in sys.argv[1:3])
fields = ('resamples', 'seed', 'smoke_test', 'code_sha256', 'ridge_code_sha256',
          'fusion_code_sha256', 'test_manifest_sha256')
for field in fields:
    same = a.get(field) == b.get(field)
    print('%-24s %s  A1 %s  A3 %s'
          % (field, 'same' if same else 'DIFFERS', a.get(field), b.get(field)))
print('the train manifests differ by design, since each option fits on its own '
      'store: A1 %s against A3 %s'
      % (a.get('train_manifest_sha256'), b.get('train_manifest_sha256')))
INNER
fi
echo "=== A3 test reading exit $code at $(date -Is), MemAvailable $(avail) GiB ===" | tee -a "$LOG"
exit $code
