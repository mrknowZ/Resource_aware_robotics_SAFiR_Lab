# W2 datasets (paper completion, simulation) — what was built, exactly

Plan: `docs/plans/PAPER_COMPLETION_PLAN_2026-10-02.md` (§3 definitions). Step record: `../WORKLOG.md`, section W2.
All datasets are **simulation** (HERCULES RuralAustralia_Example_01, spawned test-track props), `domain: "synthetic"`.

## Settings common to every W2 dataset
- `scripts/build_route_dataset.py` via `scripts/positive_control_pipeline.py` (drone), `scripts/build_front_dataset.py`
  (front camera BEV, same imports, same patch ids), `scripts/pair_view_datasets.py` (common patch ids, drone labels).
- Patch **1.5 m**, spacing **0.3 m**, 64 px stored (2.3 cm/px; the drone at 20 m is ~1.8 cm/px native; trainers resize),
  IMU from genuine updates at 100 Hz, `--imu-from-motion`, band **1–15 Hz**, smoothing σ = 0.5 points, gates = 2026-09-21
  template with the 2026-09-26 held-out overrides `max_yaw_rate_rad_s=1.0`, `max_speed_variation_fraction=0.35`.
  Drone robot clearance = patch/2 + 2.5 = 3.25 m; drone lead 2–12 s. Front: robot clearance 1.5 m, lead 2–5.5 s (as the
  2026-10-01 study). Robot-in-patch removal: `pc_registration_check.py --views` + `pc_exclude_samples.py` (bumper rule,
  margin 1.2 m).
- **DEVIATION (declared): label window = max(1.5 m / speed, 2.0 s)** (`--label-window-min-s 2.0`). The paper's
  window (1.5 m / speed ≈ 1.67 s) is refused by the builder's two-cycle rule for the 1 Hz edge; see "Strict build" below.
  Datasets carrying it have `p15w2` in the name (or derive from one), `label_window_s` per sample, and the adaptation
  string `DEVIATION: label window = max(patch/speed, 2 s)` in `dataset.json`.

## Fields for trainers (W3)
- Labels per sample: `Mz`, `Momega`; `Mp_sim` **only** if the capture had `Husky1/control.txt` (never zero-filled; a sample
  whose window the log does not cover has `Mp_sim_absent` instead). `--metric Mp_sim` refuses datasets with any sample
  lacking it. Units in `dataset.json['units']`; `n_with_Mp_sim` at top level.
- **Multi-view: `sample['views']`** — list of every valid view of the patch, each
  `{image, patch_sha256, image_time_mapped, image_lead_s, robot_clearance_m, centre_offset_px, source_image_sha256,
  camera_distance_m, best}`. Exactly one has `best: true` and its `image` equals the single-view `sample['image']`
  (unchanged, backward compatible). Paths are relative to `<dataset>/dataset/`.
- `camera_distance_m`: front = horizontal camera → patch-centre distance (m); drone = horizontal drone offset from the patch.
- `location` (A/C/D) and `source_dataset` on merged datasets.
- Fig. 3 by-view datasets: one row per (patch, front frame); `patch_id` = `<physical>_f<frame>` (unique),
  `physical_patch_id` (keep all rows of a patch in one fold), `distance_bin_m` = floor(camera distance), `best_view`.

## Region A (22 runs of `results/20261001_bev_vs_drone/`, no control log → no Mp_sim)
Captures `experiments/20261001_00*_bev_tt_run01..14_capture` (layout `results/20261001_bev_vs_drone/track_seed0/layout.json`)
and `…_bev_tth_run01..08_capture` (`track_seed1`). Commands: `build_regionA.sh strict|w2|front|distance`, then
`merge_datasets.py`, `expand_views.py`, `positive_control_pipeline.py --steps labels` on the distance sets.

| dataset (`datasets/…`) | samples | note |
|---|---|---|
| `20261002_paper_regA_{seed0,heldout}_drone_p15_strict_INVALID_window_too_short` | 9 / 6 | paper window; refused; acceptance FAIL |
| `20261002_paper_regA_{seed0,heldout}_drone_p15w2` | 949 / 552 | acceptance PASS; multi-view |
| `…_drone_p15w2_clean` | 909 / 528 | 40 / 24 robot-in-patch samples + 6 / 4 views removed |
| `20261002_paper_regA_{seed0,heldout}_front_p15w2_raw` | 1040 / 597 | front twin |
| **`20261002_paper_regA_pair_{drone,front}_{seed0,heldout}`** | 909 / 528 | paired, identical ids and labels |
| **`20261002_paper_regA_pair_{drone,front}_all`** | 1437 | both tracks merged (`location` A) |
| `20261002_paper_regA_{seed0,heldout}_front_dist1to10` | 1040 / 597 | views with camera 1–10 m (actual 1.26–10.0) |
| **`…_front_dist1to10_byview`** | 17021 / 10061 rows | one row per (patch, frame), Fig. 3 |

Per-run, per-surface counts and label mean/std/min/max per metric: `stats_regionA.md` / `.json`
(`scripts/dataset_stats.py`). Contact sheets + dark-blob scans: `contact/`. Registration: `registration/`.

## Strict build (the paper's window) — refused, kept as the record
1.5 m at 0.9 m/s → 1.67 s window; `window_labels` requires 2·α·1 Hz ≥ 2. Only windows driven at ≤ 0.75 m/s pass (9 / 6
samples, speed-selected, Spearman Mz–speed −0.32). Welch at these lengths is one Hann segment: 1.67 s → Δf 0.60 Hz, first
in-band bin 1.20 Hz; 2.0 s → Δf 0.50 Hz, first bin 1.49 Hz; the paper's 1 s → 1.98 Hz. The two-cycle rule therefore does
not make the 1 Hz edge meaningful (the bin grid sets the effective edge); the 2 s minimum gives every sample the same grid.
Accepting the deviation, or relaxing the two-cycle rule instead, is a decision for the user.

## Known limits
- Front BEV registration degrades with distance (flat ground at the robot's height): median implied shift 0.09 m at
  1–2 m, 0.55 m at 4–5 m, 1.1 m at 6–7 m, 2.5 m at 9–10 m (`bev_height_check_regA_*.json`, an over-estimate on rock).
- Drone registration (tilt): frame error median 0.40 / 0.38 m, p95 2.34 / 2.26 m (`registration/`).

## New captures: Locations A (rebuilt Region A track), C, D — with control log → Mp_sim
Built by `build_location.sh A|C|D` (same settings as Region A + `--imu-gaps-per-window`), then `merge_datasets.py`.
Only captures whose `check.json` has no gate failures are used:
A: pcA_run01–08 (8/8); C: pcC_run01, 03–08 (7; run02 stuck, run05 attempt 1 captured nothing);
D: pcD_run01, 02, 04, 05 (4; run03 stuck, runs 06–08 failed the IMU gate at 28–30 genuine updates/s while W3 trained).
Layouts: `captures/track_A_rebuild/layout.json`, `captures/track_C_rebuild/layout.json`,
`results/20261002_third_location/track_D/layout.json`. **Front camera at these captures is LEVEL (pitch 0°), not −20°.**

| dataset (`datasets/…`) | A | C | D |
|---|---|---|---|
| `20261002_paper_loc{L}_drone_p15_strict_INVALID_window_too_short` | 1 | 2 | 0 |
| `20261002_paper_loc{L}_drone_p15w2` (acceptance) | 514 (PASS) | 429 (PASS) | 286 (PASS) |
| robot-in-patch removed (samples / extra views) | 21 / 4 | 24 / 4 | 9 / 4 |
| **`20261002_paper_loc{L}_pair_{drone,front}`** | 493 | 405 | 277 |
| samples with Mp_sim | 492 | 405 | 277 |
| `20261002_paper_loc{L}_front_dist1to10_byview` rows | 8263 | 6686 | 4837 |
| front camera distance, actual range (m) | 1.70–10.0 | 1.64–10.0 | 1.96–10.0 |
| surface oracle d(RMSE) Mz, LORO | −0.172 [−0.221, −0.123] | −0.183 [−0.218, −0.151] | −0.208 [−0.275, −0.126] |

Merged: **`20261002_paper_pair_{drone,front}_ACD`** (1175; `location` A/C/D) and **`…_ACD_mpsim`** (1174: the one A
sample whose window the control log does not cover is dropped, listed in `merge.json`) — use the latter for
`--metric Mp_sim`. Stats: `stats_locations.md` / `.json`. Earlier C builds kept as `*_SUPERSEDED_wholerun_preflight`
(4 of 7 runs blocked by one isolated IMU gap) and `*_SUPERSEDED_mpsim_gap025` (Mp_sim gap limit too strict).

### Mp_sim warning (read before training on it)
Mp_sim follows the PI speed controller and the slope, not the patch: Spearman with the mean throttle of the 5 s before
the window 0.96 (A) / 0.72 (C) / 0.99 (D), with grade 0.46 / 0.30 / 0.12, with Mz −0.12 / 0.01 / 0.21; location means
0.64 / 0.44 / 0.94. Per-surface means do not follow roughness. `mpsim_profile_loc{A,C,D}.json`, `mpsim_profile.py`.

### Other checks
- Control-log clock = pose clock on every capture used (`control_clock_{A,C,D}.json`, `scripts/verify_control_clock.py`).
- Drone registration (bumper): median frame error 0.45 / 0.52 / 0.34 m, p95 2.25 / 2.80 / 2.74 m. 4 D samples show
  10–15 m "errors" from a false bumper detection at the image edge (inspected: the Husky sits at its pose); 6 A samples
  undetected. Dark-blob scans of the cleaned sets and all views: clean (max 3.4 % very dark pixels; darkest tiles
  inspected = bushes, logs, rocks). Contact sheets `contact/`.
- BEV flat-ground shift estimate (`bev_height_check_loc{A,C,D}.json`), median per 1 m bin: A 0.16 → 2.56 m (1→9 m),
  C 0.35 → 4.95 m (hilly), D 0.00 → 0.08 m (flat).

## If W1 re-captures D (runs 03, 06–08) or more runs anywhere
Rename the existing `datasets/20261002_paper_loc{L}_*` and `results/…/datasets/20261002_paper_loc{L}_*` aside (e.g.
`_SUPERSEDED_4runs`), then `build_location.sh L` (it picks every capture whose `check.json` has no gate failures, the
latest attempt per run) and re-run the two `merge_datasets.py` commands above.
