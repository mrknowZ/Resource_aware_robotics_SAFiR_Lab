#!/usr/bin/env python3
"""Step 3 main batch (trajectory-outcome plan, option (b): uphill/flat only). SIMULATION ONLY.

Run detached from the repository root (session background tasks die after ~30 min):
  setsid nohup /home/holetown/hercules_ws/herculesvenv/bin/python results/20261001_step3_outcome_drives/run_batch.py \
      > results/20261001_step3_outcome_drives/batch_stdout.txt 2>&1 < /dev/null &
Order: seed-0 track drives, road drives, then the held-out (seed 1) track is rebuilt, verified against the 2026-09-26
record, and driven. Retry rule (WORKLOG step 2): retry once only if nothing was driven (placement failed, no capture
folder). Log: batch_log.txt (one line per event); summary: batch_summary.json.
"""
import json
import math
import re
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
PY = "/home/holetown/hercules_ws/herculesvenv/bin/python"
sys.path.insert(0, str(REPO / "scripts"))
COMMON = ["--front-hz", "2", "--lidar-hz", "10", "--brake-kp", "4", "--stuck-s", "5"]
PATHS = str(HERE / "paths.json")
SEED0, SEED1 = HERE / "track_seed0", HERE / "track_seed1"
ROAD = {"start": (-0.88, -0.64), "heading_deg": -48.2, "length_m": 22.0}
LOG = open(HERE / "batch_log.txt", "a")
summary = []


def log(msg):
    line = f"{datetime.utcnow():%H:%M:%S} {msg}"
    print(line, flush=True); LOG.write(line + "\n"); LOG.flush()


def track_drive(run, layout, speed, lane=None, path=None, fixed=None, prefix="s3_t"):
    args = [PY, "scripts/tt_capture_run.py", "--run", str(run), "--speed", f"{speed:g}", "--tag-prefix", prefix,
            "--layout-dir", str(layout)] + COMMON
    args += (["--waypoints", PATHS, "--path-name", path, "--steer-kp", "3", "--lookahead", "3"] if path
             else ["--lane-e", f"{lane:g}", "--direction", "south"])
    if fixed is not None:
        args += ["--fixed-throttle", f"{fixed:g}"]
    desc = f"{prefix}{run:02d} {'path ' + path if path else f'lane E {lane:g}'} speed {speed:g}" + \
           (f" fixed {fixed:g}" if fixed is not None else "")
    for attempt in (1, 2):
        log(f"START {desc} (attempt {attempt})")
        try:
            out = subprocess.run(args, cwd=REPO, capture_output=True, text=True, timeout=480)
            text, rc = out.stdout + out.stderr, out.returncode
        except subprocess.TimeoutExpired as exc:
            text, rc = str(exc.stdout or ""), -9
        cap = re.findall(r"CAPTURE_DIR (\S+)", text)
        res = re.findall(r"RESULT: (\w+)", text)
        stuck = re.findall(r"STUCK -- (.*)", text)
        log(f"END   {desc}: rc={rc} capture={cap[-1] if cap else None} result={res[-1] if res else None}"
            + (f" STUCK {stuck[-1]}" if stuck else ""))
        if cap:
            summary.append({"drive": desc, "capture": cap[-1], "rc": rc, "result": res[-1] if res else None,
                            "stuck": stuck[-1] if stuck else None, "attempt": attempt})
            return
        if attempt == 1:
            log(f"RETRY {desc}: nothing was driven ({'PLACE FAILED' if 'PLACE FAILED' in text else 'no capture folder'})")
    summary.append({"drive": desc, "capture": None, "rc": rc, "result": "NOT DRIVEN", "attempt": 2})


def road_drive(run, speed, offset_m=0.0, fixed=None):
    import run_route_session as rrs
    h = math.radians(ROAD["heading_deg"])
    n0 = ROAD["start"][0] - math.sin(h) * offset_m          # right of the heading = (-sin h, cos h) in NED
    e0 = ROAD["start"][1] + math.cos(h) * offset_m
    tag = f"s3_rd{run:02d}"
    desc = f"{tag} road speed {speed:g}" + (f" offset {offset_m:+g} m" if offset_m else "") + \
           (f" fixed {fixed:g}" if fixed is not None else "")
    for attempt in (1, 2):
        log(f"START {desc} (attempt {attempt})")
        rig = rrs.Rig(20.0, 4.0)
        if not rig.drone.isApiControlEnabled("Drone1"):
            rig.drone.enableApiControl(True, "Drone1")
        err = rig.place(n0, e0, h, log)
        if err:
            log(f"PLACE FAILED {desc}: {err}")
            if attempt == 1:
                continue
            summary.append({"drive": desc, "capture": None, "result": "NOT DRIVEN", "attempt": attempt}); return
        p, yaw = rig.husky()
        if abs((math.degrees(yaw) - ROAD["heading_deg"] + 180) % 360 - 180) > 2.0:
            subprocess.run([str(REPO / "tools/rae"), "husky", "turn", f"{ROAD['heading_deg']:g}"], cwd=REPO, check=False)
        cmd = [str(REPO / "tools/rae"), "capture", "--heading", f"{ROAD['heading_deg']:g}", "--distance",
               f"{ROAD['length_m']:g}", "--agl", "20", "--speed", f"{speed:g}", "--tag", tag, "--",
               "--throttle-ki", "0.3"] + COMMON + (["--fixed-throttle", f"{fixed:g}"] if fixed is not None else [])
        try:
            out = subprocess.run(cmd, cwd=REPO, capture_output=True, text=True, timeout=480)
            text, rc = out.stdout + out.stderr, out.returncode
        except subprocess.TimeoutExpired as exc:
            text, rc = str(exc.stdout or ""), -9
        caps = re.findall(r"Output folder: (\S+_capture)", text)
        res = re.findall(r"RESULT: (\w+)", text)
        stuck = re.findall(r"STUCK -- (.*)", text)
        log(f"END   {desc}: rc={rc} capture={caps[-1] if caps else None} result={res[-1] if res else None}"
            + (f" STUCK {stuck[-1]}" if stuck else ""))
        if caps:
            cap = REPO / caps[-1]
            n1, e1 = n0 + math.cos(h) * ROAD["length_m"], e0 + math.sin(h) * ROAD["length_m"]
            (cap / "route.json").write_text(json.dumps({
                "run": tag, "capture_dir": caps[-1], "created": datetime.now().isoformat(timespec="seconds"),
                "map": "RuralAustralia_Example_01", "layout": str((HERE / "road_layout.json").relative_to(REPO)),
                "layout_seed": "road", "start_ne_planned": [round(n0, 3), round(e0, 3)],
                "end_ne_planned": [round(n1, 3), round(e1, 3)], "heading_deg": ROAD["heading_deg"],
                "length_m": ROAD["length_m"], "direction": "road north-west (flat, then +0.6 deg uphill)",
                "lane_offset_m": offset_m, "speed_m_s": speed, "fixed_throttle": fixed,
                "note": "RA01 road drive, Step 3 of the trajectory-outcome plan (simulation)"}, indent=1))
            summary.append({"drive": desc, "capture": caps[-1], "rc": rc, "result": res[-1] if res else None,
                            "stuck": stuck[-1] if stuck else None, "attempt": attempt})
            return
        if attempt == 1:
            log(f"RETRY {desc}: no capture folder")
    summary.append({"drive": desc, "capture": None, "result": "NOT DRIVEN", "attempt": 2})


def save():
    (HERE / "batch_summary.json").write_text(json.dumps(summary, indent=1))


log("=== batch start (seed 0, road, seed 1)")
# seed 0 (training layout), already built in track_seed0 (pre-flight F1-F3 used it)
plan0 = [(4, dict(speed=0.5, lane=6)), (5, dict(speed=0.5, lane=9)), (6, dict(speed=0.9, lane=5)),
         (7, dict(speed=0.9, lane=10)), (8, dict(speed=0.7, lane=7)), (9, dict(speed=0.7, lane=11)),
         (10, dict(speed=0.6, lane=6, fixed=0.45)), (11, dict(speed=0.6, lane=10, fixed=0.55)),
         (12, dict(speed=0.7, path="s_a15_l16")), (13, dict(speed=0.9, path="s_a25_l20")),
         (14, dict(speed=0.7, path="s_a25_l20")), (15, dict(speed=0.9, lane=15.5))]
for run, kw in plan0:
    track_drive(run, SEED0, **kw); save()
# road (north-west from the spawn point)
for run, kw in ((1, dict(speed=0.5)), (2, dict(speed=0.7)), (3, dict(speed=0.9)), (4, dict(speed=0.9, offset_m=1.5)),
                (5, dict(speed=0.6, fixed=0.55))):
    road_drive(run, **kw); save()
# held-out layout (seed 1): park outside the strips, rebuild, verify against the 2026-09-26 record
log("=== rebuild held-out track (seed 1)")
park = subprocess.run([PY, "-c", "import sys; sys.path.insert(0,'scripts'); import run_route_session as r; "
                       "g=r.Rig(20.0,4.0); print('PARK', g.place(9.0, 9.0, 0.0, print) or 'ok')"],
                      cwd=REPO, capture_output=True, text=True, timeout=300)
log("park: " + " ".join(re.findall(r"PARK .*", park.stdout)))
b = subprocess.run([PY, "scripts/build_test_track.py", "--seed", "1", "--order", "coarse_rock,fine_gravel,smooth",
                    "--out", str(SEED1), "--ground-cache",
                    "results/20260926_test_track_heldout/ground_grid_collision.npz"],
                   cwd=REPO, capture_output=True, text=True, timeout=600)
log("build: " + " ".join(re.findall(r"total spawned.*", b.stdout)))
try:
    same = (json.loads((REPO / "results/20260926_test_track_heldout/layout_objects.json").read_text())["objects"]
            == json.loads((SEED1 / "layout_objects.json").read_text())["objects"])
except Exception as exc:
    same = False; log(f"verify failed: {exc}")
log(f"held-out track identical to the record: {same}")
if same:
    plan1 = [(1, dict(speed=0.5, lane=7)), (2, dict(speed=0.9, lane=9)), (3, dict(speed=0.9, lane=11)),
             (4, dict(speed=0.7, lane=6)), (5, dict(speed=0.6, lane=8, fixed=0.45)),
             (6, dict(speed=0.6, lane=10, fixed=0.55)), (7, dict(speed=0.9, path="s_a15_l16")),
             (8, dict(speed=0.9, path="s_a25_l20")), (9, dict(speed=0.9, lane=15.5))]
    for run, kw in plan1:
        track_drive(run, SEED1, prefix="s3_h", **kw); save()
else:
    log("SKIPPED the held-out drives: the rebuilt track does not match the record")
save()
log(f"=== batch done: {sum(1 for s in summary if s.get('capture'))} drives with a capture, "
    f"{sum(1 for s in summary if s.get('result') == 'PASS')} PASS")
