# E5 datasets: gimballed drone camera, Locations A / C / D (SIMULATION ONLY)

Built 2026-10-04 (UTC) by E5-builder from the E5 captures `experiments/20261003_*_pg{A,C,D}_run0N_capture`. All samples
are `domain: "synthetic"` (HERCULES / Cosys-AirSim, Rural Australia). The datasets are in `datasets/`. Logs, oracle
results and checks are in this folder.

## Recipe
- Standard: `../build_datasets.sh L` (W2's recipe unchanged: patch 1.5 m, spacing 0.3 m, gates yaw 1.0 rad/s and speed
  variation 0.35, `--imu-from-motion`, `--imu-gaps-per-window`, window ≥ 2 s (declared deviation), multi-view,
  robot-in-patch removal, front twin, pairing; drone projection **level + plane**). Then `../build_datasets.sh merge`.
- Variant (code review M3): `../build_datasets_htrack.sh L` / `merge`. Identical except **`--drone-projection level
  --drone-ground husky_track`**, the ground model of the 2026-10-02 `*_tiltreg` sets. As in W5, the front set is not
  rebuilt; pairing uses the standard `20261003_gimbal_loc{L}_front_p15w2_raw`. Verified: same samples and labels as
  the standard sets, every drone patch's pixels differ, and the manifests record `{'projection': 'level', 'ground':
  'husky_track'}`.
- Capture selection (both scripts): `check.json` without gate failures, metadata `drone_camera` = software gimbal,
  latest attempt per run index. `_PILOT_*` folders do not match the selector.

## Captures used / excluded
| Location | runs used | excluded |
|---|---|---|
| D | pgD_run01–08 (8) | `20261003_173252_pgD_run05_INVALID_imu_logger_did_not_start_capture`: aborted attempt with no check.json (empty, nothing driven); run05 was retried and its retry is used |
| C | pgC_run01–08 (8) | none |
| A | pgA_run01, 02, 04–08 (7) | `20261003_175442_pgA_run03_capture`: gate failure "stuck: no progress 0.06 m in 3 s at throttle 0.85, t = 27.5 s" (stalled in the rock strip; real outcome, kept) |

## Datasets (samples; per-surface counts are smooth / fine_gravel / coarse_rock / boundary)
| dataset | loc | samples | per surface | notes |
|---|---|---|---|---|
| `20261003_gimbal_locD_drone_p15w2` (+`_clean`) | D | 575 (clean 575) | 139 / 121 / 99 / 216 | acceptance all true; Spearman(Mz, speed) +0.02; H4 PASS d(RMSE) −0.221 [−0.265, −0.180] |
| `20261003_gimbal_locD_front_p15w2_raw` | D | 611 | | 110 rejected |
| `20261003_gimbal_locD_pair_{drone,front}` | D | **575** | 139 / 121 / 99 / 216 | per run 75 68 74 75 73 70 75 65; without pgD_run03: **501** (121 / 103 / 88 / 189) |
| `20261003_gimbal_locC_drone_p15w2` (+`_clean`) | C | 440 (clean 440) | 91 / 74 / 92 / 183 | acceptance all true; Spearman −0.16; H4 PASS −0.223 [−0.292, −0.140] |
| `20261003_gimbal_locC_front_p15w2_raw` | C | 470 | | 202 rejected |
| `20261003_gimbal_locC_pair_{drone,front}` | C | **440** | 91 / 74 / 92 / 183 | per run 57 47 59 54 55 69 43 56 |
| `20261003_gimbal_locA_drone_p15w2` (+`_clean`) | A | 444 (clean 444) | 97 / 103 / 72 / 172 | acceptance all true; Spearman −0.27; H4 PASS −0.200 [−0.268, −0.126] |
| `20261003_gimbal_locA_front_p15w2_raw` | A | 470 | | 134 rejected |
| `20261003_gimbal_locA_pair_{drone,front}` | A | **441** | 97 / 103 / 72 / 169 | per run 61 75 67 57 62 60 59 (3 boundary samples of run06 have no front view) |
| `20261003_gimbal_pair_{drone,front}_ACD` | A+C+D | **1456** (A 441, C 440, D 575) | 327 / 298 / 263 / 568 | merged, location tag per sample |
| `20261003_gimbal_loc{L}_drone_p15w2_htrack` (+`_clean`) | A/C/D | 444 / 440 / 575 | as standard | acceptance all true; H4 identical (same labels) |
| `20261003_gimbal_loc{L}_pair_{drone,front}_htrack` | A/C/D | 441 / 440 / 575 | as standard | D without pgD_run03: 501 |
| `20261003_gimbal_pair_{drone,front}_ACD_htrack` | A+C+D | **1456** (A 441, C 440, D 575) | as standard | |

For comparison, 2026-10-02: `20261002_paper_pair_drone_ACD_r7` 1380 (A 493, C 405, D 482), `_tiltreg` 1443.

Labels (pair sets): Mz mean 0.63, std 0.70 (pooled). Per-surface Mz means: smooth 0.000–0.032, fine gravel
0.83–0.90, coarse rock 1.41–1.65, boundary 0.33–0.56. All values are unique. Label window 2.00–2.16 s. Mp_sim is
missing on 1 (A), 1 (C) and 2 (D) samples. Mp_sim follows the speed controller, not the patch (see the knowledge base);
location means are 0.77 / 0.50 / 0.98. Full profiles: `stats_locations.md`/`.json` and `stats_locations_htrack.*`
(`dataset_stats.py`).

## Checks
- **Robot in patch:** `pc_registration_check.py --views` found 0 samples and 0 extra views with the Husky inside, at
  every location and in both variants. Nothing was removed (`registration/`). Bumper detected on 575/575 (D),
  440/440 (C) and 440/444 (A) samples.
- **Dark-blob scan + contact sheets** (`contact/`, `sheet.py` from W2): no drone tile in any pair set, single view or
  any view, has more than 5 % very dark pixels (max 3.0 %). The darkest tiles are bushes and rocks
  (`darkest_*_drone_views.jpg`), and no Husky is visible on any sheet. Front sets: 160 (D), 157 (C) and 87 (A) tiles
  are over 5 %. These are rock shadows, spinifex and tall objects smeared by the flat-ground BEV
  (`darkest_*_front.jpg`). Rates are similar to 2026-10-02 (D 84/277, C 134/405, A 73/493), and the robot cannot be
  seen by its own front camera.
- **Pairing:** drone and front sets share identical patch ids. Both carry the drone build's labels. 14 (D) samples
  have front-recomputed labels that differ by at most 0.07 Mz (Gaussian-smoothing neighbours), as on 2026-10-02.
- **Rejections** (drone build): D 146, C 232, A 160. "No aerial view with the robot clear" is 57–68 per location.
  At C, **71 windows** are rejected as "irregular or gapped IMU sampling". This comes from 20 isolated 51–84 ms
  genuine-update gaps over its 8 runs (run07 has 6), and the rejected windows are mostly fine gravel (33) and
  boundary (22). D and A have one gap each. This is the declared per-window policy. It lowers the C fine-gravel yield
  (74 vs 103/121) but does not alter any label. On 2026-10-02, C had 13 such windows.
- **Per-run label outliers** (a run's surface mean > 2 SD from the other runs) were explained or judged
  small-sample:
  - A run06 coarse rock has Mz 0.61 vs 1.68 (n = 6). The same lane was also the lowest on 2026-10-02 (0.86), so it
    is lane geometry.
  - C run04 coarse rock has 0.96 vs 1.73 (n = 12; that lane gave 1.39 on 2026-10-02).
  - C run02 fine gravel has 1.22 (n = 3).
  - D run06 fine gravel has 0.55 vs 0.90 (n = 13; the lane was new on 2026-10-02).
  - Run-to-run spread of rock Mz is large in both campaigns (e.g. A run07 1.07 → 1.98).
  - Mp_sim outliers (D run03, A run06, C run02) follow the controller state, a known effect.

## Location D with / without pgD_run03 (lane −290 east, absent from 2026-10-02 D_r7)
`locD_counts_with_without_run03.txt`. Every D set has 575 samples with run03 and **501** without it (front raw 611
→ 535).

## Acceptance for training
`20261003_gimbal_pair_{drone,front}_ACD` and `_ACD_htrack` each have **1456 samples: A 441, C 440, D 575** (D 501
without pgD_run03). Every per-location drone build passed acceptance (≥ 10 per run, label variance non-zero, Mz not
speed-driven) and the H4 oracle. Robot-in-patch removals are 0. G1 and G2 hold (`../registration/`). One open
observation, which is not a blocker: a constant ≈ −0.3 m along-track offset of the bumper fiducial (see the
WORKLOG E5-builder section).
