#!/usr/bin/env bash
# Stop every leftover project process so the simulator stack can start clean (SIMULATION / desktop only).
# Matches by program or script NAME (basename of an argument), never by `pkill -f`, and skips this shell and its
# parents, so it cannot kill itself (MISTAKES_AND_LESSONS 2026-10-13/15/19).
# Usage: scripts/clean_processes.sh          list what would be stopped
#        scripts/clean_processes.sh --yes    stop it: SIGINT, then SIGTERM after 10 s, then SIGKILL after 5 s
# Never touches a physical robot; only local processes on this computer.
set -u
NAMES="UnrealEditor UnrealEditor-Cmd CrashReportClient rviz2 explore_live.py resource_logger.py lidar_logger.py
imu_logger.py front_camera_logger.py wheel_energy_logger.py record_screen.py drone_follow.py hercules_teleop.py
hercules_ros_bridge.py tt_capture_run.py drive_straight_capture.py run_route_session.py terrain_mapper
hercules_readonly terrain_geometry.hercules_readonly terrain.launch.py sim_dashboard.py lidar_snapshot.py"
skip=" $$ $PPID "; p=$PPID
while [ "$p" -gt 1 ]; do p=$(ps -o ppid= -p "$p" | tr -d ' '); [ -n "$p" ] || break; skip+="$p "; done

find_pids() {
    # names/skip go through the environment: on awk's command line the list itself would match (found 2026-10-19)
    CLEAN_NAMES="$NAMES" CLEAN_SKIP="$skip" ps -eo pid=,args= | CLEAN_NAMES="$NAMES" CLEAN_SKIP="$skip" awk '
        BEGIN { names = ENVIRON["CLEAN_NAMES"]; skip = ENVIRON["CLEAN_SKIP"]
                n = split(names, a, /[ \n]+/); for (i = 1; i <= n; i++) want[a[i]] = 1 }
        { if (index(skip, " " $1 " ")) next
          for (i = 2; i <= NF && i <= 6; i++) { m = split($i, b, "/"); if (b[m] in want) { print $1; next } } }'
}

mapfile -t pids < <(find_pids)
if [ ${#pids[@]} -eq 0 ]; then echo "nothing to clean"; exit 0; fi
for p in "${pids[@]}"; do ps -o pid=,etime=,args= -p "$p" 2>/dev/null | cut -c1-150; done
[ "${1:-}" = "--yes" ] || { echo; echo "(listing only; run with --yes to stop these ${#pids[@]} processes)"; exit 0; }

kill -INT "${pids[@]}" 2>/dev/null
for i in $(seq 1 10); do sleep 1; mapfile -t left < <(find_pids); [ ${#left[@]} -eq 0 ] && break; done
mapfile -t left < <(find_pids)
if [ ${#left[@]} -gt 0 ]; then kill -TERM "${left[@]}" 2>/dev/null; sleep 5; mapfile -t left < <(find_pids); fi
if [ ${#left[@]} -gt 0 ]; then echo "SIGKILL: ${left[*]}"; kill -KILL "${left[@]}" 2>/dev/null; sleep 1; mapfile -t left < <(find_pids); fi
ports=$(ss -ltn 2>/dev/null | grep -cE ':4145[12] ')
echo "left: ${#left[@]} project processes; simulator ports still open: $ports"
