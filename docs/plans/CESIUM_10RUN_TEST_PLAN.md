# Cesium 10-run test plan

**Created:** 2026-09-24 · **Map:** `/Game/CityMapCalibrated` (Cesium) ·
**Simulator:** HERCULES, UE 5.2.1 + Cosys-AirSim · **Vehicles:** CPHusky + SimpleFlight

## Goal

Collect **10 independent runs** in the Cesium simulation, build one dataset from
them, and **test** it with leave-one-run-out cross-validation: constant
predictor, colour ridge, ResNet18, DINOv2, DINOv3.

## What this test can and cannot show

* It **does** show whether the full chain works end to end on fresh captures:
  capture → import → labels → patches → training → held-out evaluation.
* It **probably will not** show that the models predict roughness. The last
  Cesium dataset scored pooled ρ = +0.012, and a single mean colour did as well
  as the whole patch (`results/20260921_imagery_ceiling/`). If this run gives a
  null result again, **that is the finding**, and it is reported as one.
* Synthetic-Husky results are not Jackal field results (AGENTS.md).

---

## Phase 0 — Environment gate (BLOCKER, must pass before any run)

**Why.** The 30 s test on 2026-09-24
(`experiments/20260923_210105_cesium_glide_test_capture`) failed in a way that
would corrupt every label:

| Check | Measured |
|---|---|
| Speed the car reported | 0.85–0.91 m/s |
| Ground speed from logged positions | **0.33 m/s** |
| Where the Husky really ended up | ~20 m out, **12 m past the last logged position** |
| Duplicate position readings | 43% |
| Drone under per-tick follower | 35–45° orbit (fixed with glide mode, p95 7.8°) |

The position readings lagged the real vehicle and caught up after the run. A
label paired with a lagging position is paired with the wrong ground, the same
defect class as the 3 m misregistration (A1 in
`docs/status/PROBLEM_SOLUTION_LOG.md`).

**Suspected cause (unverified):** the scene now has three Cesium tilesets
(`_0`, `_1`, `_3`) and UE runs at 660% CPU. Earlier valid Cesium captures used one.
Physics itself steps normally (3 ms, ~250 updates/s), so it is not a low frame rate.

**Steps**

1. Back up `Content/CityMapCalibrated.umap`.
2. Keep only `Cesium3DTileset_0`. **Done 2026-09-24:** the two extra tilesets
   had never been saved; the level on disk already has only `_0`
   (Google Photorealistic 3D Tiles, ion asset 2275207). The unsaved additions
   were lost when the editor was closed.
3. **Launch through the editor, not `-game`.** Open the editor on
   `CityMapCalibrated`, wait until the ground tiles are visible in the viewport,
   then press Play. Tried and rejected: `-game` + pausing physics until ground
   loads (`scripts/hold_until_cesium_ground.py`). Cesium streams **no tiles
   while the game is paused**: after 240 s the front camera showed only sky and
   an empty void, and nadir depth read 65504 (no hit) everywhere.
4. User places the Husky. Run one **30 s test** in glide mode:
   ```bash
   herculesvenv/bin/python -u scripts/drive_straight_capture.py --duration 30 \
     --target-speed 0.9 --image-hz 2 --hover-agl 10 --lead 4 \
     --drone-update-s 2.0 --drone-vmax 2.0 --tag gate_test
   ```

**Pass criteria (all required):**

| Gate | Threshold |
|---|---|
| Logged ground speed vs reported speed | within **10%** |
| Position change in the 10 s after the run stops | **< 0.5 m** |
| `simGetVehiclePose` vs `kinematics_estimated` | **< 0.05 m** throughout |
| Drone tilt | p95 **≤ 10°** |
| Husky inside nadir footprint | **≥ 90%** of frames |
| IMU | ~333 Hz, jitter < 2%, 0 dropped |

**If it fails:** stop. Do not collect runs. Diagnose (next suspects: Cesium
collision mesh vs wheel physics, sim real-time factor 0.77). Report the failure.

---

### Phase 0 findings (2026-09-24)

* **Root cause of the speed/position mismatch: editor background throttling.**
  With the editor window unfocused, PIE ran at **3.5 frames/s** (19,000 RPC
  polls/s saw only 3.5 distinct Husky poses/s; UE's own log frame counter
  agrees) and physics at **29% of real time**. The project set
  `bThrottleCPUWhenNotForeground=False` under
  `[/Script/UnrealEd.EditorPerProjectUserSettings]`, but in UE 5.2 the flag
  belongs to `UEditorPerformanceSettings` (config=EditorSettings), so it was
  ignored. Fixed in `~/.config/Epic/UnrealEngine/5.2/Saved/Config/LinuxEditor/EditorSettings.ini`
  and `Blocks/Config/DefaultEditorSettings.ini` under
  `[/Script/UnrealEd.EditorPerformanceSettings]` (takes effect on editor
  restart; live via Editor Preferences → General → Performance →
  "Use Less CPU when in Background").
* The telemetry dashboard's IMU loop pinned one UE thread at 100% CPU. Do not
  run it during captures.
* The **median strip is a berm the Husky can high-centre on** (stuck at roll
  15°, pitch 12°, wheels at 500 rpm) although depth shows it < 0.4 m. Routes
  along it are excluded; crossings are allowed only with stuck detection.
* The `SteppableClock` hypothesis is **not needed** to explain the data and
  was not applied.

### Routes (planned from a 60 m nadir capture + depth; `scripts/plan_routes_from_topview.py`)

NED metres, Husky frame. All ≥ 2.4 m from obstacles; drone line ≥ 9 m from
anything taller than 8 m.

| Run | Start → end | Length | Surface |
|---|---|---|---|
| R01 | (0,3) → (16,19) | 22.6 | gravel yard |
| R03 | (14,−9) → (30,7) | 22.6 | gravel yard |
| R04 | (10,9) → (23,−4) | 18.4 | gravel → strip crossing → gravel |
| R05 | (19,17) → (33,3) | 19.8 | gravel → strip crossing → gravel |
| R07 | (33,4) → (42,18) | 16.6 | gravel yard, north |
| R08 | (4,10) → (−4,22) | 14.4 | gravel → vegetated SE margin |
| R09 | (3,−2) → (−6,−12) | 13.5 | gravel, toward the road |
| R11 | (20,25) → (34,21) | 14.6 | gravel yard, east |
| R12 | (−4,3) → (−14,−7) | 14.1 | gravel road SW |
| R14 | (−2,13) → (4,25) | 13.4 | gravel → vegetated margin |

Colour classes are heuristics; olive grass is lumped with dirt.

## Phase 1 — Run layout (10 runs)

**Independence matters.** Runs over the same ground put the held-out run's
terrain into the training set, which makes LORO scores optimistic. So:

* **5 sites × 2 runs** (out-and-back on opposite headings), each site on
  **different ground**, at least 30 m apart.
* Pick sites across **visibly different surfaces** (road, grass, dirt, gravel)
  so the label has something to vary with.
* Each site gets its own `site_id`, which also enables a stricter site-holdout
  test later.
* **The user places the Husky at every site.** No run starts until the user
  says it is positioned.
* Check the path ahead with the front camera before each run; the driver has
  no obstacle avoidance.

## Phase 2 — Per-run protocol

| Setting | Value | Why |
|---|---|---|
| Duration | 60 s | ~50 m of driving; long enough for several label windows |
| Target speed | 0.9 m/s | inside the 0.3–1.5 m/s label gate |
| Drone | glide, update 2.0 s, max 2.0 m/s | per-tick loop orbited at 35–45° |
| AGL / lead | 10 m / 4 m | DJI practical ceiling; robot clear of the patch |
| Images | 2 Hz | lead-time frame selection needs candidates |
| Reverse | only if the path ahead is not clear for 50 m | |

**After every run**, check before starting the next (script:
`scripts/run_corridor_session.py` implements most of these):

* driver exit 0, `metadata.json` present
* Husky in frame ≥ 90%, drone tilt p95 ≤ 10°
* logged ground speed within 10% of reported
* IMU rows present, 333 Hz

A run that fails is **kept, labelled as failed, and repeated**; never deleted,
never edited.

**After each run:** restart the drone follower (standing rule).

**Do not press "Refresh Map" on the dashboard during a run.** It teleports the
drone to 150 m and back.

## Phase 3 — Import and dataset build

1. Preflight every capture, then import with the capture-time settings and the
   capture's own `clock_reference.txt`:
   ```bash
   python3 scripts/import_scripted_capture.py CAPTURE STAGE IMPORT \
     --run-id RUN --site-id SITE --split train --max-pose-gap-s 0.3 \
     --label-band-hz 1 30 --capture-settings SETTINGS \
     --clock-reference CAPTURE/clock_reference.txt
   ```
2. Where IMU has dropped ticks, split into clean segments
   (`scripts/split_capture_clean_segments.py`); segments share their run's `site_id`.
3. Build the dataset (`ml/aerial_features/pipeline.py CONFIG OUTPUT`) with the
   2026-09-21 corrected config, changing only the patch size:

| Key | Value | Note |
|---|---|---|
| `patch_size_m` | **5.0** | user's choice for 10 m AGL (was 2.0) |
| `image_pixels` | 64 | unchanged, for comparability |
| `min_image_lead_s` / `max_image_lead_s` | 2.0 / 12.0 | lead-time frame selection |
| `min_robot_clearance_m` | 3.5 | measured, not geometric |
| `domain` | `synthetic` | never `real` |
| all other gates | as `results/20260921_dataset_rebuild_corrected/build_config.json` | |

**Dataset acceptance, checked before any training:**

* ≥ 10 samples per run; report per-run counts
* label variance well above zero (a zero-variance target is the 2026-09-17
  fabrication signature)
* Mz vs speed correlation near zero
* no duplicate runs: median position difference between runs > 1 m
* robot-in-patch count = 0 on a visual spot check

## Phase 4 — Test (evaluation)

```bash
python3 scripts/loro_cv.py DATASET/dataset.json results/<date>_cesium_10run/eval \
  --metric Mz --epochs 40 --seeds 0 1 2 --ridge --resnet-weights VERIFIED_WEIGHTS
```

* Models: constant, colour ridge, ResNet18, DINOv2, DINOv3.
* Headline: **pooled out-of-fold Spearman ρ** with bootstrap 95% CI, plus
  RMSE vs constant and the per-fold spread.
* A fresh output directory; never run two CV jobs on one tree (C2).

**What counts as a positive result:** pooled ρ CI excludes zero **and** RMSE
beats the constant **and** the model beats the colour ridge. Anything less is
reported as a null result.

## Phase 5 — Report

`results/<date>_cesium_10run/RESULTS.md` with the AGENTS.md experiment record:
date, git commit, simulator/map/tilesets, all parameters, per-run gate table,
dataset counts, metrics, CPU/GPU/RAM, success/failure, and the caveats above.

---

## Time estimate

| Phase | Time |
|---|---|
| 0 — environment gate | ~20 min |
| 1–2 — 10 runs incl. placement and checks | ~60–90 min |
| 3 — import + dataset | ~20 min |
| 4 — LORO, 3 seeds × 3 deep models | ~30–60 min on GPU |
| 5 — report | ~20 min |

## Risks

| Risk | Mitigation |
|---|---|
| Position lag persists with one tileset | Phase 0 gate stops the plan; diagnose before collecting |
| Drone orbit | glide mode; tilt gate per run |
| Wheel slip on Cesium collision | ground-speed gate per run |
| Robot falls through the world at launch | hold-until-ground script; spawn raised 3 m |
| Runs share terrain | 5 separate sites; site holdout as a secondary test |
| Null result | expected possibility; reported, not tuned away |
