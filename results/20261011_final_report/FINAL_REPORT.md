# UAV-assisted terrain awareness for a Clearpath Jackal — final report (DRAFT)

SAFiR Lab, Mitacs internship, ending 23 Oct 2026. Draft of 2026-10-11, written from evidence in this repository
(working tree over commit `7f69231`). Every number below links to the file it came from. **Draft status:** for the
supervisor's review; nothing in it is new data.

## 1. Question and answer in one paragraph

Fortin et al. (arXiv 2409.18253) predict a ground robot's vibration (Mz), bumpiness (Mω) and power (Mp) from drone
images, and report that the drone view beats the robot's own front camera. We rebuilt the method, ran it first in
simulation (HERCULES), then on **real data**: a Clearpath Jackal and a DJI drone in three field sessions (26 Sep, 4 Oct,
7 Oct 2026). We also compared frozen DINOv2 / DINOv3 features with the paper's fine-tuned ResNet18.
**Answer:** on real data, images predict the robot's response far better than a constant, but **only as well as
knowing the surface type**. This holds on other days on the same ground; on a genuinely new field (drone, R1 → R2) only Mω transfers, at the field level. The paper's drone advantage over the front camera
does **not** appear at 2–5 m in our setting, although its distance and blur trends do. DINO features transfer
better than ResNet18 across days, but neither goes beyond surface type. Labels repeat poorly on the same spot
(same-spot Mz correlation 0.08–0.30), which caps any within-surface predictor (`results/20261011_data_audit/AUDIT.md`).

## 2. What was built

| Part | Status | Evidence |
|---|---|---|
| Simulation reproduction (HERCULES, Husky + drone) | done; Table I direction reproduced with a stabilised drone camera, Fig. 5 paths reproduced, Mp not measurable in sim | `results/20261002_paper_completion/FINAL_REPORT.md` |
| Real field data, Jackal j100_0751, 3 sessions | recorded and checksum-verified | `docs/field/`, `datasets/field/` |
| Drone pipeline without RTK: DJI telemetry decode, robot tracking in the video, clock alignment from the robot's turns, rectification, patch cutting, people screen | done and verified frame by frame | `results/20261009_s3_verification/VERIFICATION.md` |
| Labels as in the paper (Mz = ln(1 + 1–20 Hz IMU band power), Mω, motor energy; 1.5 m patches every 0.3 m) | done; every label window checked against raw signals | same, §2 |
| Front-camera bird's-eye patches (D435), mount estimated from the images | done; mount NOT physically measured | `scripts/field/front_camera_model.py`, `results/20261011_independent_sites/camera/` |
| VLP-16 LiDAR decoder (packets → points), geometry features | done; matches the official driver (median 0.09 mm) | `scripts/field/decode_velodyne_scans.py`, `docs/knowledge_base/data_pipeline.md` |
| Training and statistics: paper protocol, spatial-block folds, cluster bootstrap, surface oracle, preregistration | done | `scripts/paper_protocol_cv.py`, `results/20261008_jackal_s3_drone_patches/PROTOCOL.md` |
| Cost maps, routes, multiobjective planner (fail-closed safety layers) | offline only; no planned route driven on the real robot | `results/20261010_s3_deployment/`, `ml/costmap/multiobjective.py` |

## 3. Data quality — can the labels and patches be trusted?

Session 3 (`results/20261009_s3_verification/VERIFICATION.md`):
- **Robot position in every drone frame:** the robot detected in the video agrees with odometry to a median of
  2.1 cm (R1, 39 159 frames) and 1.7 cm (R2, 11 718 frames). A 0.1 s clock error alone would show as ~5 cm.
- **Every label window:** no IMU, odometry or power gaps. Windows where the robot stopped, accelerated sharply or the
  joystick was released are excluded (they measure driving, not ground).
- **Every patch inspected by eye** (982 on 13 contact sheets). 23 boundary patches are set to `transition`; blurred
  views are replaced by the sharpest view.
- **The labels follow physics:** median Mz asphalt 0.38 < concrete 0.43 < grass 0.53 < packed gravel 0.68 < loose
  gravel 0.77.
- **Result:** 952 verified drone patches in 28 blocks of 20 m (v3); 885 patches with both a drone and a front view.

## 4. Results

All tests are preregistered (`PROTOCOL.md`, Addenda A–H) and use spatial-block folds with a cluster bootstrap.
A **constant** (training mean) and a **surface oracle** (training mean per surface type) are always reported.
PASS = the 95 % CI of the difference is entirely below zero.

### 4.1 Within one area (session 3, 5 spatial-block folds)

`results/20261010_s3_figures/SCORES.md` — RMSE [95 % CI]:

| Target | Constant | Surface oracle | ResNet18 | DINOv2 | DINOv3 |
|---|---|---|---|---|---|
| Mz | 0.247 | 0.191 | 0.195 | 0.207 | 0.206 |
| Mω | 0.0607 | 0.0342 | 0.0324 | 0.0333 | 0.0333 |

All models beat the constant clearly and equal the surface oracle. Within a surface, asphalt patches that look
identical range from Mz 0.16 to 0.61: that variation has no visual cue at 1.5 m and ~1.3 cm/px.

### 4.2 Paper Table I — drone (UAV) vs front camera (UGV), same 885 patches

`results/20261010_s3_front_camera/TABLE1.md`, `FUSION_SENSITIVITY.md`:
- **Mz, ResNet18:** drone 0.170 vs front 0.173, difference +0.003 [−0.024, +0.025]: **no reliable difference.**
  DINOv2 / DINOv3: also no reliable difference on the whole set. The drone is better on loose gravel and transitions.
- **Mω:** no reliable difference. **Motor energy:** the front camera is slightly better (−6.7 % [−18.5, −1.4]).
- **Robust to the camera mount:** four mount variants (0.45–0.55 m, 2–5° tilt) give the same verdict.
- **Paper Fig. 3 trend reproduced:** front-camera RMSE grows with distance, 0.171 at 2–3 m → 0.186 at 6–7 m → 0.289
  at 9–10 m (drone 0.170).
- **Paper Fig. 4 trend mostly reproduced:** blurring drone patches to simulate distance raises RMSE from 0.172 to
  0.228 at 10 m (one seed; not monotone at 2 m).
- **Interpretation:** in our data the robot drives at 0.54 m/s on short vegetation, and patches are seen from 2–5 m.
  At that range the front camera is as good as the drone. The paper's advantage comes from views further ahead,
  where our front camera is indeed worse.

### 4.3 Generalization to other days (same sites) and to a new field

**Front camera, train session 3 → test sessions 1 (asphalt road, 26 Sep, 801 patches) and 2 (grass slope, 4 Oct,
564 patches).** Data audit: s1/s2 were driven on the same roads and grass field as the s3 training patches (99–100 %
within 10 m), so this is a **cross-day, same-site** test — `results/20261011_independent_sites/RESULTS.md`, vs constant:

| Target | ResNet18 | DINOv2 | DINOv3 | Surface oracle |
|---|---|---|---|---|
| Mz | −0.009 [−0.020, +0.001] INCONCLUSIVE | −0.021 PASS | −0.027 [−0.032, −0.021] PASS | −0.051 [−0.069, −0.034] |
| Mω | −0.030 PASS | −0.036 PASS | −0.039 PASS | −0.041 [−0.045, −0.036] |

- Surface type predicts the robot's response on other days on the same ground; the camera models capture it only partly and
  none beats the oracle.
- **DINO transfers better than ResNet18 across days** (Mz: DINOv3 − ResNet18 −0.017 [−0.027, −0.008]). This is the project's
  only reliable DINO advantage; within one area they were equal.
- Within a session, no model ranks patches (Spearman ≈ 0).

**Drone, train R1 → test R2 (new grass field, same day)** — `results/20261010_s3_route_level/RESULTS.md`:
Mz FAIL (worse than the constant); Mω PASS (better field level, no within-field ranking).

### 4.4 LiDAR geometry baseline (no images)

`results/20261011_lidar_baseline/RESULTS.md`: a ridge regression on VLP-16 look-ahead plane features (slope,
roughness, step, obstacle height) is **worse than the constant across sessions** (Mz +0.059 [+0.033, +0.086], FAIL)
and inconclusive within session 3. At VLP-16 density, geometry does not capture what drives Mz on these surfaces;
surface type does. RGB + LiDAR fusion was therefore not pursued.

### 4.5 Energy and route-level outputs (the trajectory-cost model)

- **Energy telemetry audit** (`results/20261011_energy_audit/README.md`), verdict **PARTIAL**:
  - **Relative energy is supported:** two independent sensors (motor drivers, MCU) agree within 3 %.
  - **Absolute battery Wh is not:** integrated current is 2.1–3.4× the battery's own charge drop.
  - Energy per metre at 0.54 m/s (total / idle-corrected): asphalt 173 / 64 J/m, grass 209–212 / 99–107 J/m.
- **Route chunks** (10 m, `results/20261010_s3_route_level/RESULTS.md`): energy predicted from images to MAPE 5.5 %
  (image-free 29 %), equal to the surface oracle. Time from length / commanded speed: 9.7 % error, mostly a constant
  speed bias.
- **Drone + front fusion** beats the surface oracle for motor energy within the area (−2.3 J [−4.5, −0.5]). This gain
  is **not confirmed** on the new field.
- **Drone terrain slope** (GPU optical flow, plane + parallax) agrees with IMU pitch at ρ 0.47–0.53, but adds nothing
  to any prediction.

### 4.6 Simulation (for comparison; not real-robot evidence)

`results/20261002_paper_completion/FINAL_REPORT.md`:
- With a stabilised drone camera, the drone beats the front camera by 19–27 % (strict leave-location-out split). The
  paper's Table I direction holds in simulation.
- Aerial cost maps produced paths that avoided rough ground in 12/12 drives on an unseen field (Fig. 5).
- Methodological finding: random patch folds leak through overlapping neighbours; an apparent "blur helps" result was
  entirely this leak. All real-data tests use spatial-block folds for this reason.

## 5. Supported and unsupported claims

**Supported (real Jackal data):**
1. A drone + robot pipeline aligned to ~2 cm without RTK, verified on every frame.
2. Aerial and front-camera images predict Mz, Mω and motor energy far better than a constant, at the level of the
   surface type.
3. Surface type transfers across days on the same ground (asphalt, grass); frozen DINO features transfer better than
   a fine-tuned ResNet18. On a genuinely new grass field (drone R1 → R2) Mz fails and Mω passes only at field level.
7. Labels repeat poorly at the same spot (Mz correlation 0.30 asphalt, 0.08 grass, between passes on the same day), and
   shift by about ±0.1 between days on the same ground: within-surface Mz is mostly pass-to-pass variation.
4. No drone advantage over the front camera at 2–5 m; the distance and blur degradation trends of the paper do
   appear.
5. VLP-16 geometry alone does not predict vibration across sessions.
6. Relative motor energy between surfaces and routes is measurable; image-based route energy is within 5.5 %.

**Not supported:**
- Within-surface prediction (which asphalt patch is rougher), from any sensor.
- Absolute battery energy, state of charge or reserve.
- Better routes on the real robot: no planned route was driven. Route benefit is shown only in simulation.
- Generalization to new sites from the front camera: s1/s2 reuse the s3 ground (data audit). Gravel at a new site was
  never recorded.
- Measured front-camera extrinsics: the mount is estimated from the images (homography decomposition). Table I is
  robust to its uncertainty, but the values are not measured.

## 6. Limits

- Data audit (`results/20261011_data_audit/AUDIT.md`): camera stamps 34–45 ms early vs IMU and odometry velocity
  100 ms late (both ≤ 5 cm at driving speed); 7.5 % of drone patches imaged after the robot passed; s1 LiDAR only
  partly recorded; s1 includes ~5 % paving stones.

- Three sessions on the same campus ground, one robot, one speed (0.54 m/s), short vegetation.
- The drone flew only in session 3; cross-site tests use the front camera.
- Mz uses a 1–20 Hz band because the IMU runs at 50 Hz (the paper uses 1–30 Hz).
- The front-camera mount is estimated; session 2's estimate is unreliable, so session 3's mount is used (a
  sensitivity run gives the same pattern).
- Session 1 images are H.264 re-encoded.

## 7. Future work

1. Measure the D435 mount (15 min, `docs/field/D435_MOUNT_MEASUREMENT_PROTOCOL.md`) and rerun Table I.
2. A field session with two sites per surface, tall grass and two speeds
   (`docs/plans/FIELD_SESSION4_PROTOCOL_2026-10-14.md`) — this is what the generalization and route claims need.
3. A human-driven comparison of a shortest and an aerial-prior route over mixed surfaces, behind the offline safety
   gate (`scripts/field/route_sheet.py`).
4. Battery validation: BMS % and voltage at session start/end, or a wall Wh meter.
5. Higher-resolution aerial imagery (lower altitude) to test whether within-surface variation becomes visible.

## 8. Reproducing

Every result folder holds its script call, inputs and `RESULTS.md`. Indexes: `results/INDEX.md`,
`experiments/INDEX.md`, `scripts/README.md`; solved problems: `docs/knowledge_base/`. Datasets are not in git
(size); their paths are listed in each result folder.
