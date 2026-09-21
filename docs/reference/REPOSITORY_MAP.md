# Repository organization

Existing source and evidence paths are retained to preserve launch references, bag manifests and reproducibility. Folder READMEs distinguish implemented software from planned responsibilities; no trained research model is claimed. See ../status/M1_M3_EXECUTION.md.

| Path | Responsibility | State |
| --- | --- | --- |
| `ros2_ws/src/resource_aware_bringup/` | ROS/simulator integration and frozen baseline | Existing code; inspect individual launch policy |
| `ml/data_readiness/` | Read-only bag inventory and decoded quality indicators | Implemented; no ROS publishing |
| `ml/terrain_costs/` | Proprioceptive label functions | Implemented, synthetic tests |
| `ml/aerial_features/` | Calibration/alignment and patch extraction | Offline planar pipeline implemented; calibration must be supplied |
| `ml/dinov2/` | Pinned DINOv2 feature extraction | Planned |
| `ml/dinov3/` | Pinned DINOv3 feature extraction and matched comparison | Planned |
| `ml/traversability/` | ResNet18 baseline, regression and evaluation | Implemented; fixture-only verification |
| `ml/energy/`, `ml/energy_model/`, `ml/jafar/` | Legacy reserved directories | Deferred; no implementation claimed |
| `simulation/hercules/` | Simulation assets and capture preparation | Partial integration |
| `config/terrain_awareness/` | Future versioned experiment configurations | Contract documented; no runnable configuration yet |
| `datasets/` | External/local raw and derived data by real/synthetic domain | README and manifests; bulk-data rules apply |
| `rosbags/` | Recordings and metadata | Historical recordings in LFS |
| `experiments/`, `results/` | Run evidence and derived analyses | Existing historical evidence; future field/paper runs use new IDs |
| `docs/archive/pre_dino_alignment_20260914/` | Old plans and chronology | Historical, not current operating instructions |
| `graphify-out/` | Generated structural code graph | Does not encode the full research roadmap |

Machine split: desktop owns ML/simulation; field laptop owns RViz/recording; onboard Jackal owns existing drivers. Do not copy simulation settings into robot configuration. The existing sync helper is retained but is not executed by this alignment; Git-based code checkout is the documented default.
