# setup/ — one-time install and build scripts (2026-09-03)

Shell scripts written when HERCULES was first installed on this desktop (2026-09-03). The simulator is now
installed and working, so these are **historical**. Several have side effects you would not expect from
their names; read the warnings before running any of them.

## Contents

| File | What it does (from the source) | Status | Warning |
|---|---|---|---|
| `check_deps.sh` | Prints `vulkaninfo --summary`, free disk space, the clang-12 package, `nvidia-smi` GPU info and the cmake version | keep; read-only | — |
| `install_hercules.sh` | "Gate H1": **`git add .`**, `git commit`, tag `gazebo_freeze_v1` (the tag already exists); then `sudo apt-get install` of clang-12, Vulkan, build tools; then clones upstream HERCULES into `~/hercules_ws/HERCULES` | historical | **Hazard A4.** `git add .` stages every untracked, non-ignored file in the repository (work in progress, record files) and commits it. The 2026-09-25 ignore rules now exclude raw capture streams, but do not run this script. |
| `build_hercules.sh` | Unzips UE 5.2.1 into `~/hercules_ws/UE_5.2` if needed, then runs HERCULES `setup.sh` and **`build.sh`** | historical | **Hazard A5.** A rebuild can lose the GFrameCounter kinematics guard, and captures then look healthy but are worthless. After any build, run the check in [`simulation/hercules/patches/README.md`](../simulation/hercules/patches/README.md) (both counts must be `1`). |
| `build_fix_conda.sh` | Strips conda/miniforge from `PATH`, **deletes** `build/hercules-ros2` and `install/hercules-ros2` in `~/hercules_ws/HERCULES54/ros2` (path updated 2026-10-13), runs `colcon build` there, and on success runs **`bash start_hercules.sh`** | historical | `start_hercules.sh` copies the settings template over the live AirSim settings (hazard A1; harmless since 2026-09-25 because the two files are identical) and opens UE 5.2 on `/Game/CityMapCalibrated`. |
| `install_cesium.sh` | Downloads Cesium for Unreal v2.11.1 for UE 5.2 into the 5.2 project's `Plugins/` if absent | historical | The UE 5.4 project uses its own Cesium 2.21.1 (`docs/plans/UE54_UPGRADE_PLAN.md`). |
| `install_gemini_cli.sh` | `sudo apt-get remove libnode-dev`, fixes apt, installs Node.js and `@google/gemini-cli` globally | unrelated to the research | Changes system packages; ask the user. |

Interpreter: bash. Several call `sudo`.

## What to use instead

- Check the machine: `bash setup/check_deps.sh` (safe).
- Open Unreal / start the simulator: `tools/rae unreal 54`, `tools/rae sim start` — see
  [`docs/USER_GUIDE.md`](../docs/USER_GUIDE.md) and [`simulation/README.md`](../simulation/README.md).
- Engine and checkout already exist: `~/hercules_ws/UE_5.4` and `~/hercules_ws/HERCULES54` (standalone repository,
  branch `substep-energy`). UE 5.2 and the 5.2 `HERCULES` checkout were removed on 2026-10-13, so
  `build_hercules.sh` and `install_cesium.sh` point at paths that no longer exist.
- Rebuild from scratch on a new machine: follow `docs/plans/UE54_UPGRADE_PLAN.md` and the patch README
  rather than these scripts; the fork `github.com/mrknowZ/HERCULES` already carries the local fixes.

## Related

[`docs/audit/REPO_AUDIT_2026-09-25.md`](../docs/audit/REPO_AUDIT_2026-09-25.md) §7 and A4/A5 ·
[`docs/guides/AI_HERCULES_SETUP_GUIDE.md`](../docs/guides/AI_HERCULES_SETUP_GUIDE.md) (historical setup notes) ·
[`scripts/README.md`](../scripts/README.md) (hazard list)
