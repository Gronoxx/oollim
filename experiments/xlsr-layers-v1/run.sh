#!/bin/bash
set -euo pipefail
WORK=/home/speechtrain/xlsr-layers-v1
cd "$WORK/code"
PY=/home/speechtrain/interlanguage-xlsr/xlsr/.venv/bin/python
export OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=4 MKL_NUM_THREADS=4
exec 9>"$WORK/queue.lock"
flock -n 9 || { echo 'Existing worker owns queue'; exit 1; }
trap 'echo "FAILED: inspect run.log; no app or deployed head changed."' ERR
"$PY" -c 'import importlib.metadata as m; print("\n".join(sorted(str(d.metadata["Name"])+"=="+d.version for d in m.distributions())))'  > "$WORK/environment.txt"
"$PY" -u experiments/xlsr-layers-v1/baseline.py --work "$WORK"
"$PY" -u experiments/xlsr-layers-v1/extract.py --work "$WORK" --smoke
"$PY" -u experiments/xlsr-layers-v1/extract.py --work "$WORK"
"$PY" -u experiments/xlsr-layers-v1/compare.py --work "$WORK"
"$PY" -u experiments/xlsr-layers-v1/extract.py --work "$WORK" --cross
"$PY" -u experiments/xlsr-layers-v1/compare.py --work "$WORK" --cross
printf 'ALL_LAYER_TESTS_COMPLETE\n'
