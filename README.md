# Resource-Aware Off-Road Exploration (Jackal + UAV prior)

A Clearpath Jackal explores off-road terrain. The goal is to discover as much area as possible for the time,
battery energy and onboard compute it spends, without taking unsafe terrain risk. A drone's top-down view gives a
long-range terrain prior, and the robot's LiDAR, camera and IMU decide what is safe close by. For each candidate
frontier, a predictor estimates **time, energy, discovered area, traversability and risk** from the aerial view and
the planned trajectory (the supervisor's input/output list,
[docs/field/PAPER_INPUTS_OUTPUTS.md](docs/field/PAPER_INPUTS_OUTPUTS.md)). A classical utility then picks the next
frontier, under a hard risk gate and a return-energy reserve.

Scope: [docs/plans/RESEARCH_SCOPE.md](docs/plans/RESEARCH_SCOPE.md) (decision D-017, 2026-10-13).
Work packages: [docs/plans/PROJECT_PLAN.md](docs/plans/PROJECT_PLAN.md).

**Status (2026-10-13):**
- **Done, reused as the aerial-prior component:** a reproduction of Fortin et al., *UAV-Assisted Self-Supervised
  Terrain Awareness* (ICRA 2025, [arXiv:2409.18253](https://arxiv.org/abs/2409.18253)), with a comparison of
  ResNet18, DINOv2 and DINOv3:
  - In simulation (HERCULES) the paper's main claim reproduced.
  - On real Jackal + drone data, the models predict the surface type and nothing finer.
  - There is no robust backbone ranking.
  - Evidence: [results/INDEX.md](results/INDEX.md) and
    [docs/SAFIR_MASTER_EXECUTION_PLAN.md](docs/SAFIR_MASTER_EXECUTION_PLAN.md).
- **Partial:**
  - trajectory-outcome heads (simulation time, stall and area gates failed);
  - battery energy (relative energy is valid, absolute scale is not);
  - offline cost maps and a fail-closed feasibility gate (`ml/costmap/`).
- **Not started:** the resource monitor, frontier detection, the frontier explorer, degraded modes, and the
  B0–B4 ablation.
- **Next:** R1 (resource monitor) and R2 (map and discovered-area definition) in HERCULES.

## Start here

| If you want to … | Read |
|---|---|
| **run things** (simulator, drone, captures, checks, backups) | [docs/USER_GUIDE.md](docs/USER_GUIDE.md) — the `rae` command |
| understand the code and pipeline | [docs/CODEBASE_MAP.md](docs/CODEBASE_MAP.md), then [scripts/README.md](scripts/README.md) |
| avoid re-solving a solved problem | [docs/knowledge_base/](docs/knowledge_base/README.md) |
| see what has been captured / concluded | [experiments/INDEX.md](experiments/INDEX.md), [results/INDEX.md](results/INDEX.md) |
| see plans and decisions | [docs/plans/](docs/plans/), [docs/audit/](docs/audit/) (repository audit and clean-up decisions) |
| work as an AI agent | [AGENTS.md](AGENTS.md) (binding rules, including Research Integrity) and [.claude/agents/](.claude/agents/) |

## Quick start (`rae`)

`rae` is one command for everyday tasks. It prints every underlying command before running it.

```bash
rae help                     # all commands
rae status                   # is Unreal running? are the simulator ports open? where are the robots?
rae unreal 54                # open the UE 5.4 editor on our project (Fab, Rural Australia)
rae drone up --agl 20        # simulation only
rae survey road --alt 60     # 60 m top-down photo of the area → experiments/<date>_road_survey/
rae capture --heading -48 --distance 22 --agl 20 --tag ra01_run   # drive + drone + IMU → experiments/
rae check experiments/<capture> --segments asphalt=1:7,gravel=9:21
rae index                    # regenerate experiments/INDEX.md and results/INDEX.md
rae backup "what changed and why"   # commit tracked changes + small capture records; push
rae backup "msg" -- path/to/new_file  # new code/docs files must be named explicitly
```

## Repository layout

| Folder | Holds |
|---|---|
| [scripts/](scripts/README.md) | every runnable script, grouped by purpose (current vs legacy marked) |
| [tools/](tools/README.md) | `rae`, the user command |
| [ml/](ml/README.md) | ROS-free Python: labels, aerial patches, ResNet18/DINOv2/DINOv3 regressors, cost maps, energy |
| [simulation/](simulation/README.md) | HERCULES settings, level scripts, patches, the Jackal plugin |
| [ros2_ws/](ros2_ws/README.md) | ROS 2 packages (field integration; future `resource_monitor`, `frontier_detector`, planner) |
| [experiments/](experiments/README.md) | captures and sessions; raw streams stay local, record files are tracked |
| [results/](results/README.md) | evaluations, `RESULTS.md` write-ups, figures; some historical datasets remain here |
| [datasets/](datasets/README.md), [models/](models/README.md) | datasets and weights (not in git) |
| [rosbags/](rosbags/README.md) | field recordings (Git LFS) |
| [docs/](docs/README.md) | guide, codebase map, knowledge base, plans, status, audit |
| [literature/](literature/README.md) | the target paper and related-work notes |
| `_QUARANTINE_FABRICATED_DATA_20260917/` | permanent record of fabricated data from a past AI session; **never use or delete** |

**Outside the repository:**
- engine: `~/hercules_ws/UE_5.4`. UE 5.2 and the old `~/hercules_ws/HERCULES` checkout were removed on 2026-10-13;
- simulator code: `~/hercules_ws/HERCULES54`.
  - It is a standalone git repository (fork `github.com/mrknowZ/HERCULES`, remote `mine`), on branch
    `substep-energy`, which is `ue54` plus the wheel-energy commits.
  - It holds the Unreal project `Unreal/Environments/Blocks`, the Python client `PythonClient/` and the ROS bridge
    `ros2/install/`.
  - Never `git switch` in it while the simulator is in use: it overwrites git-ignored project files;
- live simulator settings: `~/Documents/AirSim/settings.json`. It equals
  `simulation/hercules/uav_husky/config/pilot_leader_follower.json`; change both together.

## Checkout

```bash
GIT_LFS_SKIP_SMUDGE=1 git clone https://github.com/mrknowZ/Resource_aware_robotics_SAFiR_Lab.git
cd Resource_aware_robotics_SAFiR_Lab      # run `git lfs pull` only if historical recordings are needed
```

Target: Ubuntu 22.04, ROS 2 Humble, Python 3.10. Which Python runs what is listed in
[docs/knowledge_base/tooling.md](docs/knowledge_base/tooling.md).

## Safety and integrity

Read [AGENTS.md](AGENTS.md):
- Never automatically command a physical robot. The simulator may be controlled automatically.
- Never fabricate data, and never report a null or invalid result as a success.
- Keep simulated and real data separate.

Some legacy scripts are hazardous: they kill every editor, publish `/cmd_vel`, run `git add .`, or sync 22 GB to
the robot. They are listed with warnings in [scripts/README.md](scripts/README.md) and
[docs/audit/CLEANUP_REPORT_2026-09-25.md](docs/audit/CLEANUP_REPORT_2026-09-25.md).

## Repository navigation (2026-10-16)

Start with [the folder guide](docs/STRUCTURE.md), [complete source index](docs/audit/SOURCE_INDEX.md), and [current audit/status](docs/audit/REPOSITORY_STATUS_2026-10-16.md). Regenerate the source index with `rae structure --write`.
