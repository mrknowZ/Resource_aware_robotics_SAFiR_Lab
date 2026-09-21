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
