# Repository audit — 2026-10-10 (read-only; nothing moved or deleted)

**Project size on disk: 150 GB** (`du -xsh .`). Git tracks 4 968 files totalling 1.66 GB; the remaining ~148 GB is
untracked or git-ignored data. The previous audit (2026-09-25, `REPO_AUDIT_2026-09-25.md`) is the baseline.

## 1. Where the 150 GB is
| Folder | Size | What it is | In git? |
|---|---|---|---|
| `experiments/` | 104 GB | 642 capture folders (simulation and field) | Records yes; raw streams no |
| ↳ 447 untracked simulation captures | 69.8 GB | HERCULES captures (bev, s3, pgA–D, avoid/teleop, …) | **No: the only copy is this disk** |
| ↳ `20261007_jackal_outdoor_s3/` | 12.8 GB | 2 drone videos (hard links to `~/Downloads`), telemetry, tracks | Records only |
| ↳ `_GENUINE_STUCK_HUSKY_CAPTURES/`, `20261006_power_validation_videos/` | 8.8 GB | Evidence captures and videos | No |
| `results/` | 18 GB | Evaluations | Reports yes |
| ↳ 1 061 per-fold model checkpoints (`*.pt`) | 16.7 GB | Training by-products; the predictions are kept separately | No (ignored) |
| `datasets/` | 18 GB | 167 datasets | No (ignored) |
| ↳ `field/` | 10.1 GB | Real Jackal sessions 1–3 (tables, D435 frames) | Released on GitHub (s1–s3) |
| ↳ 160 simulation dataset variants | ~8 GB | Rebuildable from the captures | No |
| `.git/` | 8.3 GB | History 1.25 GB packed + 3.5 GB loose + **1.5 GB garbage** (interrupted operations) + 2.0 GB LFS | — |
| `rosbags/` | 1.4 GB | Early ROS bags (LFS) | Yes (LFS) |
| `_QUARANTINE_FABRICATED_DATA_20260917/` | 0.66 GB | Integrity evidence; **never delete** (AGENTS.md) | Yes |
| `models/` | 0.3 GB | Final weights | Partly |
| `.venv-terrain/` | 0.2 GB | Python env used for figures | No |
| `log/` | 0.2 GB | ROS and drone-follower logs | No |
| Code (`scripts/`, `ml/`, `ros2_ws/`, `tools/`, `simulation/`) | ~0.2 GB | Source code | Yes |

## 2. Current hierarchy
```text
resource_aware_exploration/
├── AGENTS.md, README.md                project rules, overview
├── docs/                               plans, status, knowledge_base, handoffs, audit, field, reports
├── literature/                         papers (+ extracted text)
├── ml/                                 python package: aerial_features, costmap, dinov2, dinov3, energy,
│                                       terrain_costs, traversability, data_readiness, trajectory(*)
├── scripts/                            98 top-level scripts (simulation, training, evaluation mixed)
│   ├── field/        (38)              real Jackal + drone pipeline
│   ├── aerial_demo/, dinov3_demo/, hercules_diagnostics/, tests/
├── ros2_ws/, simulation/, setup/, config/, tools/ (rae)
├── experiments/  (captures)   datasets/  (built data)   results/  (evaluations)   models/  (weights)
├── graphify-out/                       code knowledge graph
├── log/, rosbags/
├── tmp_eval/, tmp_fixture/, tmp_train/, scratch/, features/    leftovers (fixtures; cited by AGENTS.md)
└── _QUARANTINE_FABRICATED_DATA_20260917/, .agents/              evidence / history
```
(*) `ml/trajectory/` is **untracked** but imported by tracked code (see §3).

## 3. Problems found
| # | Problem | Evidence | Proposed fix |
|---|---|---|---|
| P1 | **GitHub copy is broken:** `ml/trajectory/geometry.py` is untracked but imported by `scripts/geometric_predictors.py`, `scripts/plan_multiobjective.py` and `ml/costmap/multiobjective.py` | `git status`; grep | Commit it |
| P2 | Four untracked field scripts from 2026-10-06 (`drone_lane.py`, `drone_fixture.py`, `process_drone_video.py`, `tests/test_drone_lane.py`); fixture-tested only, superseded by the 2026-10-08 pipeline | file headers | Commit as legacy, or delete |
| P3 | **70 GB of simulation captures have no backup** (untracked, only on this disk) | `git status` | Copy to an external drive |
| P4 | `.git` holds 1.5 GB of garbage and 3.5 GB of loose objects | `git count-objects -vH` | `git gc` (safe; history unchanged) |
| P5 | `scripts/` mixes simulation, training, evaluation and field code in one flat folder (98 files) | listing | See §5 |
| P6 | Untracked results files (479): oracle predictions, track rebuild files, etc. | `git status` | Commit the small text ones |

## 4. Deletion candidates (each needs the user's yes)
| # | Item | Frees | Safe? | Consequence |
|---|---|---|---|---|
| D1 | 1 050 per-fold checkpoints in `results/**/fold_*/*_tr/best.pt`, **except** the 11 cited by cost-map runs (`20260926_positive_control_eval/T_transfer_*`, fixtures) | **16.5 GB** | Yes for the reports | Out-of-fold predictions, metrics and reports stay. Re-scoring a fold needs retraining (hours). |
| D2 | `git gc --prune=now` (garbage + repack) | ~3–4 GB | Yes | None; history is identical |
| D3 | `log/drone_follow_*.log` and other ROS logs | 0.2 GB | Yes | Old debug output |
| D4 | `__pycache__/`, `.pytest_cache/` | <0.1 GB | Yes | Rebuilt automatically |
| D5 | SUPERSEDED simulation dataset variants (`datasets/*SUPERSEDED*`) | ~0.4 GB | Mostly | Referenced as history in WORKLOGs; rebuildable |
| D6 | Simulation dataset variants (160 folders) | ~8 GB | **Risky** | Results reference them by SHA-256; rebuild takes hours per dataset |
| D7 | Simulation captures (447 untracked) | up to 70 GB | **Not recommended** | Raw evidence; no other copy |
| — | **Never:** quarantine folder, `field/` real data, drone videos, final models, anything tracked | — | — | — |

## 5. Structure proposal (light-touch)
Moving tracked scripts would break hundreds of recorded commands in WORKLOGs, RESULTS and PROTOCOL files (for
example `scripts/paper_protocol_cv.py`). Recommended instead:
1. **Keep code paths as they are.** Strengthen `scripts/README.md` with sections (simulation capture / dataset
   build / training & evaluation / field-real data / tools), and mark legacy scripts.
2. **Root tidy-up:** move `scratch/`, `features/`, `tmp_eval/` and `tmp_train/` into `archive/` (untracked, cited
   nowhere). Keep `tmp_fixture/`, which AGENTS.md cites.
3. **Data hierarchy (already in place):** `experiments/` (raw) → `datasets/` (built) → `results/` (evaluated) →
   `models/` (weights). Add a `datasets/INDEX.md` marking each dataset `current / superseded / invalid`.
4. New real-data work stays under `scripts/field/` and the dated `results/2026101x_*` folders.
