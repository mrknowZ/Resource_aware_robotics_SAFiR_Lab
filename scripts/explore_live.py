#!/usr/bin/env python3
"""Watch the explorer decide and drive, in RViz (SIMULATION ONLY; never a physical robot). 2026-10-15, plan step D.

Every decision: frontiers of the discovered area become candidates; each gets a shortest path on the map and the
supervisor's predicted outputs (time, modelled energy, vibration, new area) and a score, or a rejection reason (risk
gate, battery reserve, outside the chosen area). The best one is driven by the simulated Husky
(scripts/tt_capture_run.py --no-place --waypoints, after `rae husky turn`), then its measured time and the battery
energy modelled from the real driven poses (scripts/sim_battery.py) are compared with the prediction.

RViz (frame `lake_map`, x = north, y = west; `rae explore rviz`):
  /explore/world       map: water blue, sand tan, grass green, trees brown (1 m cells)
  /explore/known       discovered area on the drone-map grid (light overlay)
  /explore/live_map    map built from the LiDAR while driving: nav_msgs/OccupancyGrid (-1 unknown, 0 seen, 100 obstacle)
  /explore/slope       ground slope (world.npz, 1 m cells): green 0 deg -> yellow -> red at the risk gate (15 deg), magenta above it
  /explore/obstacles   trees (obstacle cells) as 1.5 m dark-red columns
  /explore/blocked     flat red: land the static risk gate blocks (within 1 m of trees, 2 m of water, or slope > 15 deg)
  /explore/candidates  frontier goals + candidate paths as DASHED lines coloured by score (yellow best ... purple
                       worst), labels "#rank U score / time s / energy kJ" for the top 5 (rank only for the rest); rejected = grey DOTS with the reason
  /explore/chosen      the path chosen this decision (thick SOLID yellow, label "CHOSEN")
  /explore/robot       the robot; /explore/trail its driven track; /explore/info battery / area / decision text
  /explore/inputs      image: how the inputs (survey view, path, speed) go through the model to the outputs, for the
                       chosen candidate (also saved as inputs_decKK.png in the run folder)
Policies (ml/exploration/explorer.py): B1 geometry only (water looks free), B3 + aerial risk gate, B4 + utility and
return reserve. Energy is MODELLED (Husky A200 battery model). The world map is the Lake_Showcase survey world
(results/20261015_explorer/world.npz, rebuild with build_world.py).

Usage (ROS 2 sourced; `rae explore` does this):
  python3 scripts/explore_live.py --policy B4 --budget-kj 60 --area east --step       # drive in the simulator
  python3 scripts/explore_live.py --policy B1 --budget-kj 60 --offline --start-ne 0 0  # no simulator: virtual moves
Output: experiments/<YYYYmmdd_HHMMSS>_explore_<policy>/ (decisions.jsonl, legs/, summary.json); captures of driven
legs go to experiments/ as usual.
"""
import argparse
import json
import math
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))
from ml.exploration.explorer import DEFAULT_W, SCALE, decide  # noqa: E402
from ml.exploration.input_sheet import SurveyImagery, render  # noqa: E402
from ml.exploration.online import OnlineModel  # noqa: E402
sys.path.insert(0, str(REPO / "scripts"))
import record_screen  # noqa: E402
from ml.exploration.planner import dijkstra, extract, path_outcomes  # noqa: E402
from ml.exploration.world import World  # noqa: E402
from ml.exploration.live_map import LiveMap  # noqa: E402

import rclpy  # noqa: E402
from rclpy.qos import DurabilityPolicy, QoSProfile  # noqa: E402
from geometry_msgs.msg import Point  # noqa: E402
from std_msgs.msg import ColorRGBA  # noqa: E402
from visualization_msgs.msg import Marker, MarkerArray  # noqa: E402
from sensor_msgs.msg import Image as RosImage  # noqa: E402
from nav_msgs.msg import OccupancyGrid  # noqa: E402

HPY = "/home/holetown/hercules_ws/herculesvenv/bin/python"
WORLD = REPO / "results/20261015_explorer/world.npz"
LAYOUT = REPO / "results/20261014_sim_readings/lake/layout"
FRAME = "lake_map"
AREAS = {"east": (55.0, 146.0), "west": (-146.0, -55.0), "centre": (-47.0, 47.0)}
CLS_RGB = {0: (0.16, 0.35, 0.86), 1: (0.94, 0.80, 0.63), 2: (0.47, 0.67, 0.43), 3: (0.35, 0.24, 0.16)}


def rgba(r, g, b, a=1.0):
    return ColorRGBA(r=float(r), g=float(g), b=float(b), a=float(a))


def score_colour(t):
    """t in [0, 1]: 0 purple (worst) ... 1 yellow (best), a viridis-like ramp."""
    stops = [(0.27, 0.00, 0.33), (0.23, 0.32, 0.55), (0.13, 0.57, 0.55), (0.37, 0.79, 0.38), (0.99, 0.91, 0.14)]
    t = min(1.0, max(0.0, t)) * (len(stops) - 1)
    i = min(int(t), len(stops) - 2); f = t - i
    return rgba(*[stops[i][k] + f * (stops[i + 1][k] - stops[i][k]) for k in range(3)])


class Viz:
    def __init__(self, world):
        rclpy.init()
        self.node = rclpy.create_node("explore_viz")
        q = QoSProfile(depth=1, durability=DurabilityPolicy.TRANSIENT_LOCAL)
        self.pub = {n: self.node.create_publisher(Marker, f"/explore/{n}", q)
                    for n in ("world", "known", "slope", "obstacles", "blocked", "chosen", "robot", "trail", "info")}
        self.cand = self.node.create_publisher(MarkerArray, "/explore/candidates", q)
        self.img = self.node.create_publisher(RosImage, "/explore/inputs", q)
        self.grid = self.node.create_publisher(OccupancyGrid, "/explore/live_map", q)
        self.w = world
        self.n_cands = 0

    def P(self, n, e, z=0.0):
        return Point(x=float(n), y=float(-e), z=float(z))           # NED north/east -> NWU x/y

    def base(self, ns, mid, typ, scale, z=0.0):
        m = Marker(); m.header.frame_id = FRAME; m.header.stamp = self.node.get_clock().now().to_msg()
        m.ns, m.id, m.type, m.action = ns, mid, typ, Marker.ADD
        m.pose.orientation.w = 1.0
        m.scale.x, m.scale.y, m.scale.z = (float(v) for v in scale)
        return m

    def cells(self, mask_or_cls, ns, step, z, colour_fn):
        w = self.w
        m = self.base(ns, 0, Marker.CUBE_LIST, (step * w.res, step * w.res, 0.05))
        for i in range(0, w.cls.shape[0], step):
            for j in range(0, w.cls.shape[1], step):
                c = colour_fn(i, j)
                if c is None:
                    continue
                n, e = w.to_ne(i, j)
                m.points.append(self.P(n, e, z)); m.colors.append(c)
        return m

    def world_map(self):
        w = self.w
        self.pub["world"].publish(self.cells(None, "world", 4, -0.1,
                                             lambda i, j: rgba(*CLS_RGB[int(w.cls[i, j])]) if int(w.cls[i, j]) in CLS_RGB else None))

    def slope_map(self):
        w, gate = self.w, self.w.max_slope_deg

        def col(i, j):
            v = w.slope[i, j]
            if w.cls[i, j] in (0, 255) or not np.isfinite(v):
                return None
            if v > gate:
                return rgba(0.85, 0.1, 0.85, 0.9)
            t = v / gate                                                # green -> yellow -> red at the gate
            return rgba(min(1.0, 2 * t), min(1.0, 2 * (1 - t)), 0.1, 0.85)
        self.pub["slope"].publish(self.cells(None, "slope", 4, -0.07, col))

    def obstacles(self, trav):
        w = self.w
        m = self.cells(None, "blocked", 2, -0.02, lambda i, j: rgba(0.9, 0.15, 0.1, 0.45)
                       if w.cls[i, j] in (1, 2) and not trav[i, j] else None)
        t = self.base("trees", 1, Marker.CUBE_LIST, (2 * w.res, 2 * w.res, 1.5))
        for i, j in np.argwhere(w.cls[::2, ::2] == 3) * 2:
            n, e = w.to_ne(i, j)
            t.points.append(self.P(n, e, 0.75)); t.colors.append(rgba(0.45, 0.08, 0.05))
        self.pub["blocked"].publish(m); self.pub["obstacles"].publish(t)

    def live_map(self, m):
        """The map built from the LiDAR while driving, as a Nav2-style OccupancyGrid (-1 unknown, 0 seen, 100 obstacle)."""
        data, (ox, oy) = m.occupancy_grid_nwu()
        g = OccupancyGrid(); g.header.frame_id = FRAME; g.header.stamp = self.node.get_clock().now().to_msg()
        g.info.resolution = float(m.res); g.info.height, g.info.width = data.shape
        g.info.origin.position.x, g.info.origin.position.y, g.info.origin.position.z = float(ox), float(oy), 0.05
        g.info.origin.orientation.w = 1.0
        g.data = data.astype(np.int8).ravel().tolist()
        self.grid.publish(g)

    def known(self, known):
        self.pub["known"].publish(self.cells(None, "known", 4, -0.04,
                                             lambda i, j: rgba(1, 1, 1, 0.35) if known[i, j] else None))

    def robot(self, n, e, heading_deg, trail, text):
        a = self.base("robot", 0, Marker.ARROW, (2.0, 0.6, 0.6), 0.3)
        a.pose.position = self.P(n, e, 0.3)
        yaw = -math.radians(heading_deg)                            # NED heading -> NWU yaw
        a.pose.orientation.z, a.pose.orientation.w = math.sin(yaw / 2), math.cos(yaw / 2)
        a.color = rgba(0.9, 0.1, 0.1)
        self.pub["robot"].publish(a)
        t = self.base("trail", 0, Marker.LINE_STRIP, (0.35, 0, 0), 0.2)
        t.color = rgba(0.9, 0.1, 0.1, 0.9)
        t.points = [self.P(x, y, 0.2) for x, y in trail] if len(trail) > 1 else [self.P(n, e, 0.2)] * 2
        self.pub["trail"].publish(t)
        i = self.base("info", 0, Marker.TEXT_VIEW_FACING, (0, 0, 1.6), 4.0)
        i.pose.position = self.P(n, e, 4.0); i.color = rgba(1, 1, 1); i.text = text
        self.pub["info"].publish(i)

    def candidates(self, cands, best):
        arr = MarkerArray()
        d = Marker(); d.header.frame_id = FRAME; d.action = Marker.DELETEALL; arr.markers.append(d)
        scores = [c["score"] for c in cands if c["score"] is not None]
        lo, hi = (min(scores), max(scores)) if scores else (0, 1)
        mid = 1
        ranked = sorted([c for c in cands if c["score"] is not None], key=lambda c: -c["score"])
        rank = {id(c): k + 1 for k, c in enumerate(ranked)}
        for c in cands:
            ok = c["score"] is not None
            col = score_colour((c["score"] - lo) / (hi - lo + 1e-9)) if ok else rgba(0.6, 0.6, 0.6, 0.6)
            s = self.base("goals", mid, Marker.SPHERE, (1.2, 1.2, 1.2), 0.6); mid += 1
            s.pose.position = self.P(*c["goal_ne"], 0.6); s.color = col; arr.markers.append(s)
            if c["path"]:
                pts = [self.P(*self.w.to_ne(i, j), 0.15) for i, j in c["path"][::2]]
                if ok:                                              # dashed: every other segment
                    ln = self.base("paths", mid, Marker.LINE_LIST, (0.15, 0, 0), 0.15)
                    ln.points = [q for k in range(0, len(pts) - 1, 2) for q in (pts[k], pts[k + 1])]
                    ln.color = rgba(col.r, col.g, col.b, 0.9)
                else:                                               # dotted grey: rejected
                    ln = self.base("paths", mid, Marker.POINTS, (0.15, 0.15, 0), 0.15)
                    ln.points = pts[::2]; ln.color = rgba(0.6, 0.6, 0.6, 0.5)
                mid += 1
                arr.markers.append(ln)
            tx = self.base("labels", mid, Marker.TEXT_VIEW_FACING, (0, 0, 0.9), 2.0); mid += 1
            tx.pose.position = self.P(*c["goal_ne"], 2.0); tx.color = rgba(1, 1, 1) if ok else rgba(0.7, 0.7, 0.7)
            o = c.get("o") or {}
            if ok and rank[id(c)] <= 5:                             # full label for the top 5 only (readable)
                tx.text = f"#{rank[id(c)]} U {c['score']:.2f}\n{o.get('T', 0):.0f} s  {o.get('E', 0) / 1000:.1f} kJ"
            elif ok:
                tx.text = f"#{rank[id(c)]}"; tx.scale.z = 0.6; tx.color = rgba(0.85, 0.85, 0.85, 0.7)
            else:
                tx.text = f"x {c['rejected']}"
            arr.markers.append(tx)
        self.cand.publish(arr)
        ch = self.base("chosen", 0, Marker.LINE_STRIP, (0.5, 0, 0), 0.3)
        ch.color = rgba(1.0, 0.95, 0.2)
        if best is not None and cands[best]["path"]:
            ch.points = [self.P(*self.w.to_ne(i, j), 0.3) for i, j in cands[best]["path"]]
            lab = self.base("chosen_label", 0, Marker.TEXT_VIEW_FACING, (0, 0, 1.3), 3.2)
            lab.pose.position = self.P(*cands[best]["goal_ne"], 3.2); lab.color = rgba(1.0, 0.95, 0.2)
            lab.text = "CHOSEN (best utility)"; arr.markers.append(lab)
            self.cand.publish(arr)
        else:
            ch.action = Marker.DELETE
        self.pub["chosen"].publish(ch)

    def sheet(self, pil):
        a = np.asarray(pil.convert("RGB"))
        m = RosImage(); m.header.frame_id = FRAME; m.header.stamp = self.node.get_clock().now().to_msg()
        m.height, m.width = a.shape[0], a.shape[1]; m.encoding = "rgb8"; m.step = a.shape[1] * 3
        m.data = a.tobytes()
        self.img.publish(m)

    def spin(self, t=0.3):
        end = time.time() + t
        while time.time() < end:
            rclpy.spin_once(self.node, timeout_sec=0.05)


def husky_pose():
    out = subprocess.run([HPY, str(REPO / "scripts/sim_status.py"), "--json"], capture_output=True, text=True, cwd=REPO)
    h = json.loads(out.stdout)["sim"]["husky"]
    return h["position_ned"][0], h["position_ned"][1], h["heading_deg"]


def place_husky(n, e, heading_deg, log):
    """Teleport the simulated Husky to (n, e) facing heading_deg, with the same placement the lane captures use
    (run_route_session.Rig.place: drop to the ground, drone back on station)."""
    code = ("import math,sys; sys.path.insert(0,'scripts'); import run_route_session as rrs; "
            "rig=rrs.Rig(20.0,4.0); rig.drone.isApiControlEnabled('Drone1') or rig.drone.enableApiControl(True,'Drone1'); "
            f"err=rig.place({n},{e},math.radians({heading_deg}),print); print('PLACE_ERR',err)")
    # Rig.place only corrects the drone horizontally once it is near the station, so a drone already overhead at the
    # wrong height never passes its vertical check (2026-10-15, west start). Put the drone at 20 m first.
    subprocess.run([str(REPO / "tools/rae"), "drone", "up", "--agl", "20"], cwd=REPO, capture_output=True)
    out = subprocess.run([HPY, "-c", code], cwd=REPO, capture_output=True, text=True)
    ok = "PLACE_ERR None" in out.stdout
    log(f"placed the Husky at N {n:.1f} E {e:.1f}, heading {heading_deg:.0f}: {'ok' if ok else 'FAILED ' + out.stdout[-300:] + out.stderr[-300:]}")
    return ok


def snap(world, trav, n, e):
    i, j = world.to_cell(n, e)
    if 0 <= i < trav.shape[0] and 0 <= j < trav.shape[1] and trav[i, j]:
        return (i, j)
    pts = np.argwhere(trav)
    k = np.argmin(((pts - [i, j]) ** 2).sum(1))
    return tuple(int(x) for x in pts[k])


def drive_leg(world, path, run_dir, k, speed, log, prefix="ex_"):
    """Drive one leg in the simulator; returns (driven NE track, measured T, modelled E from real motion, capture)."""
    ne = [world.to_ne(i, j) for i, j in path]
    wp = ne[::6] + ([ne[-1]] if (len(ne) - 1) % 6 else [])
    plan = run_dir / "legs" / f"leg{k:02d}.json"
    plan.parent.mkdir(parents=True, exist_ok=True)
    plan.write_text(json.dumps({"paths": {f"leg{k:02d}": {"waypoints_ned": [list(p) for p in wp]}}}))
    sys.path.insert(0, str(REPO / "scripts"))
    from path_follow import PathFollower                      # the heading tt_capture_run.py checks against
    heading = math.degrees(PathFollower([list(p) for p in wp]).initial_heading())
    log(f"  turning to {heading:.0f} deg, then driving {len(wp)} waypoints")
    subprocess.run([str(REPO / "tools/rae"), "husky", "turn", f"{heading:.1f}"], cwd=REPO, capture_output=True)
    cmd = [HPY, str(REPO / "scripts/tt_capture_run.py"), "--no-place", "--run", str(k), "--tag-prefix", prefix,
           "--layout-dir", str(LAYOUT), "--waypoints", str(plan), "--path-name", f"leg{k:02d}", "--speed", f"{speed:g}",
           "--steer-kp", "3.0", "--lookahead", "3.0", "--smooth-brake", "--stuck-s", "5", "--lidar-hz", "10"]
    out = subprocess.run(cmd, cwd=REPO, capture_output=True, text=True)
    (run_dir / "legs" / f"leg{k:02d}_stdout.txt").write_text(out.stdout + out.stderr)
    cap = next((l.split()[-1] for l in out.stdout.splitlines() if l.startswith("CAPTURE_DIR")), None)
    if cap is None:
        log("  CAPTURE FAILED (see legs/ stdout); stopping")
        return None
    capd = REPO / cap
    pose = np.loadtxt(capd / "Husky1/pose_world_frame.txt", ndmin=2)
    subprocess.run([sys.executable, str(REPO / "scripts/sim_battery.py"), str(capd), "--layout", str(LAYOUT / "layout.json")],
                   cwd=REPO, capture_output=True)
    bat = json.loads((capd / "Husky1/battery_model.json").read_text())["totals"]
    return [(float(a), float(b)) for a, b in pose[:, 1:3]], float(pose[-1, 0] - pose[0, 0]), bat["energy_terminal_j"], cap


def measure_leg(capd, world, out_dir):
    """Measured leg outcomes: time from motion start to stop and Mz per 2.5 m (trajectory_outcomes.py), and the battery
    model's energy over the same span, computed from the REAL driven motion (sim_battery.py)."""
    out_dir.parent.mkdir(parents=True, exist_ok=True)       # trajectory_outcomes.py refuses an existing --out folder
    r = subprocess.run([HPY, str(REPO / "scripts/trajectory_outcomes.py"), str(capd), "--out", str(out_dir)], cwd=REPO,
                       capture_output=True, text=True)
    if not (out_dir / "drives.csv").exists():
        raise RuntimeError(f"trajectory_outcomes failed for {capd}: {r.stderr[-400:]}")
    import csv
    drv = next(csv.DictReader((out_dir / "drives.csv").open()))
    segs = list(csv.DictReader((out_dir / "segments.csv").open()))
    b = np.genfromtxt(capd / "Husky1/battery_model.csv", delimiter=",", names=True, dtype=None, encoding=None)
    t0 = float(segs[0]["t0"]) if segs else float(b["t"][0])
    t1 = float(segs[-1]["t1"]) if segs else float(b["t"][-1])
    k = (b["t"] >= t0) & (b["t"] <= t1)
    E = float(np.trapz(b["voltage_v"][k] * b["current_a"][k], b["t"][k])) if k.sum() > 1 else float("nan")
    mz = []
    for sg in segs:
        if sg["phase"] in ("cruise", "end"):
            i, j = world.to_cell(float(sg["n_mid"]), float(sg["e_mid"]))
            if 0 <= i < world.cls.shape[0] and 0 <= j < world.cls.shape[1]:
                mz.append((world.surface(i, j), float(sg["Mz"])))
    stuck = str(drv.get("stuck", "")).strip() not in ("", "None", "False", "nan") or drv.get("completed") == "False"
    return {"T": float(drv["T_s"]), "L": float(drv["L_m"]), "E": E, "mz": mz, "stuck": stuck}


def drone_video(capd, out_mp4, fps=2):
    import shutil
    ff = shutil.which("ffmpeg")
    frames = sorted((capd / "Drone1/rgb").glob("*.png"), key=lambda p: float(p.stem))
    if not ff or not frames:
        return None
    lst = out_mp4.with_suffix(".txt")
    lst.write_text("".join(f"file '{f}'\nduration {1 / fps}\n" for f in frames))
    subprocess.run([ff, "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-vf",
                    "scale=640:-2", "-c:v", "libx264", "-pix_fmt", "yuv420p", str(out_mp4)])
    lst.unlink()
    return out_mp4


def git_commit():
    r = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=REPO, capture_output=True, text=True)
    dirty = subprocess.run(["git", "status", "--porcelain", "--untracked-files=no"], cwd=REPO, capture_output=True, text=True)
    return r.stdout.strip() + (" (+ uncommitted changes)" if dirty.stdout.strip() else "")


def write_record(run_dir, a, summary, legs, t_start, log):
    """RUN_RECORD.md with the AGENTS experiment fields, predicted vs measured per leg, resources and media."""
    import csv
    res = list(csv.DictReader((run_dir / "resources.csv").open())) if (run_dir / "resources.csv").exists() else []
    f = lambda c, op: (op([float(r[c]) for r in res if r[c] not in ("", None)]) if res else float("nan"))
    L = [f"# Run record — {run_dir.name}", "",
         "**SIMULATION** (HERCULES UE 5.4, Brushify Lake_Showcase, simulated Husky; energy MODELLED with the Husky A200",
         "battery model). Not a Jackal result.", "",
         "| Field | Value |", "|---|---|",
         f"| Date | {datetime.fromtimestamp(t_start).strftime('%Y-%m-%d %H:%M')} |",
         f"| Git commit | {git_commit()} |",
         "| Robot / simulator | simulated Husky (CPHusky) / HERCULES UE 5.4 |",
         "| Environment | Brushify Lake_Showcase; world map results/20261015_explorer/world.npz |",
         f"| Planner | {a.policy} ({'learning ON' if a.learn else 'fixed model'}{', from ' + str(a.state) if a.state else ''}) |",
         f"| Parameters | allowance {a.budget_kj:g} kJ, area {a.center_ne or a.area}, speed {a.speed} m/s, "
         f"{'offline' if a.offline else 'driven'}, max legs {a.max_legs} |",
         f"| Path length | {sum(r['L_driven_m'] for r in legs):.1f} m driven (excl. return) |" if legs else "| Path length | — |",
         f"| Mission time | {summary['time_s']:.0f} s |",
         f"| Area coverage | {summary['area_m2']:.0f} m² |",
         f"| Energy (modelled) | {summary['energy_kj']:.1f} kJ of {a.budget_kj:g} kJ |",
         f"| CPU | mean {f('cpu_pct', lambda v: sum(v) / len(v)):.0f} % |",
         f"| GPU | mean {f('gpu_util_pct', lambda v: sum(v) / len(v)):.0f} %, max {f('gpu_mem_mb', max):.0f} MB |",
         f"| RAM | max {f('ram_used_gb', max):.1f} GB |",
         f"| Temperature | GPU max {f('gpu_temp_c', max):.0f} °C, CPU max {f('cpu_tctl_c', max):.0f} °C |",
         f"| Success | returned within allowance: {summary['returned_within_allowance']}; water cells on track: {summary['water_cells_on_trail']} |",
         "| Notes | |", "",
         "## Predicted vs measured per leg", "",
         "| Leg | T pred (s) | T meas (s) | T error | E pred (kJ) | E meas (kJ) | E error | model |", "|---|---|---|---|---|---|---|---|"]
    for r in legs:
        L.append(f"| {r['leg']} | {r['T_used_s']:.1f} | {r['T_meas_s']:.1f} | {r['err_T_used_pct']:+.0f}% | "
                 f"{r['E_used_j'] / 1000:.2f} | {r['E_meas_j'] / 1000:.2f} | {r['err_E_used_pct']:+.0f}% | {r['model']} ({r['legs_learned_before']} legs) |")
    if summary.get("learned_state"):
        L += ["", "## Learned at the end", "", "```", json.dumps(summary["learned_state"], indent=1), "```"]
    media = sorted(p.relative_to(run_dir).as_posix() for p in (run_dir / "media").glob("*") if p.is_file()) if (run_dir / "media").exists() else []
    L += ["", "## Media", ""] + [f"- `{m}`" for m in media] + ["- `inputs_decKK.png`: input sheet per decision", "",
          "Files: console.txt, decisions.jsonl, legs.csv, summary.json, resources.csv, legs/ (plans, stdout, per-leg outcomes)."]
    (run_dir / "RUN_RECORD.md").write_text("\n".join(L) + "\n")
    log(f"run record: {(run_dir / 'RUN_RECORD.md').relative_to(REPO)}")


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--policy", choices=["B1", "B3", "B4"], default="B4")
    ap.add_argument("--budget-kj", type=float, default=60.0, help="energy allowance incl. the return home (kJ)")
    ap.add_argument("--area", choices=["all", "east", "west", "centre"], default="all",
                    help="explore only frontiers in this part of the map")
    ap.add_argument("--center-ne", type=float, nargs=2, default=None, help="or: explore within --radius of this point")
    ap.add_argument("--radius", type=float, default=30.0)
    ap.add_argument("--step", action="store_true", help="wait for Enter before each leg")
    ap.add_argument("--offline", action="store_true", help="no simulator: move virtually along each chosen path")
    ap.add_argument("--start-ne", type=float, nargs=2, default=None, help="start point (offline; default the spawn 0 0)")
    ap.add_argument("--speed", type=float, default=0.7)
    ap.add_argument("--max-legs", type=int, default=25)
    ap.add_argument("--no-return", action="store_true", help="do not drive home at the end")
    ap.add_argument("--hold-s", type=float, default=1800.0, help="keep the final picture in RViz this long (Ctrl-C ends)")
    ap.add_argument("--learn", action="store_true", help="update the model after every driven leg and use it (plan L3)")
    ap.add_argument("--state", type=Path, default=None, help="start from a saved learned state (state.json)")
    ap.add_argument("--tag", default="", help="added to the run folder name, e.g. on / off")
    ap.add_argument("--no-record", action="store_true", help="no screen recording / screenshots")
    ap.add_argument("--place-ne", type=float, nargs=2, default=None, help="teleport the Husky here first (simulator only)")
    ap.add_argument("--map", choices=["lidar", "raycast"], default=None,
                    help="discovered area: 'lidar' = map built from the LiDAR while driving (default when driving), "
                         "'raycast' = 15 m ray cast on the drone map (the only option with --offline)")
    a = ap.parse_args()
    a.map = "raycast" if a.offline else (a.map or "lidar")

    world = World.load(WORLD)
    geo = (world.cls != 255) & (world.d_obst >= 1.0)
    trav = geo if a.policy == "B1" else world.traversable
    region = None
    if a.center_ne:
        N, E = np.meshgrid(world.north, world.east, indexing="ij")
        region = np.hypot(N - a.center_ne[0], E - a.center_ne[1]) <= a.radius
    elif a.area != "all":
        lo, hi = AREAS[a.area]
        region = np.broadcast_to(((world.east >= lo) & (world.east <= hi))[None, :], world.cls.shape)
    run_dir = REPO / "experiments" / f"{datetime.now().strftime('%Y%m%d_%H%M%S')}_explore_{a.policy}{'_' + a.tag if a.tag else ''}"
    run_dir.mkdir(parents=True)
    logf = (run_dir / "console.txt").open("w")

    def log(m):
        print(m, flush=True); logf.write(m + "\n"); logf.flush()

    log(f"SIMULATION ONLY. policy {a.policy}, allowance {a.budget_kj:g} kJ, area {a.center_ne or a.area}, "
        f"{'offline' if a.offline else 'driving the simulated Husky'}; output {run_dir.relative_to(REPO)}")
    if a.learn and a.offline:
        sys.exit("--learn needs driven legs (no --offline)")
    if a.place_ne and not a.offline:
        ok = place_husky(a.place_ne[0], a.place_ne[1], 0.0, log) or place_husky(a.place_ne[0], a.place_ne[1], 0.0, log)
        if not ok:
            sys.exit("placement failed twice (nothing recorded)")
    model = OnlineModel.load(a.state) if a.state else OnlineModel()
    correct = model.correct if (a.learn or a.state) else None
    state_out = REPO / "models/online_explorer" / run_dir.name / "state.json"
    t_start = time.time()
    procs = {}
    if not a.no_record:
        procs["screen"] = subprocess.Popen([sys.executable, str(REPO / "scripts/record_screen.py"), "--out", str(run_dir / "media")],
                                           stdout=(run_dir / "record_screen.log").open("w"), stderr=subprocess.STDOUT)
    procs["res"] = subprocess.Popen(["/usr/bin/python3", str(REPO / "scripts/resource_logger.py"), "--out", str(run_dir / "resources.csv")],
                                    stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    log(f"model: {'learning ON' if a.learn else 'fixed'}{' from ' + str(a.state) if a.state else ''}; "
        f"recording {'off' if a.no_record else 'on (media/)'}; resources -> resources.csv")
    legs_rows = []
    viz = Viz(world)
    imagery = SurveyImagery(REPO / "experiments/20261014_lake_survey")
    viz.world_map(); viz.slope_map(); viz.obstacles(trav)
    if a.offline:
        n0, e0 = a.start_ne or (0.0, 0.0); hdg = 0.0
    else:
        n0, e0, hdg = husky_pose()
    start = snap(world, trav, n0, e0)
    pos, trail = start, [(n0, e0)]
    known = np.zeros(world.cls.shape, bool)
    live = None
    if a.map == "lidar":
        live = LiveMap.for_world(world, margin_m=30.0)
        snap_out = run_dir / "lidar_start"
        r = subprocess.run([HPY, str(REPO / "scripts/lidar_snapshot.py"), "--out", str(snap_out)], cwd=REPO,
                           capture_output=True, text=True)
        if not snap_out.with_suffix(".npz").exists():
            sys.exit(f"LiDAR snapshot failed: {r.stdout[-300:]} {r.stderr[-300:]}")
        z = np.load(snap_out.with_suffix(".npz"))
        live.integrate(z["points"], *z["pose"])
        known = live.known_on(world)
        viz.live_map(live)
        log(f"discovered area: LiDAR map built while driving (start scan {len(z['points'])} points, {live.area_m2():.0f} m2)")
    else:
        log("discovered area: 15 m ray cast on the drone map (an estimate; over-counts ~46 % vs LiDAR, results/20261018_lidar_area_check)")
    dist_home, prev_home = dijkstra(trav, start)
    budget = a.budget_kj * 1000.0
    E_used = T_used = 0.0
    dec = (run_dir / "decisions.jsonl").open("w")
    for k in range(1, a.max_legs + 1):
        if live is None:
            known |= world.visible_from(*pos)
        cands, best, _, _ = decide(world, known, pos, start, a.policy, budget, E_used, trav, dist_home, prev_home,
                                   v_plan=a.speed, region=region, correct=correct)
        area = live.area_m2() if live is not None else float((known & ((world.cls == 1) | (world.cls == 2))).sum()) * world.res ** 2
        info = (f"{a.policy} decision {k}\nbattery left {(budget - E_used) / 1000:.1f}/{a.budget_kj:g} kJ "
                f"(used {E_used / 1000:.1f})\narea {area:.0f} m2")
        if correct is not None:
            sm = model.summary()
            info += (f"\nlearned ({sm['legs']} legs): time x{sm['k_T']['grass']:.2f} grass x{sm['k_T']['sand']:.2f} sand"
                     f"\nenergy x{sm['k_E']['grass']:.2f} grass x{sm['k_E']['sand']:.2f} sand")
        viz.known(known); viz.candidates(cands, best); viz.robot(*world.to_ne(*pos), hdg, trail, info)
        if best is not None:
            sheet = render(world, imagery, cands[best], k=k, policy=a.policy, v_plan=a.speed, E_used=E_used,
                           budget_j=budget, reserve_j=0.10 * budget, weights=DEFAULT_W, scales=SCALE,
                           mz={"grass": 0.0176, "sand": 0.0258},
                           learned=model.summary() if correct is not None else None)
            sheet.save(run_dir / f"inputs_dec{k:02d}.png"); viz.sheet(sheet)
        viz.spin(1.2)
        if not a.no_record:
            try:
                record_screen.shot(run_dir / "media" / f"decision_{k:02d}.jpg")
            except OSError as exc:
                log(f"  screenshot failed: {exc}")
        ok = sorted([c for c in cands if c["score"] is not None], key=lambda c: -c["score"])
        rej = {}
        for c in cands:
            if c["rejected"]:
                rej[c["rejected"]] = rej.get(c["rejected"], 0) + 1
        log(f"\n=== decision {k}: {len(cands)} frontier candidates, {len(ok)} feasible; rejected {rej or 'none'}")
        log(f"  {'#':>2} {'goal N,E':>14} {'new m2':>7} {'L m':>6} {'T s':>6} {'E kJ':>6} {'vib':>6} {'score':>7}")
        for r, c in enumerate(ok[:10], 1):
            o = c["o"]
            log(f"  {r:>2} {c['goal_ne'][0]:6.1f},{c['goal_ne'][1]:6.1f} {c['gain_m2']:7.0f} {o['L']:6.1f} {o['T']:6.1f} "
                f"{o['E'] / 1000:6.2f} {o['V']:6.3f} {c['score']:7.3f}{'  <- chosen' if c is cands[best] else ''}")
        rec = {"k": k, "pos_ne": world.to_ne(*pos), "E_used_j": E_used, "area_m2": area,
               "candidates": [{"goal_ne": c["goal_ne"], "score": c["score"], "rejected": c["rejected"], "gain_m2": c["gain_m2"],
                               **({kk: c["o"][kk] for kk in ("L", "T", "E", "V", "max_slope")} if c["o"] else {})} for c in cands]}
        if best is None:
            log("  no feasible candidate: exploration ends"); dec.write(json.dumps(rec) + "\n"); break
        c = cands[best]
        if a.policy in ("B1", "B3") and E_used + c["o"]["E"] > budget:
            log("  allowance spent (B1/B3 have no energy model): exploration ends"); dec.write(json.dumps(rec) + "\n"); break
        if a.step:
            ans = input("  Enter = drive the chosen path, q = stop exploring: ").strip().lower()
            if ans == "q":
                dec.write(json.dumps(rec) + "\n"); break
        if a.offline:
            pos = c["path"][-1]
            trail += [world.to_ne(i, j) for i, j in c["path"]]
            for i, j in c["path"][::8]:
                known |= world.visible_from(i, j)
            E_used += c["o"]["E"]; T_used += c["o"]["T"]
            rec["measured"] = {"mode": "offline (prediction applied)"}
        else:
            res = drive_leg(world, c["path"], run_dir, k, a.speed, log, prefix=f"ex_{a.policy}{a.tag}_")
            if res is None:
                dec.write(json.dumps(rec) + "\n"); break
            track, T_m, E_m, cap = res
            meas = measure_leg(REPO / cap, world, run_dir / "legs" / f"leg{k:02d}_outcomes")
            T_m, E_m = meas["T"], meas["E"]
            o = c["o"]
            row = {"leg": k, "capture": cap, "L_pred_m": o["L"], "L_driven_m": meas["L"],
                   "T_base_s": o.get("T_base", o["T"]), "T_used_s": o["T"], "T_meas_s": T_m,
                   "E_base_j": o.get("E_base", o["E"]), "E_used_j": o["E"], "E_meas_j": E_m,
                   "model": "learned" if correct is not None else "fixed", "legs_learned_before": model.legs,
                   "stuck": meas["stuck"]}
            for q in ("T", "E"):
                row[f"err_{q}_base_pct"] = 100 * (row[f"{q}_base_{'s' if q == 'T' else 'j'}"] / row[f"{q}_meas_{'s' if q == 'T' else 'j'}"] - 1)
                row[f"err_{q}_used_pct"] = 100 * (row[f"{q}_used_{'s' if q == 'T' else 'j'}"] / row[f"{q}_meas_{'s' if q == 'T' else 'j'}"] - 1)
            legs_rows.append(row)
            if meas["stuck"]:
                log("  STUCK: the leg was not completed (map said drivable); kept as an outcome, NOT used for learning")
            elif a.learn:
                model.update(o["by_surface"], T_m, E_m, meas["mz"])
                model.save(state_out)
            try:
                drone_video(REPO / cap, run_dir / "media" / f"drone_leg{k:02d}.mp4")
            except OSError:
                pass
            trail += track
            if live is not None:
                a_before = live.area_m2()
                live.integrate_capture(REPO / cap / "Husky1")
                known = live.known_on(world); viz.live_map(live)
                row["gain_pred_m2"] = c["gain_m2"]; row["gain_meas_m2"] = live.area_m2() - a_before
                log(f"  LiDAR map: +{row['gain_meas_m2']:.0f} m2 new (predicted {c['gain_m2']:.0f}), total {live.area_m2():.0f} m2")
            else:
                for n, e in track[::10]:
                    known |= world.visible_from(*world.to_cell(n, e))
            n1, e1, hdg = husky_pose()
            pos = snap(world, trav, n1, e1)
            E_used += E_m; T_used += T_m
            rec["measured"] = {"capture": cap, "T_s": T_m, "E_model_on_real_motion_j": E_m,
                               "predicted_T_s": c["o"]["T"], "predicted_E_j": c["o"]["E"]}
            log(f"  leg done: time {T_m:.1f} s (predicted {c['o']['T']:.1f}, error {row['err_T_used_pct']:+.0f}%), "
                f"energy {E_m / 1000:.2f} kJ (predicted {c['o']['E'] / 1000:.2f}, error {row['err_E_used_pct']:+.0f}%) -> {cap}")
            if a.learn:
                sm = model.summary()
                log(f"  learned after {sm['legs']} legs: time x{sm['k_T']['grass']:.2f} grass / x{sm['k_T']['sand']:.2f} sand, "
                    f"energy x{sm['k_E']['grass']:.2f} / x{sm['k_E']['sand']:.2f}, Mz {sm['mz']['grass']:.4f} / {sm['mz']['sand']:.4f}")
        dec.write(json.dumps(rec) + "\n"); dec.flush()
    # return home
    back = None
    if pos != start and not a.no_return:
        path = extract(prev_home, start, pos)
        if path:
            path = path[::-1]
            back = path_outcomes(world, path, a.speed, {"grass": 0.0176, "sand": 0.0258})
            if correct is not None:
                back = correct(back)
            log(f"\n=== returning home: {back['L']:.0f} m, predicted {back['E'] / 1000:.2f} kJ")
            viz.candidates([{"goal_ne": world.to_ne(*start), "score": 1.0, "rejected": None, "path": path, "o": back}], 0); viz.spin()
            if a.step:
                input("  Enter = drive home: ")
            if a.offline:
                E_used += back["E"]; T_used += back["T"]; trail += [world.to_ne(i, j) for i, j in path]; pos = start
            else:
                res = drive_leg(world, path, run_dir, 99, a.speed, log, prefix=f"ex_{a.policy}{a.tag}_home_")
                if res:
                    trail += res[0]
                    if live is not None:
                        live.integrate_capture(REPO / res[3] / "Husky1"); viz.live_map(live)
                    mh = measure_leg(REPO / res[3], world, run_dir / "legs" / "leg99_outcomes")
                    T_used += mh["T"]; E_used += mh["E"]
                    n1, e1, hdg = husky_pose(); pos = snap(world, trav, n1, e1)
                    log(f"  home leg done: time {mh['T']:.1f} s (predicted {back['T']:.1f}), energy {mh['E'] / 1000:.2f} kJ "
                        f"(predicted {back['E'] / 1000:.2f}){' STUCK' if mh['stuck'] else ''}; now {math.dist(world.to_ne(*pos), world.to_ne(*start)):.1f} m from home")
    area = live.area_m2() if live is not None else float((known & ((world.cls == 1) | (world.cls == 2))).sum()) * world.res ** 2
    if live is not None:
        np.savez_compressed(run_dir / "live_map.npz", occupancy=live.occupancy(), elevation=live.elevation(),
                            i0=live.i0, j0=live.j0, res=live.res)
    summary = {"policy": a.policy, "allowance_kj": a.budget_kj, "area_m2": area,
               "area_definition": ("LiDAR map built while driving (0.5 m cells with a return within 15 m)" if live is not None
                                   else "ray cast on the drone map (estimate)"), "energy_kj": E_used / 1000,
               "time_s": T_used, "returned_within_allowance": bool(math.dist(world.to_ne(*pos), world.to_ne(*start)) <= 3.0
                                                                   and E_used <= budget),
               "water_cells_on_trail": int(sum(1 for n, e in trail if 0 <= world.to_cell(n, e)[0] < world.cls.shape[0]
                                               and 0 <= world.to_cell(n, e)[1] < world.cls.shape[1]
                                               and world.cls[world.to_cell(n, e)] == 0)),
               "mode": "offline" if a.offline else "simulator", "energy_status": "modelled"}
    summary.update({"model": "learned" if a.learn else ("loaded state" if a.state else "fixed"),
                    "learned_state": model.summary() if correct is not None else None, "legs_driven": len(legs_rows)})
    (run_dir / "summary.json").write_text(json.dumps(summary, indent=1))
    import csv
    if legs_rows:
        with (run_dir / "legs.csv").open("w", newline="") as f:
            wr = csv.DictWriter(f, fieldnames=list(legs_rows[0])); wr.writeheader(); wr.writerows(legs_rows)
    for name in ("res", "screen"):
        if name in procs:
            procs[name].send_signal(2)
    for name in ("res", "screen"):
        if name in procs:
            try:
                procs[name].wait(timeout=600)
            except subprocess.TimeoutExpired:
                procs[name].kill()
    write_record(run_dir, a, summary, legs_rows, t_start, log)
    viz.known(known); viz.robot(*world.to_ne(*pos), hdg, trail,
                                f"{a.policy} done\narea {area:.0f} m2\nenergy {E_used / 1000:.1f}/{a.budget_kj:g} kJ"); viz.spin(1.0)
    log(f"\nSUMMARY {json.dumps(summary)}\noutput: {run_dir.relative_to(REPO)}")
    if a.step:
        input("Enter = close (the picture disappears from RViz): ")
    else:
        log(f"keeping the final picture in RViz for {a.hold_s:.0f} s (Ctrl-C to close)")
        try:
            viz.spin(a.hold_s)
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
