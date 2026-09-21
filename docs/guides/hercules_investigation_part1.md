# HERCULES Investigation Report — Part 1: Findings

> Scope update (2026-09-14): [../plans/RESEARCH_SCOPE.md](../plans/RESEARCH_SCOPE.md) governs the active paper/DINO workstream; [../status/CURRENT_STATUS.md](../status/CURRENT_STATUS.md) distinguishes current evidence from historical notes. Earlier phase restrictions and proposed architecture below are retained as historical context, not active scope.


## 1. Executive Verdict

**READY WITH BLOCKERS**

HERCULES is a genuine, well-engineered, publicly available simulator with strong scientific relevance. Several blockers must be resolved before it can serve as the primary simulator.

## 2. What HERCULES Actually Provides

HERCULES is an open-source UE5-based simulator for heterogeneous UAV–UGV teams, developed at Georgia Tech's LunarLab. It is a fork of Cosys-AirSim (itself a UE5 fork of Microsoft AirSim).

**Confirmed capabilities:**
- Concurrent UAV + UGV in one simulation session
- Skid-steer UGV support — **includes CPHusky (Clearpath Husky) natively**
- ROS 2 wrappers: `/clock`, odometry, IMU, GPS, LiDAR (PointCloud2), RGB, depth, segmentation, TF
- Synchronized multi-modal dataset collection (KITTI-style + ROS 2 bags)
- Three photorealistic environments: desert, forest, city (kilometer-scale)
- Physics-based LWIR thermal camera, night-vision mode
- Dynamic agents and phenomena (fire, flood, wildlife)
- Passive (trajectory replay) and active (closed-loop planner) modes
- Navigation stack: OctoMap, elevation maps, kinodynamic RRT, pure-pursuit UGV controller

**Sources:**
- Paper: arXiv:2606.22756 (June 2026), submitted to IJRR
- Repository: https://github.com/lunarlab-gatech/HERCULES (5,254 commits, MIT License)
- Dataset: https://huggingface.co/datasets/GeorgiaTech/HERCULES (673 GB, CC-BY-4.0)
- Website: https://lunarlab-gatech.github.io/HERCULES-website/

## 3. Source and Implementation Availability

| Item | Status |
|------|--------|
| Source code | **Public**, MIT License, 5,254 commits |
| ROS 2 wrappers | Present under `ros2/` |
| Python client | Present with pinned requirements |
| Build scripts | `setup.sh` + `build.sh` functional |
| Environments | Blocks + DynamicObjects included; desert/forest/city require Fab marketplace |
| Dataset | 673 GB on HuggingFace |
| Documentation | `docs/` with install, settings, ROS, sensors |
| Dynamic phenomena Blueprints | **PLACEHOLDER** — roadmap says "coming soon" |
| ROMAN/DAIR-V2X experiment code | **PLACEHOLDER** — roadmap says "coming soon" |

> **WARNING:** The photorealistic environments (desert, forest, city) are NOT in the repo. They are UE Fab marketplace assets requiring separate acquisition.

## 4. Verified Dependency/Version Matrix

| Dependency | Required Version | Source |
|-----------|-----------------|--------|
| Ubuntu | **22.04 LTS** | docs/install_linux.md |
| Unreal Engine | **5.2.1** (Linux zip from Epic) | README |
| ROS 2 | **Humble** | README |
| Python | **3.10** | requirements header |
| Clang | **12** | setup.sh + build.sh |
| CMake | **≥3.12** | setup.sh |
| Vulkan | libvulkan1 + vulkan-tools | setup.sh |
| Epic Games account | **Required** for UE5 download | install docs |
| CUDA/PyTorch | **Not required** for core simulator | Confirmed |
| Git LFS | Not required | Repository doesn't use LFS |

**CUDA is NOT required** for the core simulator. UE5 uses Vulkan. CUDA/PyTorch are only for separate ML experiments.

## 5. ROS 2 Humble Compatibility

**Native ROS 2 support, tested on Humble.**

Available interfaces (from `ros_cplusplus.md`):

| Interface | Topic/Type | Available |
|-----------|-----------|-----------|
| Simulation clock | `/clock` | Yes |
| Vehicle commands | vel_cmd, car_cmd | Yes |
| Odometry | nav_msgs/Odometry | Yes |
| TF | tf2_msgs/TFMessage | Yes |
| IMU | sensor_msgs/Imu | Yes |
| GNSS/GPS | sensor_msgs/NavSatFix | Yes |
| RGB camera | sensor_msgs/Image | Yes |
| Depth | Via ImageType | Yes |
| Semantic segmentation | Via annotation system | Yes |
| LiDAR PointCloud2 | sensor_msgs/PointCloud2 | Yes |
| Instance segmentation | Custom message | Yes |

## 6. Robot and Jackal Compatibility

**Clearpath Husky: NATIVELY INCLUDED** as `CPHusky` vehicle type.

**Clearpath Jackal: NOT INCLUDED** — but Husky is a superior proxy:
- Same skid-steer kinematics, same manufacturer
- Already validated in HERCULES experiments (2× Husky in dataset)
- Physical parameters configurable via UE5 Blueprints
- Custom vehicles addable via `PawnPaths` setting

**Recommendation:** Use the included Husky. It's the project's secondary robot anyway.

## 7. Sensor Compatibility

| Required | HERCULES Equivalent | Configurable |
|----------|--------------------|-|
| VLP-16 LiDAR | 16-ch LiDAR at 20 Hz | Channels, range, resolution, rate |
| D435 RGB | RGB camera | Resolution, FOV, noise |
| D435 depth | Depth (float32 m) | Resolution, FOV |
| IMU | IMU (200–500 Hz) | Rate, noise |
| GNSS | GPS (NavSatFix) | Origin geopoint |
| Aerial RGB | UAV cameras | Same config |
| Ground-truth | pose_world_frame | Always available |

## 8. Aerial–Ground Data Capability

**This is the central requirement — HERCULES directly addresses it.**

| Capability | Status |
|-----------|--------|
| UAV + UGV in one world | Yes |
| Shared coordinate system | Yes (common world frame) |
| Synchronized observations | Yes (global clock, deterministic stepping) |
| Aerial orthographic imagery | Yes (configurable ProjectionMode) |
| Ground RGB + LiDAR | Yes |
| Ground-truth transforms | Yes |
| Semantic masks | Yes (320 classes) |
| Repeatable lighting/weather | Yes (TimeOfDay) |
| Scripted trajectories | Yes |
| KITTI + ROS 2 bag export | Yes |

## 9. Hardware/Storage Requirements

| Resource | Estimate |
|----------|----------|
| UE5 5.2.1 Linux zip | ~25–40 GB |
| HERCULES repo | ~500 MB |
| UE5 compiled project | ~50–100 GB |
| Marketplace environments | ~5–20 GB each |
| Dataset (optional) | 673 GB / 1.1 TB uncompressed |
| **Total disk** | **~100–200 GB without dataset** |
| RAM | 32+ GB recommended |
| GPU VRAM | 8+ GB, 12+ for Lumen/Nanite |

Your workstation (Threadripper, ~125 GB RAM, RTX PRO 6000-class) exceeds UE5 minimums. UE5 uses Vulkan (not CUDA) — verify with read-only `vulkaninfo`.
