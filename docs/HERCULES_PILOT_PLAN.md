# HERCULES synchronized UAV–UGV capture pilot

The capture pilot is now a supporting component of the immediate [paper/DINO workstream](RESEARCH_SCOPE.md), rather than an optional stretch goal. The earlier plan was approved on 2026-09-10 according to the status record; label utilities and pilot configuration were subsequently added. End-to-end validated capture remains incomplete.

## Current assets

- `simulation/hercules/uav_husky/config/pilot_leader_follower.json`
- Existing HERCULES ROS bridge/camera/controller adapters in `resource_aware_bringup`
- `ml/terrain_costs/labels.py` for offline Mz/Momega calculation

## Next deliverable

One bounded, reproducible synchronized capture with vehicle pose, IMU, nadir imagery, calibration and a complete manifest. Verify stable vehicle physics first. Validate actual timestamp spacing and sensor rates rather than assuming a clock configuration enforces them. Preserve the existing pilot settings until evidence warrants changes.

Keep CPHusky synthetic results distinct from Jackal results. Assess label response on terrain before treating synthetic dynamics as meaningful. Mp is omitted without measured current/voltage. Keep real and synthetic data/splits separate.

Visible Unreal/RViz supervision remains required for simulated motion. Physical motion is outside this pilot. This update runs no simulator or controller.

The [approved pilot's detailed design and earlier decisions](archive/pre_dino_alignment_20260914/HERCULES_PILOT_PLAN.md) remain reference material. Current scope and evidence above supersede its stale 'awaiting sign-off' header.
