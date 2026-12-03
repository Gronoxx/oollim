#!/bin/bash
set -euo pipefail
WORK=/home/speechtrain/all-encoder-layers-v1
CODE=/home/speechtrain/xlsr-layers-v1/code
PY=/home/speechtrain/interlanguage-xlsr/xlsr/.venv/bin/python
mkdir -p "$WORK"
cd "$CODE"
exec 9>"$WORK/queue.lock"
flock -n 9 || exit 1
trap 'echo "FAILED: no deployed model changed; inspect run.log"' ERR
for encoder in xeus phoneticxeus; do
 "$PY" -u experiments/all-encoder-layers-v1/extract.py --work "$WORK" --encoder "$encoder" --smoke
 "$PY" -u experiments/all-encoder-layers-v1/extract.py --work "$WORK" --encoder "$encoder"
done
"$PY" -u experiments/all-encoder-layers-v1/sweep.py --work "$WORK" --xlsr-work /home/speechtrain/xlsr-layers-v1
echo ALL_ENCODER_LAYER_TESTS_COMPLETE
