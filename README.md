# UAV-Assisted Terrain Awareness with DINO Features

A drone photographs the ground ahead of a ground robot. The robot's IMU measures how rough that ground was: the
photo is the input and the vibration is the label. Models (ResNet18, DINOv2, DINOv3) learn to predict roughness
from the photo alone. This repository reproduces Fortin et al., *UAV-Assisted Self-Supervised Terrain Awareness
for Off-Road Navigation* (ICRA 2025, [arXiv:2409.18253](https://arxiv.org/abs/2409.18253)) in the HERCULES
simulator (Unreal Engine + Cosys-AirSim) and compares its ResNet18 with frozen DINOv2/DINOv3 features.
Resource-aware exploration is the longer-term goal.

**Status (2026-09-26):**
- The capture → label → train → evaluate pipeline works end to end.
- **Positive control passed:** on a simulated test track with rocks that are both felt and visible from 20 m,
  ResNet18, DINOv2 and DINOv3 all predict vibration far better than a constant. They also transfer to a
  re-arranged track, so they read the rocks, not soil colour or position.
- The earlier Cesium and road nulls came from terrain whose roughness is not visible in the images.
- It is simulation only, and there is no robust backbone ranking yet.
- Details: [docs/status/PROJECT_STATUS_2026-09-26.md](docs/status/PROJECT_STATUS_2026-09-26.md) and
  [results/INDEX.md](results/INDEX.md).
- Next: real data ([checklist](docs/plans/REAL_DATA_READINESS_CHECKLIST.md)).

## Start here

| If you want to … | Read |
|---|---|
| **run things** (simulator, drone, captures, checks, backups) | [docs/USER_GUIDE.md](docs/USER_GUIDE.md) — the `rae` command |
| understand the code and pipeline | [docs/CODEBASE_MAP.md](docs/CODEBASE_MAP.md), then [scripts/README.md](scripts/README.md) |
| understand where files belong | [docs/PROJECT_STRUCTURE.md](docs/PROJECT_STRUCTURE.md) |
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
| [ml/](ml/README.md) | Python packages: labels, aerial patches, ResNet18 baseline, DINOv2/DINOv3 regressors |
| [simulation/](simulation/README.md) | HERCULES settings, level scripts, patches, the Jackal plugin |
| [ros2_ws/](ros2_ws/README.md) | ROS 2 packages (field robot integration) |
| [experiments/](experiments/README.md) | captures and sessions; raw streams stay local, record files are tracked |
| [results/](results/README.md) | evaluations, `RESULTS.md` write-ups, figures; some historical datasets remain here |
| [datasets/](datasets/README.md), [models/](models/README.md) | datasets and weights (not in git) |
| [rosbags/](rosbags/README.md) | field recordings (Git LFS) |
| [docs/](docs/README.md) | guide, codebase map, knowledge base, plans, status, audit |
| [literature/](literature/README.md) | the target paper and related-work notes |
| `_QUARANTINE_FABRICATED_DATA_20260917/` | permanent record of fabricated data from a past AI session; **never use or delete** |

**Outside the repository:**
- engines: `~/hercules_ws/UE_5.2`, `~/hercules_ws/UE_5.4`;
- simulator code: `~/hercules_ws/HERCULES` (UE 5.2, branch `main`) and `~/hercules_ws/HERCULES54` (UE 5.4
  worktree, branch `ue54`). Never switch branches inside the 5.2 checkout: it overwrites git-ignored project files;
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
