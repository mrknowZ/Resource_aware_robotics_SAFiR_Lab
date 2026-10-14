#!/usr/bin/env python3
"""Read-only snapshot of the simulator: Unreal processes, RPC ports, vehicles, poses.

What it shows
-------------
1. Every running UnrealEditor process, and whether it is an EDITOR (the user's
   window, may hold unsaved work) or a STANDALONE simulator (launched with
   ``-game`` by scripts/start_cesium_sim.py).
2. Whether the AirSim RPC ports are open: 41451 (drone / multirotor API) and
   41452 (Husky / car API). Open ports mean a simulation is running: either a
   standalone simulator or Play pressed in an editor.
3. If the ports are open: the vehicle list, the Husky's position, heading and
   speed, and the drone's position, tilt and height above the Husky.

Safety
------
Only GETTER calls are made (ping, listVehicles, simIsPause, simGetVehiclePose,
getCarState, getMultirotorState, isApiControlEnabled). Nothing is moved,
armed, reset or configured, so it is safe while the user's Play session or a
capture is running. Each RPC client times out after 5 s, so a hung simulator
cannot hang this script for long.

Coordinates: AirSim NED metres, each vehicle logged in its OWN spawn frame.
The drone's spawn offset from ~/Documents/AirSim/settings.json (normally
X=3, Z=-1) is added back so both vehicles are compared in one frame. Heading is
degrees from north (x) towards east (y), the convention used by
``drive_straight_capture.py --heading-deg``.

Usage:
    herculesvenv/bin/python scripts/sim_status.py          # readable report
    herculesvenv/bin/python scripts/sim_status.py --json   # machine-readable
"""
import argparse
import json
import math
import os
import socket
import subprocess
import sys
import time
from pathlib import Path

sys.path.append("/home/holetown/hercules_ws/HERCULES54/PythonClient")

PORTS = {41451: "drone (multirotor) API", 41452: "Husky (car) API"}
RPC_TIMEOUT_S = 5
SETTINGS = Path.home() / "Documents" / "AirSim" / "settings.json"
DEFAULT_OFFSETS = {"Husky1": (0.0, 0.0, 0.0), "Drone1": (3.0, 0.0, -1.0)}


def yaw_deg(q):
    return math.degrees(math.atan2(2 * (q.w_val * q.z_val + q.x_val * q.y_val),
                                   1 - 2 * (q.y_val ** 2 + q.z_val ** 2)))


def tilt_deg(q):
    return math.degrees(math.acos(max(-1.0, min(1.0, 1 - 2 * (q.x_val ** 2 + q.y_val ** 2)))))


def unreal_processes():
    """UnrealEditor processes from `ps` (argv[0] basename must be UnrealEditor,
    so shells and grep lines that merely mention the name are never matched)."""
    out = subprocess.run(["ps", "-eo", "pid=,etimes=,args="], capture_output=True, text=True).stdout
    procs = []
    for line in out.splitlines():
        parts = line.split(None, 2)
        if len(parts) < 3:
            continue
        pid, etimes, args = parts
        argv = args.split()
        if os.path.basename(argv[0]) != "UnrealEditor":
            continue
        standalone = any(a.lower() == "-game" for a in argv[1:])
        engine = "5.4" if "/UE_5.4/" in argv[0] else "5.2" if "/UE_5.2/" in argv[0] else "unknown"
        project = next((a for a in argv[1:] if a.endswith(".uproject")), None)
        procs.append({
            "pid": int(pid), "uptime_s": int(etimes), "engine": engine,
            "kind": "standalone simulator (-game)" if standalone else "editor",
            "standalone": standalone, "project": project,
            "map": next((a for a in argv[1:] if a.startswith("/Game/")), None),
            "crash_report": crash_report(project, int(pid), time.time() - int(etimes)),
        })
    return procs


def crash_report(project, pid, started):
    """A crash folder Unreal wrote for THIS process (same PID, written after it
    started), or None. After a crash the process can linger for hours, holding the
    RPC ports without answering (seen 2026-09-24: Vulkan ray-tracing assertion)."""
    if not project:
        return None
    crashes = Path(project).parent / "Saved" / "Crashes"
    try:
        hits = [p for p in crashes.glob(f"crashinfo-*-pid-{pid}-*") if p.stat().st_mtime >= started - 5]
    except OSError:
        return None
    return str(max(hits, key=lambda p: p.stat().st_mtime)) if hits else None


def port_open(port):
    s = socket.socket()
    s.settimeout(0.3)
    try:
        return s.connect_ex(("127.0.0.1", port)) == 0
    finally:
        s.close()


def port_owners():
    """{port: 'name pid N'} from `ss -ltnp` (only this user's processes are visible)."""
    owners = {}
    try:
        out = subprocess.run(["ss", "-ltnp"], capture_output=True, text=True, timeout=5).stdout
    except Exception:
        return owners
    for line in out.splitlines():
        for port in PORTS:
            if f":{port} " in line and "users:" in line:
                u = line.split("users:", 1)[1]
                name = u.split('"')[1] if '"' in u else "?"
                pid = u.split("pid=", 1)[1].split(",", 1)[0] if "pid=" in u else "?"
                owners[port] = {"name": name, "pid": int(pid) if pid.isdigit() else None}
    return owners


def spawn_offsets():
    off = dict(DEFAULT_OFFSETS)
    try:
        veh = json.loads(SETTINGS.read_text()).get("Vehicles", {})
        for n in off:
            if n in veh:
                off[n] = tuple(float(veh[n].get(ax, 0.0)) for ax in ("X", "Y", "Z"))
    except Exception:
        pass
    return off


def fmt_uptime(s):
    h, m = divmod(s // 60, 60)
    return f"{h}h{m:02d}m" if h else f"{m}m{s % 60:02d}s"


def query_sim(report):
    """Getter-only RPC queries. Fills report['sim']; never raises."""
    import hercules_cosysairsim as airsim   # imported here: process/port checks work without it
    sim = report["sim"] = {"errors": [], "answered": False}
    off = spawn_offsets()
    sim["spawn_offsets_ned"] = off
    car = drone = None
    if report["ports"][41452]["open"]:
        try:
            car = airsim.CarClient(port=41452, timeout_value=RPC_TIMEOUT_S)
            car.ping()
        except Exception as exc:
            sim["errors"].append(f"Husky API (41452) did not answer within {RPC_TIMEOUT_S} s: {exc}")
            car = None
    if report["ports"][41451]["open"]:
        try:
            drone = airsim.MultirotorClient(port=41451, timeout_value=RPC_TIMEOUT_S)
            drone.ping()
        except Exception as exc:
            sim["errors"].append(f"drone API (41451) did not answer within {RPC_TIMEOUT_S} s: {exc}")
            drone = None
    any_client = car or drone
    sim["answered"] = any_client is not None
    if any_client is None:
        return
    try:
        sim["vehicles"] = sorted(set((car.listVehicles() if car else []) +
                                     (drone.listVehicles() if drone else [])))
    except Exception as exc:
        sim["vehicles"] = None
        sim["errors"].append(f"listVehicles failed: {exc}")
    try:
        sim["paused"] = bool(any_client.simIsPause())
    except Exception as exc:
        sim["errors"].append(f"simIsPause failed: {exc}")

    h = None
    if car:
        try:
            hp = car.simGetVehiclePose("Husky1")
            cs = car.getCarState("Husky1")
            k = cs.kinematics_estimated.position
            p = hp.position
            h = (p.x_val + off["Husky1"][0], p.y_val + off["Husky1"][1], p.z_val + off["Husky1"][2])
            gap = math.dist((p.x_val, p.y_val, p.z_val), (k.x_val, k.y_val, k.z_val))
            sim["husky"] = {
                "position_ned": [round(v, 3) for v in (p.x_val, p.y_val, p.z_val)],
                "heading_deg": round(yaw_deg(hp.orientation), 2),
                "tilt_deg": round(tilt_deg(hp.orientation), 2),
                "speed_m_s": round(float(cs.speed), 3),
                "pose_vs_kinematics_m": round(gap, 4),
                "api_control": bool(car.isApiControlEnabled("Husky1")),
            }
        except Exception as exc:
            sim["errors"].append(f"Husky1 query failed: {exc}")
    if drone:
        try:
            dp = drone.simGetVehiclePose("Drone1")
            ms = drone.getMultirotorState("Drone1")
            v = ms.kinematics_estimated.linear_velocity
            p = dp.position
            d = (p.x_val + off["Drone1"][0], p.y_val + off["Drone1"][1], p.z_val + off["Drone1"][2])
            info = {
                "position_ned": [round(x, 3) for x in (p.x_val, p.y_val, p.z_val)],
                "heading_deg": round(yaw_deg(dp.orientation), 2),
                "tilt_deg": round(tilt_deg(ms.kinematics_estimated.orientation), 2),
                "speed_m_s": round(math.sqrt(v.x_val ** 2 + v.y_val ** 2 + v.z_val ** 2), 3),
                "landed_state": "flying" if ms.landed_state == 1 else "landed",
                "api_control": bool(drone.isApiControlEnabled("Drone1")),
            }
            if h is not None:
                info["height_above_husky_m"] = round(h[2] - d[2], 2)     # NED: +z is down
                info["horizontal_from_husky_m"] = round(math.hypot(d[0] - h[0], d[1] - h[1]), 2)
            sim["drone"] = info
        except Exception as exc:
            sim["errors"].append(f"Drone1 query failed: {exc}")


def print_report(r):
    print("Unreal processes")
    if not r["unreal"]:
        print("  none running")
    for p in r["unreal"]:
        print(f"  PID {p['pid']:<8} {p['kind']:<29} UE {p['engine']}  up {fmt_uptime(p['uptime_s'])}")
        if p["project"]:
            print(f"               project {p['project']}")
        if p["map"]:
            print(f"               map     {p['map']}")
        if p["crash_report"]:
            print(f"               CRASHED -- Unreal wrote a crash report for this process:")
            print(f"               {p['crash_report']}")
    print("\nRPC ports")
    for port, desc in PORTS.items():
        st = r["ports"][port]
        own = st.get("owner")
        who = f" (held by {own['name']} PID {own['pid']})" if own else ""
        print(f"  {port}  {desc:<24} {'OPEN' if st['open'] else 'closed'}{who}")

    any_open = any(st["open"] for st in r["ports"].values())
    editors = [p for p in r["unreal"] if not p["standalone"]]
    games = [p for p in r["unreal"] if p["standalone"]]
    print("\nWhat this means")
    crashed = [p for p in r["unreal"] if p["crash_report"]]
    for p in crashed:
        when = time.strftime("%Y-%m-%d %H:%M", time.localtime(Path(p["crash_report"]).stat().st_mtime))
        print(f"  Unreal PID {p['pid']} CRASHED at {when} but the process is still there. A crashed")
        print("  Unreal does not answer RPC, yet it can keep ports 41451/41452 busy, so no new")
        print("  simulation can start. Its unsaved work is already lost. The crash reason is at the")
        print("  end of its log (editor logs: ~/hercules_ws/launcher_logs/).")
        if p["standalone"]:
            print("  End it with:  rae sim stop --force")
        else:
            print(f"  rae never stops editors. End it yourself:  kill {p['pid']}"
                  f"   (still there after 30 s:  kill -9 {p['pid']})")
    if crashed:
        pass                                  # explained above; the other hints would mislead
    elif not any_open:
        if editors:
            print("  An editor is open but no simulation is running (Play not pressed).")
        else:
            print("  No simulation is running. Start one: `rae sim start` or `rae unreal 54` and press Play.")
    elif r.get("sim") is not None and not r["sim"].get("answered"):
        print("  The RPC ports are open but the simulator does not answer (5 s timeout).")
        print("  Usually: Play was stopped in the editor and the RPC server was left listening,")
        print("  or the simulator is frozen / still loading (a first launch compiles shaders for")
        print("  minutes). Wait a minute and retry; if it persists, stop Play (or `rae sim stop`")
        print("  for a standalone simulator) and start again. Nothing can be captured meanwhile.")
    else:
        owner_pids = {st["owner"]["pid"] for st in r["ports"].values() if st.get("owner")}
        if any(p["pid"] in owner_pids for p in games):
            print("  The standalone simulator is serving RPC (stop it with `rae sim stop`).")
        elif any(p["pid"] in owner_pids for p in editors):
            print("  An editor is in Play mode and serving RPC (stop Play in the editor window).")
        elif not r["unreal"]:
            print("  Something other than Unreal holds the ports -- check `ss -ltnp`.")
        else:
            print("  A simulation is serving RPC.")

    sim = r.get("sim")
    if not sim:
        return
    print("\nSimulation (getter calls only)")
    if "vehicles" in sim:
        print(f"  vehicles: {', '.join(sim['vehicles']) if sim['vehicles'] else 'none reported'}")
    if "paused" in sim:
        print(f"  paused:   {'YES' if sim['paused'] else 'no'}")
    hk = sim.get("husky")
    if hk:
        x, y, z = hk["position_ned"]
        print(f"  Husky1  x={x:8.2f}  y={y:8.2f}  z={z:7.2f} m   heading {hk['heading_deg']:7.1f} deg"
              f"   speed {hk['speed_m_s']:.2f} m/s   tilt {hk['tilt_deg']:.1f} deg"
              f"   API control {'ON' if hk['api_control'] else 'off'}")
        if hk["pose_vs_kinematics_m"] > 1.0:
            print(f"  WARNING: Husky pose and kinematics disagree by {hk['pose_vs_kinematics_m']:.2f} m -- "
                  "corrupted kinematics; restart the simulation before capturing "
                  "(docs/knowledge_base/simulator.md).")
    dr = sim.get("drone")
    if dr:
        x, y, z = dr["position_ned"]
        extra = ""
        if "height_above_husky_m" in dr:
            extra = (f"   {dr['height_above_husky_m']:.1f} m above the Husky, "
                     f"{dr['horizontal_from_husky_m']:.1f} m away horizontally")
        print(f"  Drone1  x={x:8.2f}  y={y:8.2f}  z={z:7.2f} m   {dr['landed_state']}{extra}")
        print(f"          tilt {dr['tilt_deg']:.1f} deg   speed {dr['speed_m_s']:.2f} m/s   "
              f"API control {'ON' if dr['api_control'] else 'off'}")
        if dr.get("height_above_husky_m") is not None and dr["height_above_husky_m"] < 3.0:
            print("  NOTE: the drone is on or near the ground. `rae drone up` lifts it "
                  "(survey needs it airborne; `rae capture` lifts it itself).")
    for e in sim["errors"]:
        print(f"  ERROR: {e}")


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--json", action="store_true", help="print the report as JSON")
    a = ap.parse_args()

    owners = port_owners()
    report = {"unreal": unreal_processes(),
              "ports": {p: {"open": port_open(p), "owner": owners.get(p)} for p in PORTS}}
    if any(st["open"] for st in report["ports"].values()):
        query_sim(report)
    if a.json:
        print(json.dumps(report, indent=2))
    else:
        print_report(report)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
