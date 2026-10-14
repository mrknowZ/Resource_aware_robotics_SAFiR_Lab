#!/usr/bin/env bash
# run_australia_simulation.sh -- start and run the Rural Australia (RA01) simulation. SIMULATION ONLY.
#
# The Australia counterpart of run_uav_husky_simulation.sh (which opens the UE 5.2 editor on the Cesium city
# map and overwrites ~/Documents/AirSim/settings.json). This script:
#   * runs the UE 5.4 standalone simulator on /Game/RuralAustralia/Maps/RuralAustralia_Example_01
#     (via `rae sim australia`: no editor, no Play button, vehicles landed on loaded ground);
#   * NEVER changes ~/Documents/AirSim/settings.json (the RA01 captures depend on it; it is only checked);
#   * stops processes by exact PID, never pkill -f (docs/knowledge_base/tooling.md).
#
# Usage: scripts/run_australia_simulation.sh [MODE]
#   all      (default) sim + drone follower + RViz, then a full check
#   sim      start the simulator, lift the drone to 10 m, check Husky and drone
#   rviz     RViz on the running simulator (read-only LiDAR, terrain surface and cost map: rae rviz start)
#   follow   drone follows the Husky (scripts/drone_follow.py --agl 10 --lead 4 --vmax 5), detached
#   bridge   ROS 2 bridge + RViz2 (hercules_multi_robot.launch.py, Husky driven by /cmd_vel), detached.
#            On UE 5.4 / RA01 (2026-10-02): /cmd_vel drives the Husky; odometry and LiDAR only ~1.6 Hz;
#            the camera topics publish nothing. Stop the follower first (both are RPC clients).
#   teleop   keyboard teleop console (scripts/hercules_teleop.py); needs `bridge` running
#   check    is everything working? simulator answers, Husky resting, drone airborne, what runs
#   drivecheck  the UGV works: drive the Husky 3 m straight on its current heading (closed-loop speed, scripts/
#            tt_probe.py drive), then check it moved >= 2.5 m, is at rest, and the drone is on station again
#            (needs the follower). Moves the Husky: only when nobody has positioned it for an experiment.
#   status   rae status + which helpers run
#   stop     stop teleop, bridge, follower, RViz and the simulator
# Logs: log/<helper>_<YYYYmmdd_HHMMSS>.log; simulator start: experiments/<stamp>_sim_start/.
set -u
REPO=$(cd "$(dirname "$(readlink -f "$0")")/.." && pwd)
cd "$REPO" || exit 1
RAE=$REPO/tools/rae
HPY=/home/holetown/hercules_ws/herculesvenv/bin/python
SETTINGS=$HOME/Documents/AirSim/settings.json
ROS_SETUP=/opt/ros/humble/setup.bash
HERC_ROS=/home/holetown/hercules_ws/HERCULES54/ros2/install/setup.bash
FOLLOW_ARGS=(--agl 10 --lead 4.0 --vmax 5.0 --duration 0)
mkdir -p log

say() { printf '%s\n' "$*"; }
die() { printf 'run_australia_simulation: %s\n' "$*" >&2; exit 1; }
stamp() { date +%Y%m%d_%H%M%S; }

# exact-PID finders (argument tokens, not substrings of the whole command line)
follower_pids() { ps -eo pid=,args= | awk '{ if ($2 !~ /python/) next
    for (i = 3; i <= NF; i++) { n = split($i, a, "/"); if (a[n] == "drone_follow.py") { print $1; break } } }'; }
bridge_pids() { ps -eo pid=,args= | awk '{
    for (i = 2; i + 2 <= NF; i++) if ($i == "launch" && $(i+1) == "resource_aware_bringup" &&
                                     $(i+2) == "hercules_multi_robot.launch.py") { print $1; break } }'; }
bridge_children() { ps -eo pid=,args= | awk '{ for (i = 2; i <= NF; i++) { n = split($i, a, "/")
    if (a[n] == "hercules_ros_bridge.py" || a[n] == "octomap_server_node") { print $1; break } } }'; }
teleop_pids() { ps -eo pid=,args= | awk '{ for (i = 2; i <= NF; i++) { n = split($i, a, "/")
    if (a[n] == "hercules_teleop.py") { print $1; break } } }'; }

check_settings() {
    [ -f "$SETTINGS" ] || die "no AirSim settings at $SETTINGS"
    "$HPY" - "$SETTINGS" <<'PY' || die "settings.json lacks Husky1 or Drone1 (not changed by this script)"
import json, sys
v = json.load(open(sys.argv[1])).get("Vehicles", {})
ok = "Husky1" in v and "Drone1" in v
print(f"AirSim settings {sys.argv[1]}: vehicles {', '.join(v)} (left unchanged)")
sys.exit(0 if ok else 1)
PY
}

# Simulator answers, Husky resting, drone airborne within +-30 % of the AGL; prints PASS/FAIL lines. Exit 1 on failure.
check_vehicles() {
    local agl=${1:-10}
    "$HPY" scripts/sim_status.py --json 2>/dev/null | "$HPY" -c '
import json, sys
agl = float(sys.argv[1]); fails = []
try:
    s = json.load(sys.stdin)
except Exception:
    print("FAIL  simulator status unreadable (is it running? rae status)"); sys.exit(1)
sim = s.get("sim", {})
if not sim.get("answered"):
    print("FAIL  simulator does not answer"); sys.exit(1)
print("PASS  simulator answers; vehicles:", ", ".join(sim.get("vehicles", [])))
h = sim.get("husky") or {}; d = sim.get("drone") or {}
spd = h.get("speed_m_s"); tilt = h.get("tilt_deg")
if spd is None:
    fails.append("Husky state missing")
else:
    good = abs(spd) < 0.05 and (tilt is None or tilt < 15)
    print(("PASS" if good else "FAIL") + f"  Husky1 at rest: speed {spd:.2f} m/s, tilt {tilt} deg")
    if not good: fails.append("Husky not at rest")
above = d.get("height_above_husky_m")
if above is None:
    fails.append("drone height unknown")
else:
    good = 0.7 * agl <= above <= 1.3 * agl
    print(("PASS" if good else "FAIL") + f"  Drone1 {above:.1f} m above the Husky (wanted {agl:g} m +-30 %)")
    if not good: fails.append("drone not on station")
for f in fails: print("FAIL ", f)
sys.exit(1 if fails else 0)
' "$agl"
}

drive_check() {
    [ -n "$(follower_pids)" ] || die "start the drone follower first ($0 follow): the check needs the drone to follow"
    [ -z "$(bridge_pids)" ] || die "stop the ROS bridge first (it may hold /cmd_vel control of the Husky)"
    local before; before=$("$HPY" scripts/sim_status.py --json 2>/dev/null | "$HPY" -c '
import json, sys; h = json.load(sys.stdin)["sim"]["husky"]; print(*h["position_ned"][:2], h["heading_deg"])') ||
        die "cannot read the Husky pose (is the simulator running?)"
    set -- $before
    local n0=$1 e0=$2 hdg=$3 out=log/drivecheck_$(stamp)
    say "=== UGV drive check: Husky at N $n0 E $e0, heading $hdg deg; driving 3 m (log $out/)"
    "$HPY" scripts/tt_probe.py drive --heading "$hdg" --distance 3 --speed 0.9 --out "$out" 2>&1 | tail -n 3
    sleep 6
    "$HPY" scripts/sim_status.py --json 2>/dev/null | "$HPY" -c '
import json, math, sys
n0, e0 = float(sys.argv[1]), float(sys.argv[2])
h = json.load(sys.stdin)["sim"]["husky"]; n, e = h["position_ned"][:2]
d = math.hypot(n - n0, e - e0); ok = d >= 2.5
print(("PASS" if ok else "FAIL") + f"  Husky1 drove {d:.2f} m (wanted >= 2.5 m): now N {n:.2f} E {e:.2f}")
sys.exit(0 if ok else 1)' "$n0" "$e0" || return 1
    check_vehicles 10
}

start_sim() {
    check_settings
    "$RAE" sim australia --no-rviz || die "simulator did not reach READY (see the experiments/<stamp>_sim_start/ folder)"
    say ""; say "=== lifting the drone to 10 m above the Husky"
    "$RAE" drone up --agl 10 || say "WARNING: rae drone up failed (check below)"
    say ""; say "=== check"
    check_vehicles 10
}

start_follow() {
    local p; p=$(follower_pids)
    [ -z "$p" ] || { say "drone follower already running (PID $p)"; return 0; }
    [ -z "$(bridge_pids)" ] || die "the ROS bridge is running; stop it before the follower (both are RPC clients)"
    local log=log/drone_follow_$(stamp).log
    setsid -f nohup "$HPY" -u scripts/drone_follow.py "${FOLLOW_ARGS[@]}" > "$log" 2>&1 < /dev/null
    sleep 4
    p=$(follower_pids)
    [ -n "$p" ] || { tail -n 5 "$log"; die "drone follower did not start (log $log)"; }
    say "drone follower running (PID $p), log $log"
}

start_bridge() {
    [ -z "$(bridge_pids)" ] || { say "bridge already running (PID $(bridge_pids))"; return 0; }
    [ -z "$(follower_pids)" ] || die "the drone follower is running; stop it first: kill $(follower_pids)"
    [ -f "$HERC_ROS" ] || die "HERCULES ROS workspace not built: $HERC_ROS"
    local log=log/ros_bridge_$(stamp).log
    local inner="source $ROS_SETUP && source $HERC_ROS && source ros2_ws/install/setup.bash && exec ros2 launch resource_aware_bringup hercules_multi_robot.launch.py launch_rviz:=true husky_api_control:=true"
    setsid -f nohup bash -c "$inner" > "$log" 2>&1 < /dev/null
    sleep 8
    [ -n "$(bridge_pids)" ] || { tail -n 15 "$log"; die "bridge did not start (log $log)"; }
    say "ROS bridge + RViz2 running (launch PID $(bridge_pids)), log $log"
    say "Note (UE 5.4): odometry/LiDAR ~1.6 Hz, no camera images. /cmd_vel drives the Husky."
}

stop_pids() {   # name, then PIDs: SIGINT, wait 10 s, SIGTERM
    local name=$1; shift; [ $# -gt 0 ] || return 0
    say "stopping $name: kill -INT $*"; kill -INT "$@" 2>/dev/null
    local i; for i in $(seq 1 10); do sleep 1; kill -0 "$@" 2>/dev/null || return 0; done
    say "  still running, SIGTERM"; kill -TERM "$@" 2>/dev/null; sleep 2
}

stop_all() {
    stop_pids teleop $(teleop_pids)
    stop_pids bridge $(bridge_pids)
    stop_pids "bridge nodes" $(bridge_children)
    stop_pids "drone follower" $(follower_pids)
    "$RAE" sim stop      # also stops RViz
}

show_status() {
    "$RAE" status
    "$RAE" rviz status || true
    local f b; f=$(follower_pids); b=$(bridge_pids)
    say "drone follower: ${f:-not running}"
    say "ROS bridge:     ${b:-not running}"
}

MODE=${1:-all}
case $MODE in
    all)    start_sim || exit 1; start_follow; "$RAE" rviz start; sleep 3; say ""; say "=== final check"; check_vehicles 10 ;;
    sim)    start_sim ;;
    rviz)   "$RAE" rviz start ;;
    follow) start_follow ;;
    bridge) start_bridge ;;
    teleop) [ -n "$(bridge_pids)" ] || die "start the bridge first: $0 bridge"
            source "$ROS_SETUP"; source ros2_ws/install/setup.bash; exec python3 scripts/hercules_teleop.py ;;
    check)  check_vehicles 10 ;;
    drivecheck) drive_check ;;
    status) show_status ;;
    stop)   stop_all ;;
    -h|--help|help) sed -n 2,26p "$0" | sed 's/^# \{0,1\}//' ;;
    *) die "unknown mode '$MODE' (see $0 --help)" ;;
esac
