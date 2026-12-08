#!/bin/bash
# The pass over the official test rows for option A3, which amendment 13 fixes.
#
# Why this pass exists: amendment 3 line 45 reads the official test partition
# once for every option, as confirmation, and A3 is the last option that owes
# it. A3's features do not exist on the test side, so the reading needs a pass
# first. Writing features of test rows spends no reading of the human scores.
#
# Why it is --persistent with --recheck-first-every and not a reference store.
#   extract_option.py refuses --persistent without a running re-check, and the
#   store's re-check is a bitwise comparison of the blocks the option leaves
#   untouched. UNTOUCHED_BY gives A3 an empty tuple, since it replaces all 567
#   linear layers, so the store has nothing to compare and the tool refuses it.
#   The first run of this driver went per-call instead, and that measured 52.4 s
#   a recording: 36.4 h for 2,500, because every recording rebuilt four encoders
#   and re-quantized 567 layers. The A1 test pass ran at 3.2 s a recording with
#   --persistent, so the difference is the path and not the option.
#   So the persistent path is used with the second route: the first recording of
#   the pass is extracted again every N recordings by the same held scorer and
#   has to come back bit for bit. That covers the whole vector rather than one
#   block. It cannot see a difference constant from the second call onward,
#   which is what results/persistent-identity-by-option/identity-A3.json
#   measures: the two paths identical over twenty recordings, with a one bit
#   probe that detected.
#
# The control, as amendment 13 fixes it: the installer receipt. The run is
# refused if the option reached no instance, and the vectors are compared
# against the existing A3 record afterwards. That is stronger than a block
# comparison because it covers the whole vector.
#
# Four threads, because the store this is read beside was built at four and a
# pass at three does not reproduce it.
#
# The ceiling is on the process and both halves are set, because without
# MemorySwapMax a peak is a lower bound and not a peak. The ceiling is here to
# protect the machine, which another job on this machine is training on: if this pass wants
# more than the ceiling it dies with 137 and nothing of theirs does.
#
# No cost figure comes out of this. The time it takes is the duration of a job.
set -u
# The root below was a literal path of the machine this ran on until 6
# December 2026. It is derived now, from the location of this script, so
# the file names no machine. Same root, same run, nothing else changed.
W="$(dirname "$(git -C "$(dirname "${BASH_SOURCE[0]}")" rev-parse --show-toplevel)")"
PY="$(dirname "$W")/.venv/bin/python"
# SIDE picks the partition. The test side is the confirmation reading of
# amendment 3. The train side is needed because the scorer of that reading is
# fit on features produced the same way as the ones it predicts on: the A1
# reading of 4 December used an A1 train store, x2-products/a1-test-reading/
# cache-train/manifest.json, whose features_sha256 differs from the X4 store's,
# so fitting on A0 features and predicting on A3 features would be a mismatched
# pipeline and not a reading of A3.
SIDE="${SIDE:-test}"
case "$SIDE" in
  test)  STORE="$W/X4/test-features";  OUT="$W/x2-products/a3-test-2026-12-05" ;;
  train) STORE="$W/X4/train-features"; OUT="$W/x2-products/a3-train-2026-12-05" ;;
  *) echo "SIDE must be test or train, not $SIDE"; exit 2 ;;
esac
RES="$W/wt-x2/speech/resources"
MANIFEST="$STORE/manifest.json"
THREADS=4
CAP_GIB=${CAP_GIB:-9}
LIMIT="${1:-0}"
RECHECK="${RECHECK:-50}"
REASON="the A3 $SIDE partition pass of amendment 13, whose product is wanted and whose timing is not, on a machine another job on this machine is training on"
export XDG_RUNTIME_DIR="${XDG_RUNTIME_DIR:-/run/user/$(id -u)}"
available () { awk '/^MemAvailable:/ {printf "%.2f", $2/1048576}' /proc/meminfo; }

missing=0
for needed in "$PY" "$RES" "$MANIFEST"; do
  if [ ! -e "$needed" ]; then echo "FALTA $needed"; missing=1; fi
done
[ "$missing" -eq 0 ] || { echo "ABORTED: an input is missing"; exit 2; }

# The one guard that is about the other job on this machine rather than about this pass. The
# ceiling cannot threaten them unless the machine is already short, so the pass
# refuses to start when what is available is below the ceiling plus a margin.
free_now=$(available)
need=$(awk -v c="$CAP_GIB" 'BEGIN{print c + 1.5}')
if awk -v f="$free_now" -v n="$need" 'BEGIN{exit !(f < n)}'; then
  echo "ABORTED: MemAvailable $free_now GiB, below the cap $CAP_GIB plus margin ($need)"
  exit 4
fi

mkdir -p "$OUT"
if [ "$LIMIT" != "0" ]; then OUT="$OUT/smoke-$LIMIT${TAG:+-$TAG}"; mkdir -p "$OUT"; fi
log="$OUT/extract-A3.log"
echo "=== extract A3 over the $SIDE rows, start $(date -Is), threads $THREADS, limit $LIMIT, cap ${CAP_GIB}G, MemAvailable $free_now GiB ===" > "$log"
cd "$W/wt-x2" || exit 2
cmd=("$PY" -u contrib/X2/extract_option.py
     --option A3 --manifest "$MANIFEST" --resources "$RES"
     --output "$OUT/features" --threads "$THREADS"
     --verify-once --trim
     --persistent --recheck-first-every "$RECHECK"
     --cache "$OUT/cache"
     --not-a-measurement "$REASON")
if [ "$LIMIT" != "0" ]; then cmd+=(--limit "$LIMIT"); fi
systemd-run --user --scope --quiet -p MemoryMax="${CAP_GIB}G" -p MemorySwapMax=0 -- \
  "${cmd[@]}" >> "$log" 2>&1
code=$?
echo "=== extract A3 ($SIDE) exit $code at $(date -Is), MemAvailable $(available) GiB ===" >> "$log"
[ "$code" -eq 0 ] && touch "$OUT/DONE-EXTRACT"
echo "EXTRACT_TERMINOU $code $(date -Is) log=$log"
