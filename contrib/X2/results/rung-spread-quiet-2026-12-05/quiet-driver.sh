#!/bin/bash
# The six ladders of PROTOCOL.md, in one pass, in the quiet window agreed with
# the other job on this machine on 5 December 2026.
#
# Every line is timestamped as it arrives, because the runner prints one line
# per duration when that duration finishes. That gives each duration's end
# instant and therefore its start, which is what decides whether a duration
# contained the pod watch's hourly ssh connection. The gate below tries to keep
# the hour out of every ladder, and the timestamps are what proves it did.
#
# Three gates, and each one refuses rather than warns:
#   the hour gate   a ladder does not start when the full hour is close
#   the quiet gate  a ladder does not start on a machine that is not quiet
#   the arm gate    nothing is measured until a not-a-measurement pass has
#                   written its record, so a window that is not ready produces
#                   one refusal and not six arms that look like they ran
#
# The deadline is honoured between ladders and never inside one. A ladder cut in
# half would write a record covering four durations of six, and the runner's
# completeness guard would refuse it, which is the guard working but wastes the
# window. So the driver asks before starting whether the next ladder fits.
set -u
# The root below was a literal path of the machine this ran on until 6
# December 2026. It is derived now, from the location of this script, so
# the file names no machine. Same root, same run, nothing else changed.
REPO="$(dirname "$(dirname "$(git -C "$(dirname "${BASH_SOURCE[0]}")" rev-parse --show-toplevel)")")"
WT="$REPO/work/wt-x2"
PY="$REPO/.venv/bin/python"
OUT="$REPO/work/x2-products/rung-spread-quiet-2026-12-05"
LOG="$OUT/quiet.log"
CAP_GIB=11
# The window closes here, as agreed with the other job on this machine. Between ladders the
# driver asks whether a ladder of this many seconds still fits.
DEADLINE="${DEADLINE:-19:40}"
LADDER_SECONDS="${LADDER_SECONDS:-900}"
mkdir -p "$OUT"
cd "$WT" || exit 1

stamp() { while IFS= read -r l; do printf '%s %s\n' "$(date '+%H:%M:%S')" "$l"; done; }
say() { printf '\n######## %s ########\n' "$*"; }
available () { awk '/^MemAvailable:/ {printf "%.2f", $2/1048576}' /proc/meminfo; }
load1 () { cut -d' ' -f1 /proc/loadavg; }
now_epoch () { date '+%s'; }

# Seconds until the next full hour. The pod watch opens one ssh connection then.
to_the_hour () { echo $((3600 - $(date '+%s') % 3600)); }

# The hour gate. A ladder takes about thirteen minutes, so a ladder started with
# less than fourteen minutes to the hour would contain the event. Waiting is
# cheap and a contaminated 120 s rung is not.
wait_past_hour () {
 local left
 left=$(to_the_hour)
 if [ "$left" -lt 840 ]; then
  printf 'hour gate: %s s to the full hour, which is less than 840, so waiting %s s for it to pass\n' \
    "$left" "$((left + 25))"
  sleep $((left + 25))
  printf 'hour gate: the hour has passed, %s s to the next one\n' "$(to_the_hour)"
 else
  printf 'hour gate: %s s to the full hour, a ladder fits before it\n' "$left"
 fi
}

# The quiet gate. Waits up to ten minutes for the machine to settle, because the
# other job on this machine's suite leaves the one minute load average high for a while
# after it ends, and refusing on that would throw the window away.
wait_quiet () {
 local tries=0 free load
 while [ "$tries" -lt 60 ]; do
  free=$(available); load=$(load1)
  if awk -v f="$free" -v l="$load" 'BEGIN{exit !(f >= 10.5 && l < 0.70)}'; then
   printf 'quiet gate: MemAvailable %s GiB, load %s, both inside the gate\n' "$free" "$load"
   return 0
  fi
  printf 'quiet gate: MemAvailable %s GiB, load %s, waiting (%s)\n' "$free" "$load" "$tries"
  tries=$((tries + 1)); sleep 10
 done
 printf 'quiet gate: still not quiet after ten minutes, MemAvailable %s GiB, load %s\n' "$free" "$load"
 return 1
}

fits () {
 local close
 close=$(date -d "today $DEADLINE" '+%s' 2>/dev/null) || return 0
 [ $(( $(now_epoch) + LADDER_SECONDS )) -le "$close" ]
}

# One ladder. $1 option, $2 replicate, then any extra flags.
arm() {
 local option=$1 replicate=$2; shift 2
 say "$option/$replicate  start $(date '+%H:%M:%S')"
 printf 'MemAvailable %s GiB   load %s   swap in use %s kB\n' \
   "$(available)" "$(load1)" "$(awk '/SwapTotal/{t=$2} /SwapFree/{f=$2} END{print t-f}' /proc/meminfo)"
 local t0=$SECONDS
 systemd-run --user --scope --quiet -p MemoryMax="${CAP_GIB}G" -p MemorySwapMax=0 -- \
   "$PY" -u contrib/X2/cost_run.py --option "$option" \
     --recordings "$REPO/work/E1/recordings" \
     --record "$REPO/work/E1/recordings/recordings.json" \
     --resources "$REPO/speech/resources" \
     --threads 4 --replicate "$replicate" \
     --output "$OUT" "$@" 2>&1
 local rc=$?
 printf '%s/%s: exit %s in %s s, end %s, MemAvailable %s GiB\n' \
   "$option" "$replicate" "$rc" "$((SECONDS - t0))" "$(date '+%H:%M:%S')" "$(available)"
}

{
 say "the quiet window, $(date '+%Y-%m-%dT%H:%M:%S%z'), deadline $DEADLINE"
 printf 'MemTotal %s kB  SwapTotal %s kB\n' \
   "$(awk '/MemTotal/{print $2}' /proc/meminfo)" "$(awk '/SwapTotal/{print $2}' /proc/meminfo)"
 printf 'the pod watch opens one ssh connection on the full hour and is not suspended\n'
 printf 'ceiling %s GiB on the process with swap denied, both halves, four threads\n' "$CAP_GIB"

 wait_quiet || { say 'the machine never went quiet, so no arm ran and this window has no figure'; exit 3; }

 # The arm gate. Not a measurement: it exists to prove the flags are the flags
 # and to refuse early if the runner will refuse at all.
 arm A0 gate-not-a-measurement --seconds 15 \
   --reason-for-missing 'this pass is not a measurement and its figures are discarded. It runs one of the six durations on purpose, to confirm that the flags PROTOCOL.md names are the flags the runner has and to be the gate for the six ladders of the window, so that a window which is not ready produces one refusal instead of six arms that look like they ran.'
 if [ ! -f "$OUT/cost-A0-gate-not-a-measurement.json" ]; then
  say 'the gate pass wrote no record, so no ladder is attempted and this window has no figure'
  printf 'Read the runner refusal above, fix what it names, and run this again.\n'
  exit 1
 fi

 for replicate in q1 q2 q3; do
  for option in A0 A1; do
   if ! fits; then
    say "the deadline $DEADLINE is closer than one ladder, so $option/$replicate did not run and nothing after it did either"
    break 2
   fi
   wait_past_hour
   arm "$option" "$replicate" --seconds 15 30 45 60 90 120
  done
 done

 say "the window is done at $(date '+%H:%M:%S')"
 ls -1 "$OUT"/cost-*.json | sed 's|.*/||'
} 2>&1 | stamp > "$LOG"
echo "QUIET_TERMINOU $? $(date -Is) log=$LOG"
