# Week 9 running record — 6 October to Tuesday 13 October 2026 (presentation day)

**Purpose:** the source for the Week-9 presentation and report. Updated as work happens (newest entries at the bottom of
each day). Starts where the Week-8 deck ended (`results/20261005_week08_presentation/`, v3 commit 33dafd6, 6 Oct ≈ 06:15
UTC). Every item names its evidence. Simulation results are not real-robot results. Times UTC.

## Headline results so far
| # | Result | Verdict | Evidence |
|---|---|---|---|
| 1 | Blur "helps" the drone model (opposite to paper Fig. 4) was a **data leak**: the paper's 5-fold split puts patches 0.3 m apart from the same drive in training; with drive-grouped folds the blur effect is −0.010 / +0.003 / +0.017 (no reliable effect) | Explained — Fig. 4 inversion withdrawn | commit 3c55194; `results/20261003_blur_investigation/WORKLOG.md`; KB `evaluation.md` |
| 2 | Simulated battery energy (Mp): per-substep wheel-energy signals fail the pre-registered physics tests (slope mass ratio 0.19 vs 1.0 required; acceleration ratios far off; T6/T7 fail); terrain ordering holds | **FAIL** — no validated simulated Mp; energy kept out of the planner | `results/20261006_sprint/ENERGY_VERDICT.md`, `results/20261003_power_model/` |
| 3 | Planner drives on ResNet18 and DINOv3 cost maps: paths cross only smooth ground, ≈ 95 % less vibration than straight drives, 18–20 % longer | Reproduced for 3 backbones | `results/20261006_planner_models/RESULTS.md` |
| 4 | Stabilised drone camera result recomputed independently on the strict new-location test: drone Mz error 0.403 / 0.417 / 0.407 vs front 0.549 / 0.543 / 0.528 (ResNet18 / DINOv2 / DINOv3) | Holds; protocol P alone is not generalisation evidence | `results/20261006_sprint/RECOMPUTED_E5.json`, `DATASET_AUDIT.json` |
| 5 | Real Jackal field results re-run from the raw releases: key outputs byte-identical | Reproducible | `results/20261006_sprint/FIELD_REPRODUCTION.md` |
| 6 | Held-out-layout trajectory test (predicted before driving, 10 fresh held-out drives) | **Vibration, angular vibration, tilt PASS**; time and speed loss not shown; area FAIL (2/10 within 10 %), clearance 9/10 | `results/20261006_trajectory_test/RESULTS.md` |
| 7 | Model demo: held-out track, straight vs ResNet18-planned path | −94.7 % vibration (18.40 → 0.97 Mz·m), both reached the goal | `results/20261006_model_demo/analysis/DRIVES.md` |

## Day log

### Tuesday 6 October
- 06:22 Blur investigation closed: the blur gain was the protocol-P neighbour leak (commit 3c55194).
- 06:27–10:18 Simulated power validation (pre-registered T0–T7): logger had to move to its own process to meet the 20 Hz
  log gate (3a8cd5a); random "logger did not start" failures fixed (4144a3f); verdict: wheel-energy signal not validated
  (bf88127).
- 15:08 Research flow chart of the trajectory-outcome model, supervisor's inputs → outputs (a8525c2).
- 16:11 Planner drives: ResNet18 and DINOv3 maps avoid rough ground, ≈ −95 % vibration (aab7ea6).
- 16:17–18:43 Per-substep energy counters deployed and validated → FAIL (f423950, b089e17); sprint audit and evidence
  package (`results/20261006_sprint/`: FINAL_REPORT, COMPLETION_MATRIX, PRESENTATION, REPRODUCE); handoff (122c0a6).
- 18:45 Field results reproduced byte-for-byte from local raw releases (79ca05c).
- **18:51 Trajectory test pre-registered** (824ac22): test = 10 new held-out-layout drives (no held-out drive in
  training); pre-drive predictions from the planned path + drone cost map; ridge heads must beat nominal-time,
  constant and speed-only baselines (drive bootstrap); geometry tolerances: area ±10 %, closest obstacle ±0.75 m on
  ≥ 80 % of drives. Energy excluded (failed validation). The step-3 outcome-label columns (left uncommitted by the
  earlier session; 40 tests pass) committed with it.
- 18:51 30-drive capture set started (slopes 7, training layout 13, held-out layout 10; LiDAR on).
  Scoring script `scripts/trajectory_test.py` written; reference-path extraction checked on the 53 existing drives.

- 20:10 **Trajectory test scored** (pre-registered rule): image head beats constant and speed-only heads on Mz
  (0.148 vs 0.273 / 0.272), Momega and max tilt → PASS; time T and speed loss: CI touches 0 vs the speed-only head →
  not shown; geometry FAIL (area under-predicted 15–24 %; d_min 9/10 within 0.75 m). Mz pass fragile (one drive
  excluded → CI +0.005). 3/10 test drives stuck on the strips at 0.5–0.7 m/s. Amendment A1 (segment outside the
  survey → image-free head) added before any image-head error was seen. Secondary set (8 earlier drives): all 5 pass.

## Problems and solutions (this week)
| Problem | Cause | Solution | Evidence |
|---|---|---|---|
| Blur appeared to help (paper says it hurts) | 5-fold by patch leaks same-drive neighbours into training | Drive-grouped folds; effect vanishes | 3c55194 |
| Power-validation captures failed the 20 Hz log gate | Wheel-energy logger shared the capture loop | Logger in its own process | 3a8cd5a |
| Random "logger did not start" capture failures | Start-up race in the capture loggers | Fixed start handshake | 4144a3f |
| Validation render-wait deadlock (frame-rate test T7) | Wait loop never released | Fixed | 9c967e3 |
| Simulated energy not physical (slope mass ratio 0.19) | Chaos wheel torque/energy model (open: torque scale, governor pulses) | Not fixed — energy weight kept at zero | ENERGY_VERDICT.md |
| Scoring script would have matched no training drive | Label CSVs name drives `to_H_lane_01`, refs used folder names | `drive_key()` in trajectory_test.py, fixed before any result | trajectory_test WORKLOG |
| Image head NaN on one test drive | Last 1 m of a lane outside the drone survey | Amendment A1: image-free head for that segment | PREREGISTRATION.md A1 |
| Area predictor 15–24 % low | Partly scan spacing (0.35 vs 0.09 m); rest open (validation used every 2nd scan) | Open — diagnosis only, verdict unchanged | RESULTS.md |
| Test-plan time written wrongly (≈19:10 vs 18:51:33) | Typed estimate | Commit time is authoritative; correction logged, plan body unchanged | trajectory_test WORKLOG |

## Open items (for the "what is left" slide)
- Trajectory test: diagnose the area failure; add a stuck predictor; more held-out drives to tighten time/speed CIs.
- Re-record the model-demo video (first recording 0.8 s; recorder fixed).
- Energy: root cause of the failed physics tests; physics fix; fresh full validation.
- Real Jackal field session 3: gravel + second sites interleaved, drone video with cones, three speeds, robot geometry.
- Multiobjective planner: same-session shortest / vibration / multiobjective drives.
- Original exploration phases (frontier, resource monitor, return reserve) not started.

## Figures and files for slides
- Week-8 deck (previous week): `results/20261005_week08_presentation/`
- Sprint package: `results/20261006_sprint/` (PRESENTATION.md, COMPLETION_MATRIX.md)
- Planner drives: `results/20261006_planner_models/`
- Trajectory model flow chart: `results/20261006_trajectory_model_figure/`
- 19:15 Model demo prepared at the user's request ("open the model and test it in simulation"): `results/20261006_model_demo/run_demo.sh`
  drives the held-out track straight vs along the ResNet18 cost-map plan (40.8 m, smooth ground only) with screen video
  (`tools/record_sim_screen.sh`); queued to start automatically after the trajectory capture set.
- 19:15 Roadmap given to the user: Part A (finish the paper — field session 3 with drone, real drone pipeline, real Table I,
  real Mp, real planned drive, write-up); Part B (resource-aware robotics — trajectory model, resource monitor, energy
  model, frontier exploration, resource-aware planner with return reserve, degraded mode, Nav2 integration and the
  original phase gates).
- 19:28 RViz view of the demo map at the user's request: `results/20261006_model_demo/rviz_view.py` publishes the
  ResNet18 drone cost map (`results/20260930_costmap_heldout/seed0/resnet18/costmap.npz`), the planner's no-go cells,
  the straight (33.5 m) and planned (40.8 m) paths and start/goal to `/demo/*`; `rviz2 -d demo.rviz`. Files only, no
  simulator access. Note: the demo itself does not use ROS/Nav2 — the path comes from Dijkstra on the cost map and the
  simulated Husky follows its waypoints with pure pursuit through the AirSim API.
- 19:39 Trajectory capture set finished: 30/30 drives (slopes 7, training layout 13, held-out 10); 7 STUCK warnings
  (brief no-progress spells on slopes and three held-out drives) kept and flagged as pre-registered.
- 19:39 Model demo started (straight first), screen video `experiments/20261006_193947_model_demo_video/demo.webm`.
- 19:43 **Model demo result** (held-out track, ResNet18 cost map): both drives reached the goal, gates PASS. Straight
  33.2 m: measured vibration 18.40 Mz·m (rock 1.53, gravel 0.46 mean Mz); planned 39.2 m: 0.97 Mz·m → **−94.7 %**,
  same as the 8 planner drives earlier today (−95.4 %). `results/20261006_model_demo/analysis/DRIVES.md`. The model
  over-predicts the off-track ground (predicted 0.42 vs measured 0.03 mean Mz) and under-predicts coarse rock (1.00 vs 1.53).
- 19:43 Problem: demo video only 0.8 s (X BadMatch when the window changed during recording). Fix: recorder captures
  the screen rectangle and checks it is alive (`tools/record_sim_screen.sh`, KB `tooling.md`). Drone follower restarted.
- 20:30 Result figures for the slides: `results/20261006_week09_figures/` (copies in `~/Desktop/ali/week09_figures/`),
  regenerated by `make_figures.py`: fig1 model demo (cost map + driven tracks, vibration along the drive), fig2
  trajectory-test scores (image model vs each baseline, 95 % CI), fig3 vibration per held-out drive, fig4 geometry errors.
- 20:50 Detailed report for the supervisor: `docs/reports/Detailed_Report_Trajectory_Model_2026-10-06.{docx,pdf}`
  (11 pages; copies in `~/Desktop/ali/`): requested outputs vs results, test design, results with figures, demo,
  7-step plan status, energy, paper context, problems, next steps. Generator `docs/reports/build_detailed_report_2026-10-06.js` (npm docx).
- 21:30 Full research-paper draft (16 pages, 10 figures, 7 tables, 9 references) at the user's request, NOT committed
  (user: do not commit): `~/Desktop/ali/Research_Paper_2026-10-06/` (docx, pdf, generator build_paper.js). Covers the
  reproduction (Table I with three camera conditions, Fig. 3–5, blur/leak, Mp), held-out planner drives, energy
  validation, trajectory-outcome model and test, exploratory real Jackal labels, limitations, integrity statement.
- 22:10 **Area failure explained** (post-hoc; verdict stays FAIL): the label counted every LiDAR cell, 10–17 % of which
  lie outside the drone survey the predictor uses; on the survey region, predictions are within 8 % on all 8 completed
  drives (2 stalled drives miss). KB `evaluation.md`; commit 2970157.
- 22:32 **Step 6 pre-registered** (744e797): driven test of the multi-objective planner's trade-off curve — 4 sweep
  paths (fast 33.5 m, balanced 38.5 m, vibration_safe 40.8 m, vibration_close 42.4 m) × 3 rounds on the held-out layout;
  planner + sweep committed with it. Not driven yet: the simulator had been closed; waiting for the user.
- 22:40 Field session 3 plan: `docs/plans/FIELD_SESSION3_PLAN_2026-10-06.md` (drone + cones, 2 sites per surface
  interleaved, 3 speeds, idle, slope, obstacle, human-driven straight vs planned, robot geometry).
- 23:00–00:15 **Parallel agents (user request "make multiple agents")**: energy root cause (606c9a8: Chaos suspension
  slope blending carries the climb; wheels see ≈ v/4.47 of it), area-label option + stall analysis (27f708b), robot
  inventory (Husky 500 kg in sim ≈ 10× real; Jackal asset exists, never driven; no Warthog), battery model with
  Jackal fit (fcd9286: R_int 0.0706 Ω, idle 61.3 W; drive efficiency not identifiable).
- 23:15 Step 6 run 1 (98debae): controller with look-ahead 1.5 m left the planned paths → H1, H3 fail; H2 pass.
- 00:14 **Step 6 run 2** (look-ahead 3 m, amendment A2): vibration pass (−79 … −94 %), clearance pass (1.64 vs
  2.77 m), time FAIL (shortest path through rock is the slowest; planner assumes speed ratio 1).
- 2026-10-08 **Session 3 drone video in hand** (DJI Mini 5 Pro, 17 min 4K, nadir/oblique, robot visible in every
  downward frame; asphalt, sidewalk, grass, gravel). Per-frame GPS/attitude telemetry decoded from the MP4; file clock
  off by ≈ −400 s vs robot (to be aligned from the video). Plan for matched drone patches + readings:
  `docs/plans/S3_DRONE_PATCH_DATASET_PLAN_2026-10-08.md`. Video → `experiments/20261007_jackal_outdoor_s3/drone/`.
- 2026-10-09 **First REAL drone-patch training** (768 patches, 29 spatial blocks, preregistered): Mz — all models beat
  the constant, none beats surface type; Mω — ResNet18 beats constant AND surface oracle (−0.0071 [−0.0112, −0.0026]);
  no DINO advantage. One day/area/speed; surfaces eyeballed. `results/20261008_jackal_s3_drone_patches/RESULTS.md` (fb959ad).
- 2026-10-09 **Second drone video (R2 grass field) added → 982 real patches.** All models beat the constant, none beats
  surface type (the R1-only ResNet18 Mω advantage did not replicate). New-site test (train R1 → test R2 grass): Mz
  fails; Mω ResNet18 passes only via level (Spearman 0.12). No DINO advantage. RESULTS.md Addendum A.
- 2026-10-10 **Full verification + v3 + deployment prep** (user: no new session). Every frame (50 877; robot vs odometry
  median ~2 cm), reading (3 286; no gaps, 137 driving artefacts) and patch (982 by eye) checked. v3 = 952 patches:
  models beat constant, still not surface type. Drone maps + cost maps + routes prepared (R1 least-cost −14 % predicted
  vibration); GNSS/odometry disagree by metres → no global waypoints. Supervised route test is the next gate.
- 2026-10-13 **Project direction: back to resource-aware exploration** (decision D-017). The supervisor's
  input/output list (aerial view + reference trajectory → time, energy, discovered area, traversability, risk) becomes
  the per-frontier predictor of a classical explorer with a hard risk gate and a return-energy reserve. The paper/DINO
  work is the aerial-prior component. Plan R0–R7 with staged baselines B0–B4: `docs/plans/PROJECT_PLAN.md`. Next: the
  resource monitor and the discovered-area map in HERCULES. Documentation only; no experiment was run.
