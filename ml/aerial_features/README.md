# Offline patch and label pipeline

Implemented software preparation for M2; no real paired aerial dataset has been validated.

```bash
env -u PYTHONPATH .venv-terrain/bin/python -m ml.aerial_features.pipeline /path/config.json /path/new_output
```

The output directory must not exist. Start from `config/terrain_awareness/paper_baseline.json`; its empty run list is intentionally non-runnable until data and thresholds are reviewed. These offline filters are not robot speed commands. Patch size and frequency band require platform validation. The 1–30 Hz configuration rejects 50 Hz input.

Each `runs` entry has `run_id`, `site_id`, `platform`, `terrain`, `domain` (`real` or `synthetic`), `split` (`train`, `val`, `test`), and a relative `manifest` path. All runs from a site must share a split. Use verified distinct site IDs; renaming the same location does not make it an independent test site. This conservative site holdout keeps nearby and repeated observations together.

Run manifests use schema version 1:

- `coordinate_convention`: `ENU_m_yaw_rad_z0_plane`.
- `poses_csv`: strictly increasing `t,x,y,yaw` (seconds, metres, radians).
- `imu_csv`: strictly increasing `t,az,wx,wy` in the pose clock; SI units, base forward-left-up axes. Export/rotation from a bag is a separately validated adapter, not an implicit operation here.
- `imu_units`: `m/s^2,rad/s`; `imu_axes`: `base_FLU`; `imu_alignment_verified`: true only after verification.
- `calibration_verified`, `rectified_images`, `clock_mapping_verified`: true only with evidence.
- `calibration_reference`, `pose_reference`, `clock_reference`: paths to evidence files; hashed along with raw inputs.
- `image_clock`: affine `scale` and `offset_s`, mapping image time to pose/IMU time. Unknown clock drift is not implicitly assumed zero.
- `images`: entries with `t`, `path`, `image_size_px` and calibrated `world_to_pixel` 3×3 homography for that exposure and the shared ground plane. A moving UAV requires changing pose/calibration-derived homographies, not a copied static transform.

A homography represents the rectified plane projection; deriving it from intrinsics/extrinsics/pose requires validated calibration. Non-planar terrain and occlusion are not solved by this planar adapter. Reject such imagery upstream or implement a validated terrain-surface projection. Camera images must be rectified upstream. GNSS latitude/longitude must never be passed as ENU metres.

The pipeline performs bounded pose interpolation, nearest-image association, heading-aligned bilinear crops, windowed Mz/Momega, and per-run contiguous-valid-segment smoothing. It rejects incomplete/gapped IMU/pose windows, turns, excessive speed variation, unsupported label bands, and out-of-image projection. Pose samples are distance-thinned (minimum spacing), not exact arc-length resampled; one nearest aerial view is retained per patch. These and window-mean Momega are documented adaptations. A two-low-band-cycle minimum prevents short unresolved vibration windows. No implicit signal resampling or energy proxy is used.

Outputs: `dataset.json` containing config, source hashes, accepted sample metadata, rejection reasons and splits, plus `patches/*.png`. Three nonempty partitions are required by training. For deterministic fixtures only:

```bash
env -u PYTHONPATH .venv-terrain/bin/python -m ml.aerial_features.fixture /tmp/new_fixture_input
env -u PYTHONPATH .venv-terrain/bin/python -m ml.aerial_features.pipeline /tmp/new_fixture_input/config.json /tmp/new_fixture_dataset
```

Fixtures contain analytic signals and gradients; they are not collected terrain data or research evidence.

## Added 2026-09-25

The text above documents `pipeline.py` only. The folder's files, from the code:

| File | What it does | Status |
|---|---|---|
| `pipeline.py` | The patch/label builder described above (`build`, `interpolate_pose`, `time_series`); CLI `python -m ml.aerial_features.pipeline CONFIG OUTPUT` | current |
| `hercules_import.py` | Converts one HERCULES capture (Husky IMU and pose, drone pose and nadir frames) into `poses.csv`, `imu.csv`, `run_manifest.json` with one `world_to_pixel` homography per frame, provenance notes and a pipeline `config.json`. Its docstring lists the coordinate and IMU assumptions (NED → ENU, FRD → FLU, nadir camera). The sentence there "No real HERCULES capture has been recorded yet" is out of date. | current |
| `front_bev.py` | BEV of the Husky front camera (paper's UGV branch): `camera_world_to_pixel` (ground (E,N) → pixel homography for a gravity-aligned plane, from the camera pose in each ImageResponse), `build_front_images` (manifest entries; ground = running median of vehicle z ± 1 s + 0.389 m). Used by `scripts/build_front_dataset.py`. Verified: same 1.5 m patch from front camera and drone shows the same ground at 9/9 spots (`results/20261001_bev_vs_drone/`). | current (2026-10-01) |
| `fixture.py` | Synthetic pipeline fixtures (`domain: fixture`) for tests and `scripts/fixtures/run_fixture.py` | test support |
| `hercules_fixture.py` | Synthetic HERCULES raw-capture layout for testing `hercules_import.py` | test support |
| `hercules_generate_dataset_pilot.yaml` | "Preparation only — NOT run" config for the upstream HERCULES `generate_dataset.py`; its header cites `docs/HERCULES_PILOT_PLAN.md` and `docs/AI_HANDOFF_STAGE_REPORT.md`, now at `docs/plans/` and `docs/handoffs/` | unused |
| `tests/` | 24 fixture tests; see [tests/README.md](tests/README.md) | test |

**How it is used now.** The route pipeline does not call these modules by hand:
`scripts/build_route_dataset.py` stages each capture with `scripts/import_scripted_capture.py` (which adds
each vehicle's spawn offset and levels the ground plane, then calls the unmodified `hercules_import`), and
runs `python -m ml.aerial_features.pipeline` once on the combined config. Its settings differ from the
paper contract in `config/terrain_awareness/paper_baseline.json`: 5 m patches and a 1–15 Hz label band,
because the simulated IMU carries only about 40–55 genuine updates per second.

Interpreter: the terminal's `python3` (`~/ros2_env`, used by `tools/rae dataset`), `.venv-terrain` or
`/usr/bin/python3` — numpy and Pillow are enough. Outputs go to `datasets/<name>/`.

Related: [`../README.md`](../README.md) · [`scripts/README.md`](../../scripts/README.md) (data pipeline section) ·
[`docs/knowledge_base/data_pipeline.md`](../../docs/knowledge_base/data_pipeline.md)
