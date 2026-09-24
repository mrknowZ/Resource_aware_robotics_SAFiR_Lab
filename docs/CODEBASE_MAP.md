# Codebase map — start here

For any person or AI agent arriving at this repository. Read this, then
`docs/knowledge_base/README.md`, before touching code. Updated 2026-09-24.

## What the project does, in one line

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

## Verification tools

| Script | Use |
|---|---|
| `check_homography_alignment.py` | registration check, Husky as fiducial |
| `overlay_labels_on_frames.py` | draw labels on aerial frames |
| `split_capture_clean_segments.py`, `trim_to_clean_segment.py`, `dedupe_imu.py` | older IMU clean-up (pre-resampling) |
| `build_knowledge_graph.py` | Graphify build / freshness check |
| `ask_local.py` | ask the local Ollama model |

## Legacy — do not use for new captures

| Script | Why not |
|---|---|
| `hold_until_cesium_ground.py`, `pin_until_ground.py` | pausing stops Cesium streaming; use `start_cesium_sim.py` |
| `drone_follow.py` | per-tick velocity loop orbits the drone at 35–45° tilt |
| `autonomous_avoid_capture.py`, `hercules_obstacle_avoid_drive.py`, `reactive_nav.py` | LiDAR segfaults on foliage |
| `run_corridor_session.py`, `capture_landscape_runs.py` | superseded by `run_route_session.py` |
| `telemetry_dashboard.py` | tight RPC polling slows the sim; "Refresh Map" teleports the drone |
| `record_human_drive.py`, `record_manual_drive_capture.py` | manual-drive recorders; fine for human driving, not the route pipeline |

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
