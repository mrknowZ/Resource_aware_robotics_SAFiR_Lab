# HANDOFF — 2026-10-14

## Verified / evidence
- **Project direction (D-017):** resource-aware off-road exploration.
  - Scope: `docs/plans/RESEARCH_SCOPE.md`. Work packages: R0–R7, staged baselines B0–B4.
  - The supervisor's input/output list is the per-frontier predictor. Flowchart:
    `docs/diagrams/11_supervisor_io_flow.png` (source `.mmd`; colours show evidence status).
- **Simulator setup (only one now):** `~/hercules_ws/UE_5.4` + `~/hercules_ws/HERCULES54`.
  - UE 5.2, its zip and the old `HERCULES` checkout were deleted. Free disk is about 81 GB after Brushify.
  - `HERCULES54` is a standalone repository on `substep-energy`, pushed to `mine`. `git status` is clean.
  - All scripts use `HERCULES54/PythonClient` and `HERCULES54/ros2/install`.
  - Live check: `rae sim australia` reached READY, and the ROS bridge published odom, LiDAR and map at 1.6 Hz.
  - Record: `docs/knowledge_base/tooling.md`.
- **Brushify installed:** 588 files, 6.0 GB, in `HERCULES54/.../Content/Brushify/`. Maps: `Woodland`, `Forest`,
  `Lake_Showcase`.
  - Fab downloads crashed the editor (`VK_ERROR_DEVICE_LOST`). Fixed with `r.Vulkan.KeepSwapChain=0`, which
    `rae unreal` now always passes.
  - Log: `~/hercules_ws/launcher_logs/20261014_165304_54_brushify_test2.log`. Record:
    `docs/knowledge_base/simulator.md`.

## Changed (commits)
- `19d5802a` scope change D-017.
- `7f112967` UE 5.2 removed from the tools.
- `a286d5a2` scripts now use HERCULES54.
- Last commit of this session: current docs updated for the removed checkout, the Brushify maps, the editor fix and
  the flowchart. Historical docs, handoffs, results and dated plans keep their old paths on purpose.

## Running / open / blockers
- The UE 5.4 editor may still be open with Brushify, from the user's session. Nothing else is running.
- The Brushify maps have not been run in the simulator. `Forest` overrides the game mode to a missing
  `BP_FirstPersonGameMode`; clear it before use. Ground roughness is unverified.
- **End date unconfirmed:** 23 Oct or 2 Nov.
- Open from R0: the D435 mount measurement, absolute battery energy, and independent-site data.

## Next gate
Start the supervisor I/O work with one output end to end. Suggested: time T and speed loss ΔV. The main gap is
true ground speed, which needs the drone-video cone track. In parallel, R1 (resource monitor) and R2 (discovered-area
definition) in HERCULES.
