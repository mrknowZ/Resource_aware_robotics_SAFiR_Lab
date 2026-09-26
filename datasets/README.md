# Dataset organization

Store future datasets under `real/<site>/<run_id>/` and `synthetic/hercules/<environment>/<run_id>/`, with derived patches/features referenced by manifests. These are conventions, not claims that datasets exist. Keep raw recordings under existing rosbags paths or approved external storage and record hashes.

Every derived sample requires patch/run/site/platform identity, timestamp, image/pose/calibration provenance, label validity and split assignment. No repeated view or neighboring overlapping patch should leak across train/test partitions. Do not merge synthetic and real labels without an explicit experiment.

Bulk data remains excluded by default; authorize uploads and select LFS patterns deliberately. Historical ROS recordings are already in Git LFS. See ../docs/guides/DATA_MANAGEMENT.md and ../docs/status/EXPERIMENT_PROTOCOL.md.

## Added 2026-09-25

**This folder is currently empty** apart from this file and `.gitkeep`. No dataset has been written here yet.

All datasets built so far are in `results/` (built there by mistake; they stay there because their manifests hold
absolute paths — `docs/knowledge_base/README.md`). Every one of them is **simulated** HERCULES data:

| Dataset | Samples | Status |
|---|---|---|
| `results/20260924_round2_dataset/` | 120 (9 runs, 5 surfaces, Cesium) | used for the round-2 null result; `accepted: false` (2 runs < 10 samples) |
| `results/20260924_round2_dataset_by_area/` | 120 (relabelled by area) | used for the leave-one-area-out null result |
| `results/20260924_cesium10_dataset/` | 57 (10 runs, Cesium) | used for the round-1 null result; `accepted: false` |
| `results/20260924_*_attempt*/` | — | superseded builds; `..._attempt2_INVALID_clearance3.5` is INVALID (robot inside patches) |
| `results/20260921_dataset_rebuild_corrected/` | 167 (2 m patches) | exploratory; corrected registration; unverified clock mapping |
| `results/20260921_patch3m/` | 91 (3 m patches) | exploratory; no evaluation recorded |
| `results/20260921_wp5_expanded_dataset/dataset/`, `results/20260920_wp5_three_way_comparison/dataset/` | 167, 125 | misregistered by ~3 m (per-vehicle frame bug); the 125-sample set is wrongly labelled `domain: real` |
| `results/20260914_m1_m3_software_readiness/fixture_dataset/` | fixture | synthetic test fixture, not data |

See `results/README.md` for the dataset folder layout (`build_config.json`, `acceptance.json`, `imports/`,
`dataset/dataset.json`, `patches/`) and `results/INDEX.md` for all folders. New datasets from
`scripts/build_route_dataset.py` should be written here, under the naming convention above.
