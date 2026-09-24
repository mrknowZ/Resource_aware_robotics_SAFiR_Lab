# Capture (drone, driving, placement, logging)

### Drone orbits at 35–45° tilt under station-keeping
- **Cause:** a stream of per-tick velocity commands (20 Hz) destabilises SimpleFlight here.
- **Fix:** glide mode — one smooth `moveToPositionAsync` every 2 s (`--drone-update-s 2.0 --drone-vmax 2.0` in `scripts/drive_straight_capture.py`). Tilt p95 now 3–8°.
- **Also:** never run two followers at once (check the real python PID, not the launcher's).

### `takeoffAsync` does nothing on this map
- **Fix:** lift with a move command; `Rig.ensure_airborne()` retries, then places the drone at altitude and hovers.

### Drone on the ground at capture start (SW2, SW4) passed the gates
- **Cause:** "Husky in frame" checks horizontal distance only.
- **Fix:** gate "drone at 7–13 m AGL in ≥ 90% of frames" (`check_run` in `scripts/run_route_session.py`); importer skips frames outside 7–13 m (`--drone-height-band`).
- **SW4:** climbing drone passed ~1 m from the Husky; Husky IMU 46 m/s² jolt → run excluded.

### Circling between runs
- **Cause:** driven transfers — throttle arcs on a ~6 m radius; pivots were checked for "stuck" by distance only; pivot while rolling left runs 54–62° off heading.
- **Fix:** `--placement teleport` (simulation only) — no transfers at all. If driving is ever needed: pivot at zero throttle from standstill (~7°/s), count yaw as progress, verify heading before capturing.

### IMU logger exits before the run
- **Cause 1:** its pose self-check (two RPC reads, 1e-6 m tolerance) fails on a moving vehicle.
- **Cause 2:** its "ready" line block-buffered through the pipe.
- **Fix:** driver waits for the logger's ready line before moving; logger run with `python -u`.

### Speed wanders ±20%
- **Fix:** integral term `--throttle-ki 0.3`; 6 m run-up before the route line.

### Median-strip berm traps the Husky
- Depth shows it < 0.4 m, but the Husky high-centres (roll 15°, pitch 12°). No routes along it; berm is a no-go zone for transfers.

### Planner treats slopes as obstacles
- **Fix:** `--ground local` (morphological opening) in `scripts/plan_routes_from_topview.py`.

### Hand-placed routes clip obstacles
- **Fix:** `scripts/search_routes.py` — samples 30,000 lines, keeps the clearest, non-overlapping ones.

### Route tools (in order)
`scripts/survey_topview.py` → `scripts/plan_routes_from_topview.py --ground local` →
`scripts/search_routes.py` → `scripts/run_route_session.py --placement teleport`.
