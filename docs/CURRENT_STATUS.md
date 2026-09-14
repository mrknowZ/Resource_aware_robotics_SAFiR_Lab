# Current status

Updated: 2026-09-14. Scope: [UAV-assisted terrain awareness with a DINO extension](RESEARCH_SCOPE.md). Active work is M1 data readiness plus preparatory label code. Original Phase 1 remains unpassed; this is not a phase-completion announcement.

## Evidence inventory

| Area | Evidence and status |
| --- | --- |
| GitHub | Existing repository includes code, Graphify artifacts, generated assets and historical bags through LFS. Pre-alignment checkpoint: `835a57b`. |
| Frozen Gazebo baseline | Historical stationary P1-A PASS; one 1 m Nav2 action succeeded but P1-B failed its stop-confirmation safety gate. No future Gazebo work per D-012. |
| HERCULES | 2026-09-07 passive CPHusky RPC/ROS smoke test recorded `pass_with_limitations`. UAV/UGV bridge and capture configuration exist; complete stable synchronized terrain dataset not demonstrated. |
| Cesium/vehicle physics | Rendering/load checks recorded; calibrated Drone1 placement improved, Husky instability remains unresolved. See historical status and Cesium plan. |
| Labels | `ml/terrain_costs/labels.py` exists; previous record reports 23 passing synthetic tests. No field-label validation claimed. |
| Dataset/models | No verified paired field aerial dataset, ResNet18 training, DINO model training, or held-out model results here. |
| Field connection | User-supplied other-AI handover reports Humble/Fast DDS, laptop 192.168.131.100 → robot 192.168.131.1, domain 0, cpr-j100-0751 and namespace /j100_0751. This is reported evidence, not independently checked on this desktop. |
| Field sensors/RViz | Handover reports IMU and odometry 50 Hz, scan 10 Hz; battery/GNSS/TF publishers active. RViz uses odom and real time; visual confirmation pending, LiDAR queue drops noted, camera topics absent. |
| Field recording | No completed stationary bag or corresponding field artifacts imported here. No physical motion was reported by that handover. |

## Blockers and next actions

1. Validate the field recording once available, including static TF, timestamps and queue-drop impact. Preserve evidence provenance.
2. Verify the actual IMU sampling band: a 50 Hz stream cannot support the paper's full 1–30 Hz label. Document a valid adaptation or obtain suitable sampling before labels.
3. Establish aerial imagery and pose/calibration pairing; no camera or UAV source is yet verified for the field dataset.
4. Resolve HERCULES vehicle physics and assess synthetic label validity before capture claims.
5. Implement aligned patches, then compare ResNet18 with DINOv2 on the same held-out splits. Resource-aware exploration remains deferred.

The complete earlier chronology is preserved in [archived status](archive/pre_dino_alignment_20260914/CURRENT_STATUS.md). Earlier claims there that no HERCULES/ML work has started are superseded by later dated evidence. Source experiment files remain unchanged.
