#!/usr/bin/env bash
# Step 3 of docs/plans/TRAJECTORY_OUTCOME_PLAN_2026-10-01.md: the simulator outcome-capture set (SIMULATION ONLY;
# never a physical robot). 30 drives in three blocks, LiDAR (10 Hz) and wheel-energy logging ON in every drive:
#   S  slopes, bare ground (all TT_* props destroyed first): uphill C2 / C4 / C1 / B, nominal 0.9 and 0.5 m/s   (7)
#   T  training layout (seed 0, Region A), rebuilt and checked identical to results/20260926_test_track:
#      straight lanes 0.9 / 0.7 / 0.5 / fixed 0.15, S-curves kappa 0.07 / 0.25 / 0.50, obstacle passes 1 / 2 / 3 m (13)
#   H  held-out layout (seed 1), rebuilt and checked identical to results/20260926_test_track_heldout:
#      straight 0.9 / 0.7 / 0.5 / fixed 0.15, S-curves, obstacle passes 1.5 / 2.5 m                              (10)
# Every drive is southbound (uphill on the Region A track) or uphill on a slope: the simulated Husky has no gradual
# brake (results/20261001_step2_brake_logging), D-016 option (b). No 1.3 m/s drive: the governor caps the Husky at
# 0.85 m/s (results/20261003_power_model/SIM_SIGNALS.md), see README.md.
# Controller: PI with the brake off and a 0.02 throttle floor (calibrated 2026-10-02: no stop-and-go), stuck after 5 s;
# below the governor the speed is NOT held on flat or downhill ground (README.md: speed levels).
#
# Usage:  capture_set.sh               dry run: prints every command, writes nothing, touches no simulator
#         capture_set.sh --go          drives the SIMULATED Husky (only when no other agent drives the simulator)
#         BLOCKS="T H" capture_set.sh  only some blocks (default "S T H")
# Helpers (dry run, preflight refusals, render-rate wait, retry once, wheel-energy conversion, manifest) come from
# results/20261003_power_model/validation/common.sh. Captures -> experiments/<stamp>_to_*_capture;
# manifest + session log -> results/20261006_trajectory_captures_prep/runs/<stamp>_capture_set/.
# Afterwards: restart the drone follower (project rule); labels: scripts/trajectory_outcomes.py on the manifest captures.
source /home/holetown/resource_aware_exploration/results/20261003_power_model/validation/common.sh
P=results/20261006_trajectory_captures_prep
TP=$P/plans/trajectory_paths.json
BLOCKS=${BLOCKS:-"S T H"}
LIDAR=(--lidar-hz 10)
FRONT=(); [ "${FRONT_HZ:-0}" != 0 ] && FRONT=(--front-hz "$FRONT_HZ")   # front camera off by default (render load)
COMMON=(--stuck-s 5 "${LIDAR[@]}" "${FRONT[@]}")
PATHF=(--lookahead 1.5 --steer-kp 3.0)    # pure pursuit as the power-validation turns (followed R 3 m circles)

start_out() {   # override of common.sh: runs live in this folder, not in validation/runs
    OUT=$P/runs/$(date -u +%Y%m%d_%H%M%S)_$1
    if [ $GO -eq 1 ]; then mkdir -p "$OUT"; else OUT=$P/runs/DRYRUN_$1; fi
    MAN=$OUT/manifest.jsonl
    say "output folder: $OUT  (manifest: $MAN)"
}

ctl() {   # ctl v|fixed -> controller arguments; v = nominal reference speed (m/s)
    if [ "$1" = fixed ]; then echo "--speed 0.85 --fixed-throttle 0.15"
    else echo "--speed $1 --brake-kp 0 --min-throttle 0.02"; fi
}
fields() {  # fields BLOCK LAYOUT KIND V EXTRA-JSON
    local v=$4 c="pi"
    [ "$v" = fixed ] && { v=0.85; c="fixed"; }
    echo "\"study\": \"trajectory_outcomes_step3\", \"block\": \"$1\", \"layout\": \"$2\", \"kind\": \"$3\", \"v_ref_nominal\": $v, \"controller\": \"$c\"${5:+, $5}, \"lidar_hz\": 10, \"log_wheel_energy\": true"
}

rebuild() {  # rebuild SEED ORDER RECORD_DIR OUTNAME -> L (layout dir); refuses on any difference with the record
    local seed=$1 order=$2 rec=$3
    L=$OUT/$4
    local build=(scripts/build_test_track.py --seed "$seed" ${order:+--order "$order"} --out "$L" --ground-cache "$rec/ground_grid_collision.npz")
    say "## park the Husky at (9, 9) outside the strips, rebuild seed $seed, compare with $rec"
    if [ $GO -eq 0 ]; then
        echo "  [dry] Rig(20, 4).place(9.0, 9.0, 0.0)   (park, as results/20261001_step3_outcome_drives/run_batch.py)"
        echo "  [dry] $PY ${build[*]}"
        echo "  [dry] compare objects of $L/layout_objects.json with $rec/layout_objects.json (refuse the block if different)"
        return 0
    fi
    "$PY" -c "import sys; sys.path.insert(0,'scripts'); import run_route_session as r; g=r.Rig(20.0,4.0); print('PARK', g.place(9.0, 9.0, 0.0, print) or 'ok')" \
        > "$OUT/park_seed$seed.txt" 2>&1
    "$PY" "${build[@]}" > "$L.build.txt" 2>&1 || { say "BUILD FAILED (see $L.build.txt): block skipped"; return 1; }
    "$PY" - "$L/layout_objects.json" "$rec/layout_objects.json" <<'PYEOF' || { say "rebuilt track differs from the record: block skipped"; return 1; }
import json, sys
a, b = (json.load(open(p))["objects"] for p in sys.argv[1:3])
print(f"track identical to the record: {a == b}")
sys.exit(0 if a == b else 1)
PYEOF
}

lane() {    # lane BLOCK LAYOUT TAG RUN E V
    local b=$1 lay=$2 tag=$3 k=$4 e=$5 v=$6
    run_tt "$tag" "$(fields "$b" "$lay" straight "$v" "\"lane_e\": $e, \"direction\": \"south\", \"kappa_peak\": 0.0")" \
        --run "$k" --layout-dir "$L" --lane-e "$e" --direction south $(ctl "$v") "${COMMON[@]}"
}
path() {    # path BLOCK LAYOUT KIND TAG RUN PATHNAME V EXTRA-JSON
    local b=$1 lay=$2 kind=$3 tag=$4 k=$5 pn=$6 v=$7 x=$8
    run_tt "$tag" "$(fields "$b" "$lay" "$kind" "$v" "\"path\": \"$pn\", $x")" \
        --run "$k" --layout-dir "$L" --waypoints "$TP" --path-name "$pn" $(ctl "$v") "${COMMON[@]}" "${PATHF[@]}"
}

preflight
[ -f "$TP" ] || die "run python3 $P/make_plans.py first"
start_out capture_set
say "blocks: $BLOCKS; plans: $TP + $PLANS/slope_paths.json; LiDAR 10 Hz, wheel energy on, front camera ${FRONT_HZ:-0} Hz"

case " $BLOCKS " in *" S "*)
    say "## S: slopes on bare ground (destroy every TT_* object first)"
    if [ $GO -eq 1 ]; then "$PY" scripts/build_test_track.py --destroy-only > "$OUT/destroy_S.txt" 2>&1 || die "destroy failed"
    else echo "  [dry] $PY scripts/build_test_track.py --destroy-only"; fi
    L=$BARE
    k=0
    for sv in "C2 0.9" "C2 0.5" "C4 0.9" "C4 0.5" "C1 0.9" "B 0.9" "B 0.5"; do
        set -- $sv; k=$((k+1))
        run_tt to_S_${1}_ "$(fields S bare slope "$2" "\"site\": \"$1\", \"direction\": \"up\", \"path\": \"up_$1\"")" \
            --run $k --layout-dir "$BARE" --waypoints "$PLANS/slope_paths.json" --path-name "up_$1" $(ctl "$2") \
            "${COMMON[@]}" "${PATHF[@]}"
    done;;
esac

case " $BLOCKS " in *" T "*)
    if rebuild 0 "" results/20260926_test_track track_seed0; then
        say "## T: training layout (seed 0): straight lanes"
        lane T seed0 to_T_lane_ 1 5 0.9;  lane T seed0 to_T_lane_ 2 8 0.9;  lane T seed0 to_T_lane_ 3 11 0.9
        lane T seed0 to_T_lane_ 4 6 0.5;  lane T seed0 to_T_lane_ 5 10 0.7; lane T seed0 to_T_lane_ 6 7 fixed
        say "## T: S-curves (peak curvature 0.07 / 0.25 / 0.50 1/m)"
        path T seed0 curve to_T_curve_ 1 s_k007 0.9 "\"kappa_peak\": 0.069"
        path T seed0 curve to_T_curve_ 2 s_k025 0.9 "\"kappa_peak\": 0.247"
        path T seed0 curve to_T_curve_ 3 s_k050 0.9 "\"kappa_peak\": 0.505"
        path T seed0 curve to_T_curve_ 4 s_k025 0.5 "\"kappa_peak\": 0.247"
        say "## T: obstacle passes (nominal clearance from the drone obstacle map; LiDAR measures the true one)"
        path T seed0 obstacle to_T_obst_ 1 obst_E17 0.9 "\"nominal_clearance_m\": 1.0"
        path T seed0 obstacle to_T_obst_ 2 obst_E16 0.9 "\"nominal_clearance_m\": 2.0"
        path T seed0 obstacle to_T_obst_ 3 obst_E15 0.9 "\"nominal_clearance_m\": 3.0"
    fi;;
esac

case " $BLOCKS " in *" H "*)
    if rebuild 1 coarse_rock,fine_gravel,smooth results/20260926_test_track_heldout track_seed1; then
        say "## H: held-out layout (seed 1): straight lanes"
        lane H seed1 to_H_lane_ 1 6 0.9;  lane H seed1 to_H_lane_ 2 9 0.9
        lane H seed1 to_H_lane_ 3 7 0.5;  lane H seed1 to_H_lane_ 4 11 0.7; lane H seed1 to_H_lane_ 5 8 fixed
        say "## H: S-curves"
        path H seed1 curve to_H_curve_ 1 s_k007 0.9 "\"kappa_peak\": 0.069"
        path H seed1 curve to_H_curve_ 2 s_k050 0.9 "\"kappa_peak\": 0.505"
        path H seed1 curve to_H_curve_ 3 s_k025 0.5 "\"kappa_peak\": 0.247"
        say "## H: obstacle passes (same trees as T: they stand outside both layouts)"
        path H seed1 obstacle to_H_obst_ 1 obst_E16p5 0.9 "\"nominal_clearance_m\": 1.5"
        path H seed1 obstacle to_H_obst_ 2 obst_E15p5 0.5 "\"nominal_clearance_m\": 2.5"
    fi;;
esac
say "done. Manifest: $MAN. Restart the drone follower (project rule); then scripts/trajectory_outcomes.py on the captures."
