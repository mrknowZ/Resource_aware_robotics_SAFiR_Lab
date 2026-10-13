# Closing work plan — SAFiR resource-aware terrain project (2026-10-11 → 23 Oct 2026)

Living checklist: updated after every finished step (✅ done · 🟡 in progress · ⬜ open · 🔴 blocked).
Methodology repair follow-up (first offline study completed; full plan open): [Jackal scale, windows and BEV](JACKAL_METHOD_REPAIR_PLAN_2026-10-12.md).
Offline implementation (12 Oct): endpoint/image-centre corrections and paired GPU scale/BEV experiment
under `results/20261012_jackal_patch_repair_v1/`; physical calibration and new-site gates remain open.
Inputs from the user (2026-10-11):
- s1 = asphalt, s2 = grass, s3 = grass → asphalt → gravel → grass → road → grass.
- All three sessions are the same campus area, and the **s3 drone video covers the s1 and s2 ground**.
- Use the LiDAR.
- Camera height: estimate it from LiDAR / depth / patches (user's guess ≈ 1 m, tilted down).
- Present on Tuesday 13 Oct.

## What we are building
1. **Paper reproduction (Fortin et al.):** drone patch → robot vibration Mz, bumpiness Mω, energy; drone vs front camera
   (Table I); distance and blur (Fig. 3/4); cost maps and routes (Fig. 5). Extension: DINOv2/DINOv3 vs ResNet18.
2. **Original work (supervisor, D-016):** f(drone view, reference trajectory) → per route:
   - time T, energy E, vibration Mz, bumpiness Mω, speed loss ΔV;
   - risk: closest obstacle d_min, tip-over;
   - discovered area A.
   - It is predicted per segment and summed along the route. A planner uses f to choose routes that save time and
     energy at bounded risk: **resource-aware**.
3. **Key idea from the user's data:** the s3 drone flight is a **prior map**. The robot drove the same ground on
   26 Sep, 4 Oct and 7 Oct, so we can predict s1/s2 drives from a map flown on another day. That is the real use case
   (fly once, plan later).

## Problems we face
| # | Problem | Plan |
|---|---|---|
| P1 | Sessions are in separate odometry frames; GNSS is ±5–13 m | Register s1/s2 into the s3 frame with LiDAR scan matching (GNSS start guess) |
| P2 | Drone imagery exists only in s3 | Cut s1/s2 patches from the s3 drone frames once registered (flagged "imaged on another day") |
| P3 | Front camera mount not measured | Estimate from D435 depth (ground plane) and LiDAR; cross-check with the homography estimate (0.50 m) and the user's guess (≈ 1 m) |
| P4 | Labels repeat poorly on one spot (Mz r 0.08–0.30) | Noise-ceiling study after registration; choose a more repeatable label by a preregistered rule; report against the ceiling |
| P5 | No independent site | Report a distance-to-training curve within the campus; a new-site claim only with a field day (user decision by 15 Oct) |
| P6 | One speed (0.54 m/s), no obstacle passes | Speed/obstacle outputs limited; d_min and area from LiDAR geometry, not learned |
| P7 | Absolute battery energy not validated | Relative energy only; BMS/wall-meter check if a field day happens |
| P8 | Small issues: 71 after-traversal drone views, s1 paving, overlapping clusters | Flags and sensitivity runs |

## Checklist

### Phase 0 — understand
- ✅ 0.1 Read the paper notes, scope, the supervisor's input/output list and the trajectory-outcome plan.
- ✅ 0.2 Data audit (`results/20261011_data_audit/AUDIT.md`).

### Phase 1 — clean, register and complete the data (11–12 Oct)
- ✅ 1.1 Camera mount from the D435 depth stream (ground plane, 4 684 frames):
  - hard ground: **0.452 m ± 0.006, tilted 3.7° up, roll 0.9°**; the same in s1 and s3 (0.453 / 0.449);
  - on grass 0.38–0.40 m (canopy).
  - Not 1 m. The homography estimate (0.50 m, 3.5° up) was close.
  - `config/field/camera/j100_0751_d435_mount_DEPTH_20261011.json`, `results/20261011_camera_from_depth/`.
- ✅ 1.2 LiDAR registration of s1/s2 into the s3 frames (`scripts/field/register_sessions_lidar.py`):
  - registered: s1 902/912 patches (17/19 windows), s2 689/689 (15/15); ICP 9–14 cm RMS on structure points;
  - **accuracy ≈ ±1 m**: neighbouring windows agree to 0.4–2.4 m; road paint vs the drone mosaic shows sideways
    errors of 0.1–1.2 m (`check_registration_bev.py`);
  - paint refinement failed (no along-track uniqueness; the mosaic drifts away from the s3 track), so LiDAR-only
    transforms are kept;
  - one s1 window (M11 #2) is inconsistent by 35 m and is excluded;
  - good enough for "same area / same surface"; NOT for same-spot (< 0.3 m) comparisons.
- ✅ 1.3 Prior-map patches for ALL sessions from the s3 drone mosaics (GPU grid_sample, `scripts/field/cut_mosaic_patches.py`):
  - s1 794, s2 365, s3 R1 1653, s3 R2 500 → `datasets/20261011_prior_map_patches/` (contact sheet checked).
- ✅ 1.4 Cleaning:
  - driving artefacts removed (all sessions); s3 restricted to eye-verified v4 patches;
  - s1 review of all 765 prior-map patches: all road (no paving in the drone view); 16 edge patches with grass,
    and a few mosaic seams, noted in `results/20261011_prior_map_cross_day/s1_review/review.json`;
  - the after-traversal issue does not apply to mosaic patches (one mosaic).
- ✅ 1.5 Dataset v5 `datasets/20261011_prior_map_v5`: 2068 samples (s1 765, s2 351, s3 952); label variance checked.
  - Outcome labels with LiDAR: `results/20261011_outcome_labels/`.
  - LiDAR closest-obstacle values look contaminated by the walking operator or tall grass (median 1.3–1.6 m in the open).
    They need filtering before use.

### Phase 2 — paper results on clean data (13–15 Oct)
- ✅ 2.1 Label repeatability (`results/20261011_repeatability/`):
  - driving changes (asphalt), up/downhill direction (slope) and position drift explain the differences;
  - passes within 2 min agree r 0.89.
- ✅ 2.1b Clean-label retraining (Addendum J, `results/20261011_clean_label_retrain/`): still no skill beyond the
  surface type.
- ⬜ 2.2 Error vs distance to training (drone + front), with constant and surface-oracle baselines.
- ✅ 2.3 Prior-map cross-day test (Addendum I, GPU, 3 models × 3 targets × 3 seeds;
  `results/20261011_prior_map_cross_day/RESULTS.md`):
  - Mz and Mω: all models PASS vs the constant, all FAIL vs the surface oracle; energy inconclusive;
  - within-session Spearman 0.01–0.28;
  - model ranking is close: DINOv2 best on Mz (0.222), all ≈ on Mω, ResNet18 best on energy.
- ⬜ 2.4 Table I with all sessions; sensitivity runs (after-traversal views, paving, merged clusters).

### Phase 3 — original work: trajectory outcomes and planner (15–18 Oct)
- ✅ 2.5 Paper Mp from the battery (2026-10-12): energy per driven path (`results/20261012_battery_energy/`, battery vs
  motor r = 0.998) and models trained on battery Mp (`results/20261012_battery_mp_training/`): per patch no skill beyond
  the constant (1 Hz battery too coarse for 2.8 s patches); per path 3–9 % error, = surface oracle.
- ✅ 2.6 DINO appearance groups within a surface (Addendum K, `results/20261012_dino_token_clusters/`): preregistered
  test FAIL (within s3 and other days); groups are visible but do not track vibration repeatably.
- ✅ 2.7 Whole-frame DINOv2 (Addendum L, `results/20261012_dino_whole_frame/`): preregistered ridge test not better;
  post-hoc paper head: whole frame beats the crop within s3 and on other days, beats the surface type within s3 only;
  leak controls passed; the gain comes from the surroundings. Next: JAFAR comparison.
- ✅ 2.8 Own dataset from raw drone + front images (Addendum M, `results/20261012_raw_image_dataset/`): within s3 the
  whole front image wins (partly place recognition: sky-only control); on the new field (R1 → R2) nothing predicts Mz,
  but the drone predicts Mω best (beats front and surface, PASS).
- ✅ 3.1 Per-segment outcome labels with LiDAR on all sessions (`results/20261011_outcome_labels/`, `run.sh`):
  - T, E, Mz, Mω, speed, tilt, discovered area;
  - forward obstacle distance: the all-around value was the operator walking behind the robot (fixed with a new column);
    on grass it measures vegetation height.
- ⬜ 3.2 Predictors: image models (drone) + geometric (LiDAR/drone map); baselines: constant, length/speed,
  surface oracle.
- ✅ 3.3 Route-level test, s3 map → s1/s2 routes (`ROUTE_LEVEL_{resnet18,dinov3}.md`):
  - **time 1.0 % error** with a speed ratio (0.898) learned on s3, vs 10 % without it;
  - route mean Mz PASS vs the constant, FAIL vs the surface oracle;
  - energy 30–37 % error: same-surface energy shifts between days; exploratory day calibration → 15–17 % (CI
    includes 0).
- ✅ 3.4 Planner on the real s3 drone map, scored with outcomes MEASURED on other days
  (`results/20261011_planner_cross_day/RESULTS.md`):
  - only about 170 m² is both predicted and measured (one road, a little grass), so routes differ within one surface;
  - P2 (least vibration): predicted −0.028 Mz, measured +0.001 [−0.002, +0.005] → **no measured benefit**;
  - P3 (energy + time): measured energy +0.5 %, inconclusive;
  - a real planner test needs a choice BETWEEN surfaces (field day).

### Phase 4 — deliverables
- ⬜ 4.1 Tuesday 13 Oct presentation: audit + registration + first prior-map results.
- ⬜ 4.2 Final report (draft exists: `results/20261011_final_report/FINAL_REPORT.md`), updated.
- ⬜ 4.3 Paper draft (workshop format).
- ⬜ 4.4 Slides.
- ⬜ 4.5 Handover: READMEs, dataset index, HANDOFF, commits; push on approval.

### Decisions for the user
- ⬜ Field day (new sites ≥ 200 m away + battery check): go / no-go by 15 Oct.
- ⬜ Commit the uncommitted work (asked 2026-10-11).

2026-10-12 offline repair follow-up completed: 214 paired points, 270 GPU fits; exact endpoint labels,
three scales and BEV/perspective/UAV comparison. See `results/20261012_jackal_patch_repair_v1/ASSESSMENT.md`.
No consistent BEV benefit or generalizable terrain capability established; registration/new-site
collection and the rest of the ordered repair plan remain open.
