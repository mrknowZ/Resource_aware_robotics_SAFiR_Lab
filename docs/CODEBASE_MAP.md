# Codebase map — start here

For any person or AI agent arriving at this repository. Read this, then
`docs/knowledge_base/README.md`, before touching code. Updated 2026-09-25.

The main pipeline below is the simulation path; the current Jackal paired-imagery repair is in
[`plans/JACKAL_METHOD_REPAIR_PLAN_2026-10-12.md`](plans/JACKAL_METHOD_REPAIR_PLAN_2026-10-12.md)
and `scripts/field/jackal_patch_study.py` (`rae jackal-study`).

**Every script** (71+, current and legacy, with interpreter and outputs) is indexed in
[`scripts/README.md`](../scripts/README.md); this map covers only the main path. The full inventory and
anomaly list is [`docs/audit/REPO_AUDIT_2026-09-25.md`](audit/REPO_AUDIT_2026-09-25.md).

## What the project does, in one line

**Since 2026-10-13 (D-017):** resource-aware off-road exploration for the Jackal. The robot picks frontiers by the
predicted area gained against time, energy, compute and terrain risk, using a UAV aerial prior and local sensing
(`plans/RESEARCH_SCOPE.md`). As of 2026-10-16, resource logging and B1/B3/B4 exploration code exist; see `ml/exploration/`, `scripts/monitoring/` and [the current audit](audit/REPOSITORY_STATUS_2026-10-16.md). Their milestone gates are not all passed. The pipeline below is the
aerial-prior component (R0), which already exists:


A drone photographs the ground ahead of a ground robot; the robot's IMU measures
how rough it was; the photo is the input, the vibration the label; models
(ResNet18, DINOv2, DINOv3) learn to predict roughness from the photo.
Reproduction of Fortin et al., ICRA 2025, in the HERCULES simulator.

## The pipeline — current entry points only

```
 1 launch sim      scripts/start_cesium_sim.py
 2 survey ground   scripts/survey_topview.py           (drone at 60 m: photo + depth)
 3 plan routes     scripts/plan_routes_from_topview.py --ground local
                   scripts/search_routes.py            (best clear straight lines)
 4 capture         scripts/run_route_session.py --placement teleport
                     └ scripts/drive_straight_capture.py   (drive + drone glide + images)
                         └ scripts/imu_logger.py            (IMU + pose, own process)
 5 build dataset   scripts/build_route_dataset.py      → datasets/<name>/
                     └ scripts/import_scripted_capture.py
                         └ ml/aerial_features/hercules_import.py  (poses, homographies)
                     └ ml/aerial_features/pipeline.py              (labels, patches)
 6 evaluate        scripts/loro_cv.py                  → results/<name>/
                     ├ ml/traversability/baseline.py   (ResNet18)
                     ├ ml/dinov2/regressor.py, ml/dinov3/regressor.py
                     └ scripts/colour_ridge_baseline.py
                   scripts/make_area_holdout_dataset.py (area-level holdout)
                   scripts/bootstrap_eval.py            (intervals; write BOOTSTRAP.md)
```

## User command — `tools/rae` (added 2026-09-25)

`rae` wraps the scripts below with the right interpreter; see [`docs/USER_GUIDE.md`](USER_GUIDE.md).
New helpers it uses (all in `scripts/`): `sim_status.py` (read-only status, crash detection), `drone_up.py`,
`husky_turn.py` (simulation only), `check_capture.py` (gates + per-segment vibration; never overwrites an
existing `check.json`), `index_records.py` (regenerates `experiments/INDEX.md`, `results/INDEX.md`).
Also current: `unreal_launcher.sh` (open UE 5.4; UE 5.2 removed 2026-10-13). `ue54_parity_probe.py` (5.4 vs 5.2 check) is historical.

## Which Python

| Work | Interpreter |
|---|---|
| simulator / RPC (capture, survey, status, check) | `/home/holetown/hercules_ws/herculesvenv/bin/python` |
| datasets, `loro_cv.py`, `bootstrap_eval.py` | `/home/holetown/ros2_env/bin/python3` (default `python3`; recorded numpy 2.2.6) |
| plots | `.venv-terrain/bin/python` |
| Graphify | `/home/holetown/.local/share/graphify-venv/bin/python` |

## Verification tools

| Script | Use |
|---|---|
| `check_homography_alignment.py` | registration check, Husky as fiducial |
| `overlay_labels_on_frames.py` | draw labels on aerial frames |
| `build_knowledge_graph.py` | Graphify build / freshness check |
| `ask_local.py` | ask the local Ollama model |

## Legacy — removed 2026-10-13

The legacy, broken and one-off simulator scripts (CityMap/Cesium era capture tools, settings-overwriting
launchers, `/cmd_vel` publishers, in-place IMU editors, `hercules_diagnostics/`, `sync_to_jackal.sh`) were removed
from the tree. The list and the reason for each are in `scripts/README.md` §7. Recover any of them with
`git checkout pre-cleanup-20261013 -- <path>`.

| Script | Note |
|---|---|
| `scripts/run_australia_simulation.sh` | **start Rural Australia (RA01)**: simulator, drone, follower, RViz, checks (`all`, `drivecheck`, `stop`, …); never touches `settings.json` |
| `drone_follow.py` | kept: the follower started by `run_australia_simulation.sh follow` (an older per-tick mode orbits the drone at 35–45° tilt) |

## Outputs — where everything goes

| Output | Folder |
|---|---|
| Captures, session logs | `experiments/` |
| Datasets | `datasets/` |
| Evaluations + `RESULTS.md` | `results/` |
| Weights | `models/` |
| Plans | `docs/plans/` |
| Problems and fixes | `docs/knowledge_base/` |

## Using Graphify (code navigation)

Graphify builds a graph of the **code** (Python/C++ ASTs; plus `AGENTS.md`). It
does not read the docs — that is what this map and the knowledge base are for.

```bash
G=/home/holetown/.local/share/graphify-venv/bin/python
$G scripts/build_knowledge_graph.py --check   # is the graph current?
$G scripts/build_knowledge_graph.py           # rebuild after code changes
```

| File in `graphify-out/` | Use |
|---|---|
| `COMPASS.md` | quick orientation: most-connected functions |
| `GRAPH_REPORT.md` | communities, entry points, detail |
| `graph.compact.txt` | grep-able node/edge list — find callers and callees |
| `wiki/` | per-community pages |
| `graph.html` | interactive view |

Graph edges can be inferred; confirm against source before acting on them.

## Multiple agents

Role definitions live in `.claude/agents/`; how to split work between them is in
`docs/agents/MULTI_AGENT_PLAYBOOK.md`. Only **one** agent may drive the simulator
at a time.
