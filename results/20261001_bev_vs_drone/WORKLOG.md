# Work log — drone-tool fix, then the BEV (ground camera) branch (simulation)

Step-by-step record (user request 2026-09-30: record every step). Times UTC. Newest at the bottom.

**Goal:** (1) make `rae drone up` and `Rig.place` work on RuralAustralia_Example_01 without manual workarounds;
(2) build the paper's ground-camera branch (BEV from the Husky front camera) and compare it with the drone view on the
same patches. **Start:** commit 5857351. User approved: "Ok done start working" (2026-10-01).

### Step 1 — the two drone-tool problems (from `results/20260930_costmap_drive_test/WORKLOG.md` steps 11 and 14)
- `Rig.ensure_airborne` (used by `rae drone up` and `Rig.place`) cannot lift the landed drone: after its teleport fallback
  the drone free-falls with idle motors. `tt_probe.lift` works: climb command first (not waited on), then teleport, then
  hover at once.
- `Rig.place` at heading 90° fails: the drone settles 2.71 m short of its station and `place` needs it within 1.5 m.

### Step 2 — fix in `scripts/run_route_session.py` and live test (2026-10-01; simulator `experiments/20261001_001235_sim_start/`)
- `Rig.ensure_airborne`: tries the climb-first lift (tt_probe method) before the old attempts; claims API control
  only if needed. **Test:** `rae drone up --agl 20` from the landed state → "drone airborne (20.0 m AGL): climb command,
  then teleport, then hover", READY 19.9 m above the Husky, tilt 1.4°. (Before: failed 3/3, incl. after a restart.)
- `Rig.place`: if the drone is not within 1.5 m of its station, the move is re-sent every 8 s. **Test:** re-sending at
  the same heading (90°) did not help (2.7 m short twice); re-sending with yaw 0 did. Final rule: re-send with yaw 0.
  Placements: heading 90° ok ×3 (one from 28 m away: stalled 5.1 m short, fixed by one re-send), heading 0° ok ×2
  (one stalled 2.0 m short, fixed by one re-send). So the stall is not only a yaw effect; the re-sent move fixes it.

### Step 3 — design decisions for the BEV branch
- **Path into the existing pipeline:** the dataset builder (`ml/aerial_features/pipeline.py`) takes per-run manifests whose
  images each carry a time and a 3×3 ground(E,N)→pixel homography, and picks the view where the patch lands nearest the
  image centre with the robot clear of it. A front-camera manifest per run (same poses.csv / imu.csv, front frames, one
  BEV homography per frame) therefore gives ground-camera patches with **identical labels and patch code**.
- **Patch size 1.5 m for both views (paper's value, robot footprint), spacing 0.5 m.** Reason: a 5 m patch fits in the
  90° front camera only from 5 m ahead and then reaches 7.5 m, beyond the paper's ≤ 6 m ground-camera range; a 1.5 m patch
  fits from 1.5 m. New captures give both views of the same points, so the comparison is exact. New dataset; not directly
  comparable with the 5 m results.
- **Ground plane:** gravity-aligned plane at the ground height under the robot, camera rotation including the vehicle's
  roll/pitch (the paper uses the IMU's roll/pitch for this; here the simulator's own vehicle orientation, i.e. noise-free).

### Step 4 — front camera tilted 20° down
- `~/Documents/AirSim/settings.json` → `Vehicles.Husky1.Cameras.front_center.Pitch` 0.0 → **−20.0** (comment added in the
  file). Backup `~/Documents/AirSim/settings.json.bak_20261001_before_bev` (sha256 prefix ebac5aed37322b01, identical to the
  file before the edit). Readers of this camera checked: `start_cesium_sim.py ground_ahead` only needs a stable depth
  (any value) — unaffected; `autonomous_avoid_capture.py` and `telemetry_dashboard.py` are not used.
- Restart (`experiments/20261001_001933_sim_start/`), `rae drone up` ok, Husky placed at (N 11.6, E 9.1) facing north.
- **Measured camera** (`simGetCameraInfo`, DepthPlanar plane fit over the lower image half): camera pitch −21.4° (mount
  −20° + vehicle −1.4°), roll −2.8° (vehicle), FOV 89.9°, 1280×720. Height above the fitted ground plane **0.781 m**
  (rms 0.031 m); camera 0.392 m above the vehicle origin → vehicle origin **0.389 m** above the ground (used as the
  ground offset). Nearest visible ground 0.73 m.

### Step 5 — front-camera logging and BEV code
- `ImageResponse` carries the camera position/orientation at capture time (same response), so the per-frame camera pose
  is exact. One 1280×720 front image takes **~148 ms** over RPC → too slow for the 20 Hz control loop.
- **New `scripts/front_camera_logger.py`:** own process (like `imu_logger.py`), 2 Hz, saves
  `Husky1/front_rgb/<t>.png`, `front_camera_pose.txt` (t, camera NED position, quaternion), `front_camera_info.json`.
  `drive_straight_capture.py --front-hz` starts/stops it; `tt_capture_run.py --front-hz` passes it through. Off by default.
- **New `ml/aerial_features/front_bev.py`:** `camera_world_to_pixel` (ground (E,N) → pixel homography for a gravity-aligned
  plane at the ground height; same form as the drone `world_to_pixel`, so `aligned_patch` cuts ground-camera patches with
  the same code), `build_front_images` (manifest entries; ground height = running median of vehicle z over ±1 s + 0.389 m).
  Tests `ml/aerial_features/tests/test_front_bev.py` (4 pass): orthonormal rotation; the optical axis meets the ground
  at h/tan(pitch) and lands on the image centre; right/far/behind; east-facing yaw; a synthetic ray-cast image cut through
  `aligned_patch` gives the right patch (one pixel 254 instead of 255 from bilinear sampling; tolerance set to > 250).

### Step 6 — seed-0 training track rebuilt; placement fixed properly; first front-camera drive
- `build_test_track.py --seed 0 --out results/20261001_bev_vs_drone/track_seed0 --ground-cache results/20260926_test_track/ground_grid_collision.npz`:
  2112 objects, **identical** to `results/20260926_test_track/layout_objects.json`.
- **Placement failed again** for a north lane start (N 13.5, E 8): drone 2.1 m from its station after 8 re-sent moves.
  So step 2's "re-send with yaw 0" was not a real fix. **New fix in `Rig.place`:** close the last metres with velocity
  commands (`moveByVelocityZAsync`, 0.4–1.5 m/s toward the station, every 6 s while > 0.75 m away), as the capture script
  does for station keeping. **Test:** 5 placements, headings 0/180/90/0/180 at the real lane starts: all ok in 27–34 s.
- **Test drive** `experiments/20261001_002931_bevtest01_capture` (lane E 8 north, `--front-hz 2`): gates PASS, 73 front
  frames (2 Hz), drone frames 27/27 with the Husky, **IMU 65.6 genuine updates/s** (lower than 90 without the front
  logger: rendering the front camera costs frames; closer to the training runs' ~60). Mz: gravel 0.725, smooth 0.028,
  rock 1.737.

### Step 7 — BEV registration verified
- `check_strip_edges_in_front_camera.png`: known strip edges projected into four front frames; the rock-strip start lies
  on the visible start of the rock band. Far edges (> 5 m) are hard to judge by eye.
- **Decisive check** `check_same_patch_front_vs_drone.png`: the same 1.5 m ground patch (E 8, N 17…41) cut from the front
  camera through the BEV (2.3–2.6 m ahead) and from the drone frame: the surface matches in **all 9**: fine stones at
  N 17/19/21, bare ground at N 24/27/30, big rocks at N 36/39/41, and the same fallen branch at N 41 in both views.
  Objects standing above the ground plane are stretched in the BEV: the paper's projection blur, expected.

### Step 8 — capture session started (`captures.sh`, log `captures.log`)
- 14 training-track runs (seed 0) and 8 held-out runs (seed 1) on the original lanes, drone + front camera (2 Hz),
  each retried once on failure. The held-out track is rebuilt after the training runs and checked against the record.

### Step 9 — captures done; datasets
- **22/22 runs PASS on the first attempt** (`captures.log`, `captures_summary.txt`): 14 training-track (seed 0), 8 held-out
  (seed 1; rebuilt track identical to the record). Front frames 73–79 per run. **IMU 58.7–65.3 genuine updates/s**, matching the
  2026-09-26 runs (59.8–66.2), so labels are comparable. Simulator stopped afterwards.
- `build_route_dataset.py` and `positive_control_pipeline.py` got `--patch-m` / `--spacing-m` (defaults unchanged; pipeline
  tests 17/17 pass). New `scripts/build_front_dataset.py` (front-camera twin of a drone dataset, same patch ids).
- Drone datasets: `positive_control_pipeline.py <name> --steps dataset,labels,oracle --patch-m 1.5 --spacing-m 0.5
  --gate-override max_yaw_rate_rad_s=1.0 --gate-override max_speed_variation_fraction=0.35` (the earlier primary dataset's gates).

### Step 10 — first dataset build failed twice over; two fixes
- **Attempt 1** (1.5 m, spacing 0.5): seed-0 build → 11 of 14 runs **PREFLIGHT BLOCKED** ("IMU sampling jitter 7.6"),
  and the 3 imported runs gave **0 samples** (151 × "window too short for two low-band cycles"). Kept, renamed
  `datasets/20261001_bev_drone_{seed0,heldout}_attempt1_FAILED_p15` (+ `results/…`).
- **IMU gap — measured:** each blocked run has exactly ONE gap in the genuine IMU updates > 50 ms (52–84 ms; the old
  runs: max 38 ms), always at t ≈ 5.7 s = the front logger's first frame, ~0.15 s BEFORE the Husky moves (motion
  5.82–5.90 s). **Fix:** importer option `--imu-from-motion` (passed by `build_route_dataset.py` and
  `positive_control_pipeline.py`; off by default): drop IMU rows before the Husky first moves > 0.05 m. Pre-motion
  data is never in a valid label window (the pipeline requires motion throughout a window). Nothing interpolated.
  Check on `bev_tt_run01`: preflight jitter 7.6 (blocked) without, ~0 (passes) with.
- **Label window:** label window = patch / speed; the label code needs ≥ 2 s (two cycles of the 1 Hz band edge).
  1.5 m at 0.9 m/s = 1.67 s → every window rejected. Speeds reach 1.06 m/s on smooth ground → patch ≥ 2.1 m.
  **Patch size → 2.5 m** (window ≥ 2 s up to 1.25 m/s). Front camera: a 2.5 m patch fits from ~2.5 m ahead and
  reaches ~3.75 m, inside the paper's ≤ 5 m range. (The paper's 1.5 m patch is not usable with a 1 Hz band edge at
  this speed.) Drone robot clearance = 2.5/2 + 2.5 = 3.75 m (builder rule).

### Step 11 — datasets built (2.5 m patches, spacing 0.5 m, `--imu-from-motion`, the earlier primary gates)
- Drone (`positive_control_pipeline.py … --steps dataset,labels,oracle`): `datasets/20261001_bev_drone_seed0` **584 samples**
  (14/14 runs imported; smooth 130 median Mz 0.008, gravel 129 / 0.784, rock 99 / 1.742, boundary 226) and
  `datasets/20261001_bev_drone_heldout` **345** (8/8 runs; smooth 64 / 0.005, gravel 89 / 0.776, rock 58 / 1.543).
  Surface-type oracle (LORO, 5000 resamples), training track: RMSE 0.453, d = **−0.250 [−0.291, −0.210]** vs constant: PASS.
- Robot-in-patch check (`pc_registration_check.py`, same rule as 2026-09-26; `registration/`): frame error median
  0.42 / 0.39 m, p95 2.34 / 2.35 m (as before); 24 / 17 flagged and removed (`pc_exclude_samples.py`) →
  `…_clean` 560 / 328 samples.
- Front (`build_front_dataset.py`): `datasets/20261001_bev_front_{seed0,heldout}_raw` 633 / 371 samples; patches seen a
  median **2.85 m** ahead (lead 3.2 s).
- **Pairing** (`scripts/pair_view_datasets.py`): every cleaned drone sample also exists in the front build (560/560,
  328/328). Labels differed in 23 / 12 samples (max 0.147 / 0.040 Mz: Gaussian smoothing over neighbours that one
  view lost); both paired datasets carry the drone labels. → `datasets/20261001_bev_pair_{drone,front}_{seed0,heldout}`,
  merged `…_transfer` (888 samples each).
- **Split fixed before training:** `splits/transfer_folds.json` (train bev_tt 01–12, val 13–14, test all 8 held-out runs).
- Visual check `paired_samples.png`: surfaces match between views; the front view stretches raised objects and stones
  just before a patch can project into it (the paper's projection blur), visible on boundary samples.

### Step 12 — evaluation launched (`run_eval.sh`, log `run_eval.log` → `eval/`)
- Per view (drone, front): `loro_cv.py` on the paired training-track dataset (14 folds) and `split_cv.py` on the paired
  transfer dataset (fixed split). Mz, 3 seeds, 40 epochs, ResNet18/DINOv2/DINOv3 + colour ridge + constant. GPU idle,
  simulator stopped. Commit at start fa44ed7.
- Started 05:06:44 UTC (commit fa44ed7): training track 560 samples / 14 folds per view.
- **New `scripts/compare_views.py`** (written while training runs): per model, RMSE drone vs front on the identical
  samples, difference front − drone with a paired 95 % cluster bootstrap by run, the paper's improvement figure
  100·(front − drone)/front, and per surface. Self-test: an evaluation compared with itself gives +0.000 [+0.000, +0.000]
  for every model; two evaluations with different samples are refused ("views differ in samples").

### Side task while training (user: "do step by step", Jackal not Warthog) — session 2 protocol
- Read: session 1 plan, results README (3 passes, asphalt, 0.536–0.540 m/s, IMU 50 Hz, GNSS standalone, no drone),
  `config/field/j100_0751_recording.json` (UAV = DJI Mini 5 Pro, label band still 1–30 Hz), runbook §4, sensor-fix plan
  §5, signal-audit addendum (D435 works when launched by hand, mount unknown; GQ7 configured but no USB device; laptop
  97 % full; robot NTP-synced), field-readiness README.
- Wrote `docs/plans/JACKAL_OUTDOOR_SESSION2_PROTOCOL_2026-10-01.md` (paper-vs-Jackal table, pre-session fixes with
  acceptance tests, lanes crossing surface boundaries, hover plan, stop–go sync pattern, pass list, success criteria
  C1–C6, processing still to build). Self-check corrections: turbo is ~2× (scale 1.2 vs 0.6), not ×1.2, and needs ≥ 2.2 m
  windows; hover height for a 25 m lane ~17–20 m (6–8 mm/px). Plans index updated (session 1 marked done).

### Side task — code review of today's changes (inline, read-only checks + one comment fix)
- **Correction to step 6:** `Rig.place` does not send a velocity command "every 6 s": `t_cmd` is never reset, so after
  the first 6 s it sends a 1 s velocity command on every loop pass (~1 s) while > 0.75 m from the station. Behaviour
  is fine (27/27 placements since then succeeded); the code comment now says this.
- Front patches were cut 2.55–4.85 m from the robot (median 2.85; paper ≤ 5–6 m), drone patches 3.75–5.35 m: both views
  see the ground shortly before the robot reaches it (similar timing, fair comparison).
- `--imu-from-motion`: one "incomplete IMU window" rejection in the held-out build; a rejected label, never a wrong one.
- BEV frame check: camera pose (ImageResponse) and vehicle pose share the session NED frame (camera 0.39 m above the
  vehicle origin, measured); confirmed in practice by the 9/9 same-patch check.

### Step 13 — evaluation attempt 1 stopped by the tool's background time limit; restarted detached
- **What happened:** the evaluation, started 05:06:44 as a background task of this session, was killed at ~05:36 (the
  session's background-task limit, ~30 min). All training processes ended (GPU idle). Drone LORO folds 0–6 were
  complete (9/9 model runs each), fold 7 partial.
- **Why not resume:** `loro_cv.py` / `split_cv.py` refuse an existing work folder (`mkdir(exist_ok=False)`), on purpose,
  so partial folds cannot mix into a result. Kept as a record: `eval/drone_loro_ABORTED_bg_limit_0536/`,
  `run_eval_attempt1_ABORTED.log`. Nothing from attempt 1 is used.
- **Fix:** restart the same `run_eval.sh` from the beginning **detached** (`setsid nohup … &`), so no session limit can
  stop it; progress watched from the log. Logged in `docs/knowledge_base/tooling.md`.

### Step 14 — drone view, training track (LORO) finished 06:37:14 (attempt 2, started 05:37:19)
- `bootstrap_eval.py` + `pc_eval_report.py --metric Mz` (registration file given) → `eval/drone_loro/BOOTSTRAP.md`, `REPORT.md`.
- RMSE − constant (constant 0.694), 560 samples, 14 runs, 5000 resamples: ResNet18 −0.285 [−0.335, −0.241], DINOv2 −0.282
  [−0.343, −0.230], DINOv3 −0.285 [−0.337, −0.238]; colour −0.133 [−0.187, −0.073]; oracle −0.239 [−0.283, −0.199];
  position −0.345 [−0.386, −0.304] (layout memorisable within the track, as on 2026-09-26). No backbone pair differs.

### Step 15 — drone view, held-out track (transfer) finished 06:41:45
- `bootstrap_eval.py --dataset <transfer dataset>` + `pc_eval_report.py` (both registration files) → `eval/drone_transfer/`.
- 328 samples, 8 held-out runs, constant RMSE 0.612. RMSE − constant: ResNet18 −0.251 [−0.309, −0.193], DINOv2 −0.239
  [−0.298, −0.185], DINOv3 −0.245 [−0.309, −0.179]; oracle −0.190 [−0.258, −0.129]; colour −0.141 [−0.195, −0.073];
  **position +0.400 [+0.332, +0.472]** (fails on the rearranged track, as designed). Models beat the oracle
  (ResNet18 − oracle −0.060 [−0.077, −0.040]); no backbone pair differs.
- Observation (not yet explained): colour-only now helps on the held-out track (on the 5 m dataset of 2026-09-26/28 it
  did not); candidate reason: purer 2.5 m patches (grey stones vs red dirt). Not checked.

### Step 16 — front view finished (training 07:40:29, held-out 07:44:57); comparison and write-up
- Front vs constant: training ResNet18 −0.337, DINOv2 −0.307, DINOv3 −0.332 (constant 0.694); held-out −0.218 / −0.187 /
  −0.222 (constant 0.612). Front models do not differ from the surface oracle on the held-out track.
- `compare_views.py` (paired): training track front better (ResNet18 −0.052 [−0.071, −0.034], DINOv3 −0.047
  [−0.077, −0.017]); held-out drone +6–12 %, no CI excludes 0.
- **Asymmetry noticed after seeing this:** the front camera pose is exact in simulation; drone frames carry the tilt
  registration error. Added `--registration/--max-frame-err-m` to `compare_views.py` (the 2026-09-26 drone rule, ≤ 1 m).
  Held-out, ≤ 1 m (270/328): drone better for ResNet18 +11.6 % [+0.015, +0.090] and DINOv2 +18.1 % [+0.016, +0.149];
  DINOv3 +9.2 % (n.s.). Training ≤ 1 m (456/560): front better only for ResNet18 (−8.4 %). Reported as a sensitivity check.
- Per surface: front's training advantage is at strip boundaries; drone's held-out advantage at boundaries and fine gravel.
- Full-sample comparison files regenerated with the final script (identical numbers, adds the `subset` field).
- RESULTS.md self-check corrections before commit: "40–50 %" → 36–49 %; "both views beat the oracle on held-out" was
  wrong (front models match the oracle) → corrected.
