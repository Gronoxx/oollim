#!/bin/bash
# The eight ladders of RETAKE-PROTOCOL.md, in one pass, on configuration 1.
#
# Every line of the runner is timestamped as it arrives, because the runner
# prints one line per duration when that duration finishes. That gives the end
# instant of each duration and therefore its start, which is what decides
# whether a duration contained the other job on this machine's hourly :00 event and has to
# be measured again. A log without those instants would make the whole arm
# suspect instead of one duration.
set -u
# The root below was a literal path of the machine this ran on until 6
# December 2026. It is derived now, from the location of this script, so
# the file names no machine. Same root, same run, nothing else changed.
REPO="$(dirname "$(dirname "$(git -C "$(dirname "${BASH_SOURCE[0]}")" rev-parse --show-toplevel)")")"
WT="$REPO/work/wt-x2"
PY="$REPO/.venv/bin/python"
OUT="$REPO/work/x2-products/retake-2026-12-05"
LOG="$OUT/retake.log"
mkdir -p "$OUT"
cd "$WT" || exit 1

stamp() { while IFS= read -r l; do printf '%s %s\n' "$(date '+%H:%M:%S')" "$l"; done; }

say() { printf '\n######## %s ########\n' "$*"; }

# One ladder. $1 label, $2 option, $3 replicate, $4 ceiling yes|no, then any
# extra flags. The ceiling is per arm and not global, because one of the eight
# is the no-ceiling arm and running it under a ceiling would destroy it.
arm() {
 local label=$1 option=$2 replicate=$3 ceiling=$4; shift 4
 # label names the arm in the log. The file name comes from the runner, out of
 # the option and the replicate, which is what makes the retake's names match
 # the configuration 2 names they replace.
 say "$label  start $(date '+%H:%M:%S')"
 printf 'MemAvailable %s kB   loadavg %s\n' \
   "$(awk '/MemAvailable/{print $2}' /proc/meminfo)" "$(cut -d' ' -f1-3 /proc/loadavg)"
 local t0=$SECONDS
 local cmd=("$PY" -u contrib/X2/cost_run.py --option "$option"
            --recordings "$REPO/work/E1/recordings"
            --record "$REPO/work/E1/recordings/recordings.json"
            --resources "$REPO/speech/resources"
            --threads 4 --replicate "$replicate"
            --output "$OUT" "$@")
 if [ "$ceiling" = yes ]; then
  systemd-run --user --scope --quiet -p MemoryMax=11G -p MemorySwapMax=0 -- "${cmd[@]}" 2>&1
 else
  "${cmd[@]}" 2>&1
 fi
 local rc=$?
 printf '%s: exit %s in %s s, end %s\n' "$label" "$rc" "$((SECONDS - t0))" "$(date '+%H:%M:%S')"
}

{
 say "retake on configuration 1, $(date '+%Y-%m-%dT%H:%M:%S%z')"
 printf 'host digest expected 6f52df75, machine:\n'
 printf '  MemTotal %s kB  swap %s kB\n' \
   "$(awk '/MemTotal/{print $2}' /proc/meminfo)" "$(awk '/SwapTotal/{print $2}' /proc/meminfo)"
 printf "the other job on this machine's hourly event falls on the minute :00\n"

 # Zero. Not a measurement: it exists only to prove the flags are the flags.
 # It is also the gate. The runner refuses under 10 GiB of MemAvailable, and
 # without this gate a window that is not ready yet would be met with eight
 # refusals in a row, each of which looks in the log like an arm that ran.
 arm confirmation-not-a-measurement A0 not-a-measurement yes --seconds 15 \
   --reason-for-missing 'this pass is not a measurement and its figures are discarded. It exists to confirm that the flags RETAKE-PROTOCOL.md names are the flags the runner has, and to be the gate for the arms below, so it runs one of the six durations on purpose. The first attempt of it, at 01:31 on 5 December 2026, was refused by the runner for omitting this very argument, which is the completeness guard working: a cost file that quietly covers one duration of six would read as the protocol measurement.'
 # --output is a DIRECTORY and the runner names the file itself, as
 # cost-<option>-<replicate>.json. The first version of this passed a file path
 # and the runner made a directory of that name, so the pass succeeded with
 # exit 0 and the gate still refused because it looked for a file that was a
 # directory. The name checked here is the name the runner chooses.
 if [ ! -f "$OUT/cost-A0-not-a-measurement.json" ]; then
  say 'the confirmation pass wrote no record, so nothing below is attempted'
  cat <<'WHY'
The reason is in the runner's own words above and is not guessed here. The
first version of this message named the cleanliness guard as the likely cause,
and the first refusal was the completeness guard instead, so the message was
wrong about its own failure. Read the refusal, fix what it names, and run this
again. No arm ran, so no figure of this retake exists.
WHY
  exit 1
 fi

 # The seven under the ceiling, the no-E1 arm third so its known failure shows
 # early. It runs only the four durations that fit, because an OOM kill is
 # SIGKILL and would take the record with it, which is how configuration 2 ran
 # it too.
 arm A0 A0 '' yes --seconds 15 30 45 60 90 120
 arm A0-b A0 b yes --seconds 15 30 45 60 90 120
 arm A0-no-e1 A0 no-e1 yes --seconds 15 30 45 60 --no-e1 \
   --reason-for-missing 'at 90 s this arm passes the 11 GiB ceiling and the cgroup OOM killer ends it, as recorded for the configuration 2 run of 2 December 2026. An OOM kill is SIGKILL and would take this record with it, so the two long durations are attempted in a separate run whose kill is the evidence, and they are left unmeasured here rather than measured without the ceiling the rest of the ladder shares.'
 arm A1 A1 '' yes --seconds 15 30 45 60 90 120
 arm A1-b A1 b yes --seconds 15 30 45 60 90 120
 arm A3 A3 '' yes --seconds 15 30 45 60 90 120
 arm A3-b A3 b yes --seconds 15 30 45 60 90 120

 # Prediction 7 of the protocol. Expected to be killed and to write nothing.
 # The kill is contained by the cgroup and not by the machine.
 arm A0-no-e1-90-attempt A0 no-e1-90-attempt yes --seconds 90 --no-e1

 say 'the seven under the ceiling are done. The no-ceiling arm waits for the other job on this machine to confirm nothing of its own is resident'
 printf 'nothing else runs in this script. The no-ceiling arm is fired separately.\n'
} 2>&1 | stamp > "$LOG"
