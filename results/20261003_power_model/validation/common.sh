#!/usr/bin/env bash
# Shared helpers of the power-validation capture wrappers (SIMULATION ONLY; never a physical robot).
# Sourced by session1_bare.sh and session2_track.sh. Pre-registered plan: ../VALIDATION_PLAN.md.
#
# Safety rules built in:
#   * dry run unless the first argument is --go (prints every command that would run);
#   * refuses if the power logger does not exist yet (stage 2 not done) or another script is driving the simulator;
#   * GPU_HOLD must exist (no GPU training while recording; results/20261002_paper_completion/GPU_HOLD);
#   * waits for the render rate (IMU-rate probe) before each drive, like the E5 wrappers;
#   * every capture is appended to $OUT/manifest.jsonl with domain "sim" (the analysis input).
set -u
REPO=/home/holetown/resource_aware_exploration
cd "$REPO" || exit 2
PY=/home/holetown/hercules_ws/herculesvenv/bin/python
V=results/20261003_power_model/validation
PLANS=$V/plans
BARE=$V/plans/bare_layout
PROBE=results/20261002_paper_completion/captures/imu_rate_probe.py
HOLD=results/20261002_paper_completion/GPU_HOLD
PRIMARY=${PV_PRIMARY:-0.15}   # pre-registered primary fixed throttle (VALIDATION_PLAN.md section 4). Change it ONLY
                              # by the route-B rule of section 6, before the first drive, recorded in the plan
HIGH=(0.3 0.6)                # higher fixed throttles for the throttle-invariance test T4a
GO=0; [ "${1:-}" = "--go" ] && GO=1

say() { echo "$(date -u +%T) $*"; }
die() { echo "REFUSED: $*" >&2; exit 2; }

preflight() {
    # The logger is drive_straight_capture.py --log-wheel-energy (Husky1/wheel_energy.txt, plugin counters);
    # wheel_energy_to_power.py turns it into the Husky1/power.txt + power_info.json interface (plan section 2).
    if ! grep -q "log-wheel-energy" scripts/drive_straight_capture.py || [ ! -f "$V/wheel_energy_to_power.py" ]; then
        [ $GO -eq 1 ] && die "the wheel-energy logger or its converter is missing"
        echo "WARNING (dry run): the wheel-energy logger or converter is missing; --go will refuse"
    fi
    [ -f "$PLANS/slope_paths.json" ] || die "run python3 $V/make_plans.py first"
    if [ $GO -eq 1 ]; then
        [ -f "$HOLD" ] || die "create $HOLD first (no GPU training while recording)"
        pgrep -f "drive_straight_capture.py|tt_capture_run.py|run_route_session.py|survey_topview.py" >/dev/null \
            && die "another script is driving the simulator (only one may)"
        "$PY" scripts/sim_status.py >/dev/null 2>&1 || die "simulator not reachable (rae status)"
    fi
}

start_out() {   # $1 = session name -> OUT folder with manifest + log
    OUT=$V/runs/$(date -u +%Y%m%d_%H%M%S)_$1
    if [ $GO -eq 1 ]; then mkdir -p "$OUT"; else OUT=$V/runs/DRYRUN_$1; fi
    MAN=$OUT/manifest.jsonl
    say "output folder: $OUT  (manifest: $MAN)"
}

wait_render() {
    [ $GO -eq 1 ] || return 0
    local w=0 r
    until r=$("$PY" "$PROBE" "${RENDER_MIN:-45}" 2>&1); do   # RENDER_MIN: 35 under t.MaxFPS 40 (T7), else 45
        [ $((w % 10)) -eq 0 ] && say "  waiting for render rate: $(echo "$r" | tail -1)"
        w=$((w+1)); sleep 30
    done
    say "  $(echo "$r" | tail -1)"
}

# run_tt TAG 'JSON fields' tt_capture_run.py-args...   (one retry if nothing was driven)
convert() {     # wheel_energy.txt -> power.txt + power_info.json; a failure is logged, never repaired
    local r
    if r=$("$PY" "$V/wheel_energy_to_power.py" "$1" 2>&1); then say "  converted: $(echo "$r" | tail -1)"
    else say "  CONVERT FAILED $1: $(echo "$r" | tail -2 | tr '\n' ' ')"; echo "CONVERT_FAILED $1" >> "$OUT/session.log"; fi
}

run_tt() {
    local tag=$1 fields=$2; shift 2
    local cmd=("$PY" scripts/tt_capture_run.py --tag-prefix "$tag" "$@" --log-wheel-energy)
    if [ $GO -eq 0 ]; then echo "  [dry] ${cmd[*]}   -> manifest {$fields}"; return 0; fi
    local attempt out cap
    for attempt in 1 2; do
        wait_render
        say "=== $tag (attempt $attempt): ${cmd[*]}"
        out=$("${cmd[@]}" 2>&1); echo "$out" >> "$OUT/session.log"
        echo "$out" | grep -E "PLACE FAILED|CAPTURE FAILED|CAPTURE_DIR|STUCK|Traceback|Error" | tail -6
        cap=$(echo "$out" | sed -n 's/^CAPTURE_DIR \(.*\)$/\1/p' | tail -1)
        if [ -n "$cap" ]; then
            convert "$cap"
            echo "{\"capture\": \"$cap\", $fields, \"domain\": \"sim\"}" >> "$MAN"
            return 0
        fi
    done
    say "--- $tag: no capture after 2 attempts (recorded as missing in session.log)"
    echo "MISSING $tag {$fields}" >> "$OUT/session.log"
}

console() {     # read-only-for-motion console command (e.g. t.MaxFPS); never p.Vehicle.* (debug overrides)
    if [ $GO -eq 0 ]; then echo "  [dry] simRunConsoleCommand('$1')"; return 0; fi
    "$PY" - "$1" <<'PYEOF'
import sys
sys.path.insert(0, "/home/holetown/resource_aware_exploration/scripts")
import run_route_session as rrs
c = rrs.airsim.CarClient(port=41452, timeout_value=10); c.confirmConnection()
print("console", sys.argv[1], "->", c.simRunConsoleCommand(sys.argv[1]))
PYEOF
}
