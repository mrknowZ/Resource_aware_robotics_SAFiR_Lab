# simulation/hercules/uav_husky/ — AirSim settings for the Husky + drone pair

AirSim reads its vehicles, sensors, cameras and clock from `~/Documents/AirSim/settings.json` every time
a simulation starts. This folder keeps the tracked copy of that file and some older variants.

## Contents

| File | What it is | Status |
|---|---|---|
| `config/pilot_leader_follower.json` | **The settings template.** `Husky1` (CPHusky at 0, 0, 0; IMU, GPS, LiDAR; camera `front_center`) and `Drone1` (SimpleFlight at X 3, Z −1; LiDAR; nadir camera `3`: pitch −90°, 1280 × 1280, 60° FOV). `ClockType: ScalableClock`, `ClockSpeed: 1.0`; picture-in-picture sub-windows hidden. **Byte-identical to the live `~/Documents/AirSim/settings.json` since 2026-09-25** (commit `45f8cc4`). Its `_comment_clock` and `_comment_subwindows` keys explain the two 2026-09-24 fixes. | **current** |
| `config/pilot_leader_follower.json.camera3-original-20260915T080256Z.bak` | Backup with the original camera `3` settings, 2026-09-15 (meaning taken from the file name; unverified) | history (A23) |
| `config/uav_husky_stationary.json` | Older Husky + drone template (`SteppableClock`) | legacy |
| `config/rough_terrain_visual_demo.json` | Minimal settings for the procedural demo map (`SteppableClock`, no vehicles block) | legacy |
| `tools/unreal_create_rough_demo.py` | Unreal-editor script that builds `/JackalJ100/Maps/HerculesHillyTerrainDemoV2`, a procedural rough-terrain stand-in made of engine assets only (its docstring: "not the Rural Australia Fab environment used in the paper") | legacy |

## Why the clock and sub-windows matter

- `SteppableClock` advanced 3 ms per tick, 0.80 × real time, while Unreal physics ran at 1.0 ×, so every
  timestamp ran 20 % slow against the motion. `ScalableClock` 1.0 follows real time.
- Visible sub-windows rendered three extra cameras every frame. The Husky IMU updates once per rendered
  frame, so this lowered the IMU rate. Images are requested on demand and do not need them.

Both fixes were made on 2026-09-24 in the live file only; old launchers then copied the old template back
over it. Since 2026-09-25 the template carries the fixes too
([`docs/knowledge_base/simulator.md`](../../../docs/knowledge_base/simulator.md)).

## How to use

- Normally you do nothing: the live file is already correct.
- To restore it: back up the live file, then
  `cp simulation/hercules/uav_husky/config/pilot_leader_follower.json ~/Documents/AirSim/settings.json`.
- If you change the live settings (a new camera, a new vehicle), **copy the change into the template in the
  same session** and commit it. Otherwise any old launcher that copies the template will undo it.
- Do not copy `uav_husky_stationary.json` or `rough_terrain_visual_demo.json` over the live file: they bring
  back `SteppableClock`.
- Capture scripts assume the drone spawn offset (3, 0, −1) and the camera name `3`
  (`DRONE_OFF` in `scripts/run_route_session.py`, `scripts/start_cesium_sim.py`). Changing them needs a code
  change too.

## Related

[`../README.md`](../README.md) · [`../../README.md`](../../README.md) (live settings, checkouts) ·
[`scripts/README.md`](../../../scripts/README.md) (hazard A1: scripts that copy this template)
