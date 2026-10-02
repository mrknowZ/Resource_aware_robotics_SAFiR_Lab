# Work log — replication at a second location (Location B) on RA01 (2026-10-02)

**Why (user, 2026-10-02):** every simulated test so far used one place: the Region A test track (strips N 15–43,
E 2–14, beside the road and fence). Seed 0 and seed 1 were the same three positions with the surfaces permuted.
A result that holds only there could be an artefact of that ground, slope, lighting or background. Repeat the main
results at a different location before calling them good. Simulation only; nothing here is evidence about real terrain.

**Results to replicate (fixed before driving):**
- **R1 map:** the checkpoints trained ONLY on the seed-0 Region A runs (`results/20260926_positive_control_eval/
  T_transfer_seed0_to_heldout/fold_0_seed0_to_heldout/{resnet18,dinov2,dinov3}_s{0,1,2}_tr/best.pt`, not retrained)
  rank the three strips correctly (smooth < fine gravel < coarse rock) from 20 m nadir frames of Location B, and the
  map error vs the measured strip Mz beats the constant. At Region A: 9/9 correct order, RMSE 0.19–0.27 vs 0.55.
- **R2 drive test:** the planned path (cost map + depth-survey obstacle layer, 2.5 m margin) gives much less measured
  vibration than the straight line through the strips. At Region A: 1.22 vs 24.07 Mz × m (−95 %), 3 drives each.
- **R3 vehicle (supporting):** the speed of the Husky at throttle 0.02 vs 0.55 on smooth ground (Region A: 0.82 vs 0.86).

**Location B design:** same three strip fills and object parameters as Region A (`build_test_track.py` SURFACE_FILLS),
a NEW order S→N (smooth, coarse_rock, fine_gravel: neither seed 0 nor seed 1) and a new seed (2), placed on open
ground east of Region A (candidate E ≈ 78–90, N ≈ 22–50 from `experiments/20260926_tt_survey/NEF_120m.png`),
confirmed by a fresh drone survey (open ground, no trees/fence within 3 m, slope reported) before building.
**Pass criteria:** R1 order correct in ≥ 8/9 checkpoints and RMSE < constant in ≥ 8/9; R2 planned < 50 % of straight
in every pair; all capture gates PASS. Any failure is reported as the finding.

## Step 1 — 2026-10-02 ≈ 04:45–04:55 UTC: new start script for Rural Australia (user request)
- **Problem:** the user starts the simulation with `scripts/run_uav_husky_simulation.sh` (bash history: modes `ros`,
  `teleop`), which opens the UE 5.2 editor on the **Cesium** city map and copies an old template over
  `~/Documents/AirSim/settings.json`. The user asked for a separate script for the Australian area.
- **New:** `scripts/run_australia_simulation.sh` (modes in its header). Uses `rae sim australia`, `rae drone up`,
  `drone_follow.py`, `rae rviz`; never changes `settings.json` (only checks Husky1 + Drone1 exist); exact-PID stops.
- **Bridge test (for the `bridge`/`teleop` modes):** follower and RViz stopped first; `hercules_multi_robot.launch.py
  husky_api_control:=true` started headless: `/cmd_vel` 0.4 m/s for 4 s moved the Husky 4.6 m (works); odometry and
  LiDAR ≈ 1.6 Hz; camera topics empty (knowledge base `simulator.md`). Stopped by SIGINT, nothing left.
- **Verification (live, before committing):** `stop` → simulator stopped in 3 s; `all` → READY
  (`experiments/20261002_005123_sim_start/`), drone lifted, check PASS (Husky at rest, drone 9.9 m above), follower PID
  3647179, RViz PIDs 3647343–3647403, final check PASS (drone 10.0 m), rc 0 (`log/australia_script_test_*.log`).
  `drivecheck` → Husky drove 3.18 m (N 0.01 → 3.19), at rest after, drone back at 10.1 m: PASS.
  `check` / `status` / `--help` run. Two bugs found while testing and fixed before the commit: wrong JSON field names in
  the check (`sim.husky`, `height_above_husky_m`), and the status line.
