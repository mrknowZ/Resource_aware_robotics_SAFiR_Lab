# config/ — configuration files

Small JSON configuration files that are read by code or define a contract. Simulator settings are not
here: the AirSim settings template is in
[`simulation/hercules/uav_husky/config/`](../simulation/hercules/uav_husky/README.md).

## Contents

| Path | What it is | Used by | Status |
|---|---|---|---|
| `field/j100_0751_recording.json` | Recording contract for the real Jackal `/j100_0751` (schema 1): equipment (Jackal J100, VLP-16, D435, DJI Mini 5 Pro; IMU model "UNVERIFIED"), label band 1–30 Hz, and for each stream its candidate topic names, whether it is required and its minimum rate (IMU ≥ 40 Hz, odometry ≥ 20 Hz, LiDAR points, RGB and depth ≥ 5 Hz, TF, battery; GNSS, scan, diagnostics and `cmd_vel` optional). `cmd_vel` is **recorded only**, never published. | `scripts/field/record_outdoor.py` (default `--config`) | current for field work (dormant) |
| `terrain_awareness/paper_baseline.json` | Paper-parameter pipeline config for `ml.aerial_features.pipeline`: 1.5 m patches, 0.3 m spacing, 256 px, speed 0.1–0.5 m/s, label band 1–30 Hz, **empty `runs` list** (deliberately not runnable). | starting point in `ml/aerial_features/README.md`; **not used by the current build** | reference contract |
| `terrain_awareness/README.md` | Short note on what each future run config must pin (2026-09-14) | — | existing |
| `.gitkeep` | Leftover placeholder | — | — |

## How the current pipeline is configured instead

`scripts/build_route_dataset.py` copies its template from
`results/20260921_dataset_rebuild_corrected/build_config.json` and changes only the patch size (5 m) and the
label band (1–15 Hz). The simulated IMU gives about 40–55 genuine updates per second, so the paper's 1–30 Hz
band cannot be represented; see [`docs/status/PROJECT_STATUS_2026-09-24.md`](../docs/status/PROJECT_STATUS_2026-09-24.md)
("Deviations from the paper"). A 50 Hz IMU cannot reproduce a 1–30 Hz label band unchanged (`AGENTS.md`).

## Related

[`scripts/field/README.md`](../scripts/field/README.md) · [`ml/aerial_features/README.md`](../ml/aerial_features/README.md) ·
[`docs/guides/JACKAL_OUTDOOR_CAPTURE.md`](../docs/guides/JACKAL_OUTDOOR_CAPTURE.md)
