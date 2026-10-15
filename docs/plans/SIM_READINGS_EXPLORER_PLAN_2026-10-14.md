# Complete plan to 23 Oct 2026: supervisor I/O readings on Brushify Woodland → predictor → resource-aware explorer

## Context
The project end date is **23 Oct 2026** (user, 2026-10-14). Active scope is resource-aware exploration (D-017). The
supervisor's I/O model (inputs: UAV view + reference trajectory x, ẋ, with robot and sensors fixed; outputs: time,
energy, discovered area, traversability, risk) is the per-frontier predictor
(`docs/diagrams/11_supervisor_io_flow.png`). The user chose **simulation**, the **Brushify Woodland** map and a
**simulated Husky A200 battery** (modelled, never called measured).

## Already done (2026-10-14, not yet committed)
- `scripts/resource_logger.py` + 4 tests: CPU/RAM/GPU/temperature at 1 Hz (R1 core).
- Battery simulation:
  - `ml/energy/drive_power.py`: rolling + grade + acceleration + skid-steer turning power, using A200 spec
    values and literature surface constants.
  - `ml/energy/battery.py` HUSKY_A200: updated from the Clearpath manual.
  - `scripts/sim_battery.py`: writes `Husky1/battery_model.{csv,json}`, status "modelled".
  - 18 tests pass. Checked on an old capture: 87/121/166 W on smooth/gravel/rock, against an A200 rated average
    of about 160 W.
- `results/20261014_sim_readings/` (RA01 drive set, kept as the second environment / fallback), `WORKLOG.md`,
  knowledge-base entry.

## Phase A: Woodland readings (14–16 Oct)
1. **Commit** the work above (by path, no data).
2. **User closes the Unreal editor.** Then `rae sim start --map /Game/Brushify/Maps/Forest/Woodland --rviz`.
   Check:
   - the Husky rests on the ground (PlayerStart), the drone goes up, the IMU rate is ≥ 60/s;
   - the render rate is acceptable on the heavy foliage map;
   - the Husky collides correctly with rocks and trees.

   If anything fails, fix it and log it in the knowledge base (move the PlayerStart, or lower scalability with
   `t.MaxFPS`).
3. **Survey:** `rae survey woodland --alt 60` at 2–4 points → `experiments/<date>_woodland_survey/`. Then
   `scripts/search_routes.py` finds clear straight lanes of 25–30 m, using the existing depth-based clearance.
   Pick **6 lanes in 2 separate areas** (rule: test at several locations), each crossing different ground (grass,
   dirt path, rocky, forest floor).
4. **Surface map:** draw surface polygons on the survey image in the layout JSON format (`strips` with `surface`,
   `polygon_ne_m`) → `results/20261014_sim_readings/woodland/surface_map.json`. **The user confirms the labels**
   before use. It feeds `sim_battery.py --layout` and the per-segment surface column.
5. **Drive set** `woodland/drive_set.sh`, built on `common.sh` (`run_tt`, GPU_HOLD, one-driver check):
   - lane drives through `run_route_session.py --placement teleport` (the existing route path) or
     `tt_capture_run.py --waypoints`;
   - 6 lanes × 3 speeds (0.5/0.7/0.85 m/s, governor) × 2 repeats = **36 drives**;
   - resource logger around the set;
   - dry run first, then **one pilot drive checked fully** (capture gates, battery, resources), then the set;
   - the user confirms the Husky is positioned before the first capture; restart the drone follower afterwards.

## Phase B: the readings table (16–17 Oct)
6. `scripts/trajectory_outcomes.py` (unchanged) with the surface map as the layout → `segments.csv` (2.5 m windows:
   T, v_real, dv, Mz, Mω, tilt, d_min, area_new, xte) and `drives.csv`.
7. `results/20261014_sim_readings/join_readings.py` adds, per window and per drive:
   - battery: E_model, mean P, SoC drop, from `battery_model.csv`;
   - resources: CPU/GPU means and maxima, from `resources.csv`;
   - inputs: drone patch path and x, ẋ.

   It writes `readings_segments.csv` and `readings_drives.csv`.
8. **Integrity check before writing anything up:**
   - every output is nonconstant across surface and speed;
   - stalls are kept and flagged;
   - capture-gate failures are listed;
   - the unknown-surface fraction is reported.

   Then `RESULTS.md` with tables by area × surface × speed, the measured-vs-modelled column, and the failures.

## Phase C: predictor f (17–19 Oct)
9. Features per segment:
   - the drone patch → frozen DINOv2 / ResNet18 (existing `ml/dinov2`, `ml/traversability`; GPU);
   - x, ẋ terms: v_ref, curvature, length, grade from the survey depth.
10. Targets: T, dv, Mz, Mω, d_min, area_new, tilt, and E_model (flagged: it depends on the surface map, so predicting
    it shows only that surface is learnt).
11. Evaluation:
    - grouped CV by lane and by area (train one area, test the other);
    - baselines: constant, speed-only, surface-oracle;
    - bootstrap CIs by drive.

    Pass means beating speed-only for T/dv and beating constant for the rest; report every failure. Output:
    `results/20261019_predictor/`.

## Phase D: resource-aware explorer in simulation (19–21 Oct)
12. Discovered-area grid (R2, the same 0.5 m LiDAR-cell definition as the labels) and frontier detection (R3) as
    ROS-free modules in `ml/exploration/`, with unit tests on synthetic grids (labelled fixture).
13. Utility:
    - U(f) = w_A·A − w_T·T − w_E·E − w_V·V − w_C·C, from the predictor's outputs on the survey map;
    - hard risk gate (d_min, tilt), reusing the fail-closed feasibility in `ml/costmap/feasibility.py`;
    - return-energy reserve from `ml.energy.battery`.

    Weights are fixed before testing.
14. Comparison on Woodland:
    - **offline** first: B1 (area ÷ distance) vs B3/B4 on the survey map, with the battery budget;
    - then **a few live runs** of B1 and B4 with the same start and budget, logging area, time, modelled energy,
      risk and resources.

    Output: `results/20261021_explorer/`. B0/B2 only if time allows.

## Phase E: report and handover (22–23 Oct)
15. Final report: readings table, predictor results, explorer comparison, limits (simulation only, modelled energy,
    one map family). Weekly-record slides. Docs, knowledge base, handoff, `rae index`, Graphify, commit, push.

## Output folders
- captures: `experiments/`
- readings: `results/20261014_sim_readings/woodland/`
- predictor: `results/20261019_predictor/`
- explorer: `results/20261021_explorer/`
- weights: `models/`

## Verification
- Tests:
  - `pytest ml/energy scripts/tests/test_resource_logger.py` plus new explorer tests;
  - the drive-set dry run prints 36 commands.
- The pilot drive passes `check_capture`; `battery_model.json` has status "modelled"; the resource CSV covers the
  drive.
- The readings table has 36 drives, all `domain: sim`, with nonconstant outputs. The predictor is reported against
  baselines, with failures listed.
- The explorer comparison uses the same start and budget for each method, with frozen weights.
- Graphify `--check` CURRENT before each commit.

## Risks
- **Woodland may not suit the robot:** heavy foliage, low render rate, trees blocking lanes. Fallback: the RA01
  drive set, already prepared in `results/20261014_sim_readings/`.
- **Phase D is the largest:** if time runs short, keep the offline explorer comparison and report live runs as not
  done.

## Subtasks (2026-10-14; each one is checked before the next starts)

**A. Woodland readings (14–16 Oct)**
- [x] A1 Commit the Husky reference sheet.
- [x] A2 User closes the editor. Start Woodland; check the spawn, drone, IMU rate ≥ 60/s, render rate and collisions.
- [x] A3 Drone survey at 60 m, 2–4 points.
- [x] A4 Find straight 25–30 m lanes with the existing route search; pick 6 lanes in 2 areas.
- [x] A5 Draw the surface map (grass/dirt/rock/forest floor). **The user confirms it.**
- [x] A6 Write the Woodland `drive_set.sh` (36 drives) and do a dry run.
- [x] A7 **The user confirms the Husky is positioned.** One pilot drive, then a full check (capture gates, battery,
  resources).
- [x] A8 Run the 36 drives, then restart the drone follower.

**B. Readings table (16–17 Oct)**
- [x] B1 `trajectory_outcomes.py` → per-segment and per-drive outcomes.
- [x] B2 `sim_battery.py` on every drive.
- [x] B3 `join_readings.py`: outcomes + battery + resources + inputs (patch, x, ẋ).
- [x] B4 Integrity checks: nonconstant values, stalls kept, gate failures listed.
- [x] B-fix1 Simulator brake fixed (user choice): plugin api-brake + `--api-brake`, tested on L6/L4
- [x] B-fix2 Two sand lanes along the beach added (L7, L8; user choice)
- [x] B-redo1 48 drives with the bang-bang brake: speed held, but brake chatter made Mz invalid at 0.5/0.7 (kept as runs_chatter/)
- [x] B-fix3 Smooth speed controller (`--smooth-brake`): tested, chatter gone, Mz normal
- [x] B-redo2 Re-run 48 drives with the smooth controller, then B1–B4 again (48/48, 515 segments; sand constants added to the battery model)
- [x] B5 `RESULTS.md` (by area × surface × speed; measured vs modelled).

**C. Predictor f (17–19 Oct)**
- [x] C1 Cut a drone patch per segment and extract DINOv2/ResNet18 features (GPU).
- [x] C2 Build the feature table: image features + v_ref, curvature, grade.
- [x] C3 Baselines: constant, speed-only, surface-oracle.
- [x] C4 Train heads per output; grouped CV by lane and by area.
- [x] C5 Bootstrap CIs and pass/fail per output; write RESULTS.

**D. Resource-aware explorer (19–21 Oct)**
- [x] D1 `ml/exploration/`: discovered-area grid + frontier detection, with tests.
- [x] D2 Utility U(f), risk gate, battery return reserve, with tests.
- [x] D3 Freeze the weights and the protocol.
- [x] D4 Offline comparison B1 vs B3/B4 on the Woodland survey map.
- [ ] ~~D5~~ SKIPPED by user decision 2026-10-15 (live HERCULES runs not done; offline result only) — Live runs in simulation (B1 vs B4, same start and budget).
- [x] D6 Results: area, time, modelled energy, risk, resources.

**E. Report (22–23 Oct)**
- [ ] E1 Final report.
- [ ] E2 Slides / weekly record.
- [ ] E3 Docs, knowledge base, handoff, index, Graphify.
- [ ] E4 Commit and push.
