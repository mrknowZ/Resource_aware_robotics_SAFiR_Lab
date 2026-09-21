# Phase 1 Environment Audit

> Scope update (2026-09-14): [../plans/RESEARCH_SCOPE.md](../plans/RESEARCH_SCOPE.md) governs the active paper/DINO workstream; [CURRENT_STATUS.md](CURRENT_STATUS.md) distinguishes current evidence from historical notes. Earlier phase restrictions and proposed architecture below are retained as historical context, not active scope.


Audit date: 2026-08-26 10:33 EDT  
Git commit: `be4c7a6973f164ef05c2bc840db0d38de815054e`  
Host: `holetown-desktop`  
Scope: read-only workstation audit for Phase 1

## Audit Constraints

- No packages, drivers, firmware, settings, or environment configuration were changed.
- `sudo` was not used.
- `nvcc` was not run.
- During the original workstation audit, no ROS nodes, simulator, or physical-robot commands were started.
- `nvidia-smi` was the only GPU-related command run, as explicitly authorized for this audit.

## Executive Summary

The CPU-side Phase 1 robotics baseline is largely present: Ubuntu 22.04, ROS 2 Humble, colcon, rosdep, Nav2, SLAM Toolbox, Clearpath packages, Gazebo, and `ros_gz` are installed. Python matches the project's Python 3.10 target, and 371 GB of disk space remains available.

At the time of the original workstation audit, the current process was not a clean ROS environment. It inherited two Project-Zero overlays that shadowed the packaged Clearpath installation, and the machine contained both Gazebo Fortress-era and Gazebo Harmonic components. The later clean-shell validation and smoke test below isolate the packaged stack and select Fortress for this baseline.

No GPU compatibility conclusion can be made. `nvidia-smi` failed, and no further GPU investigation was performed.

## Detailed Inventory

| # | Check | Observed result | Audit status |
|---:|---|---|---|
| 1 | Ubuntu version | Ubuntu 22.04.5 LTS (Jammy Jellyfish) | Compatible with the project target |
| 2 | Kernel version | `6.8.0-138-generic`, x86_64 | Compatible Ubuntu 22.04 HWE kernel |
| 3 | ROS distribution | ROS 2 Humble; `ROS_DISTRO=humble`, `ROS_VERSION=2` | Compatible |
| 4 | ROS installation path | `ros2` resolves to `/opt/ros/humble/bin/ros2`; ROS desktop, base, and core metapackages are installed | Compatible, but overlays affect some package resolution |
| 5 | colcon | `/usr/bin/colcon`; core `0.21.0`; common extensions `0.3.0` | Available |
| 6 | rosdep | `/usr/bin/rosdep`; version `0.26.0`; default source list and user cache exist; resolving `rclpy` succeeds | Available and initialized |
| 7 | Nav2 | `ros-humble-navigation2` and the Nav2 package set, version `1.1.20` | Installed and resolves from `/opt/ros/humble` |
| 8 | SLAM Toolbox | `ros-humble-slam-toolbox` version `2.6.10` | Installed and resolves from `/opt/ros/humble` |
| 9 | Clearpath ROS packages | Clearpath common/control/description `1.3.11`; config/simulator/Gazebo packages `1.3.3`; Nav2 demos `1.0.0` | Installed, but current shell shadows them with Project-Zero builds |
| 10 | Gazebo | `/usr/bin/gz`; Gazebo Harmonic metapackage installed; `gz sim` reports `8.15.0`; `ign gazebo` reports Fortress `6.18.0` | Installed with a possible generation-selection conflict |
| 11 | `ros_gz` | Metapackage, bridge, image, interfaces, sim, and demos version `0.244.25` | Installed; packaged Humble build depends on Fortress libraries |
| 12 | Python version | Python `3.10.12`; active executable `/home/holetown/ros2_env/bin/python3`; base prefix `/usr` | Compatible version; environment layering needs attention |
| 13 | Disk space | ext4 root/workspace filesystem: 1.9 TB total, 1.4 TB used, 371 GB available, 80% used | Adequate free capacity, but usage is already high |
| 14 | ROS environment variables | Humble variables are set, but AMENT/COLCON/CMake/Python/Gazebo paths contain Project-Zero entries | Conflict in the current process |

`dpkg --audit` produced no output, so no broken or partially installed Debian packages were reported.

## ROS Environment Snapshot

Core values:

```text
ROS_DISTRO=humble
ROS_VERSION=2
ROS_PYTHON_VERSION=3
ROS_DOMAIN_ID=0
ROS_LOCALHOST_ONLY=0
RMW_IMPLEMENTATION=rmw_fastrtps_cpp
```

Overlay-related values, abbreviated where they contain many package-specific entries:

```text
AMENT_PREFIX_PATH=/home/holetown/ali/Project-Zero/install/...:/home/holetown/Project-Zero/install/...:/opt/ros/humble
COLCON_PREFIX_PATH=/home/holetown/ali/Project-Zero/install:/home/holetown/Project-Zero/install
CMAKE_PREFIX_PATH=/home/holetown/ali/Project-Zero/install/...:/home/holetown/Project-Zero/install/...
PYTHONPATH=/home/holetown/ali/Project-Zero/build/...:/home/holetown/ali/Project-Zero/install/...:/home/holetown/Project-Zero/install/...:/opt/ros/humble/...
GZ_SIM_RESOURCE_PATH=:/home/holetown/ali/Project-Zero/install/share:/opt/ros/humble/share
IGN_GAZEBO_RESOURCE_PATH=:/home/holetown/ali/Project-Zero/install/share:/opt/ros/humble/share
```

Package resolution in the audited process:

| Package | Active prefix | Active version where checked |
|---|---|---:|
| `nav2_bringup` | `/opt/ros/humble` | `1.1.20` Debian package set |
| `slam_toolbox` | `/opt/ros/humble` | `2.6.10` |
| `ros_gz_sim` | `/opt/ros/humble` | `0.244.25` Debian package set |
| `clearpath_simulator` | `/home/holetown/ali/Project-Zero/install/clearpath_simulator` | `2.9.3` |
| `clearpath_gz` | `/home/holetown/ali/Project-Zero/install/clearpath_gz` | `2.9.3` |
| `clearpath_nav2_demos` | `/home/holetown/ali/Project-Zero/install/clearpath_nav2_demos` | `2.8.0` |

The repository's `ros2_ws/` and `ros2_ws/src/` directories exist, but `ros2_ws/install/` is absent. Therefore, this repository has not yet produced or sourced its own local workspace overlay.

## GPU Record

`nvidia-smi` exited with status 9 and reported:

```text
NVIDIA-SMI has failed because it couldn't communicate with the NVIDIA driver.
```

This does not establish whether GPU hardware or a particular GPU component is missing. Per the audit constraints, no other GPU command was run and no GPU diagnosis or change was attempted.

## A. Compatible

- Ubuntu 22.04.5 LTS matches the declared Ubuntu 22.04 target.
- ROS 2 Humble is installed under `/opt/ros/humble` with desktop, base, and core metapackages.
- Python 3.10.12 matches the declared Python 3.10 target.
- colcon and its common extensions are installed.
- rosdep is installed, initialized, and can resolve a Humble dependency.
- Nav2 1.1.20 and SLAM Toolbox 2.6.10 are installed.
- The Clearpath common, control, description, simulator, Gazebo, visualization, and Nav2 demo packages are installed as Humble Debian packages.
- The `ros_gz` metapackage, bridge, simulator integration, image tools, interfaces, and demos are installed.
- Gazebo Sim is installed.
- Debian package state reports no incomplete or broken packages.
- Available disk capacity is sufficient for the immediate baseline work.

## B. Missing

- No required package from the requested ROS/Nav2/SLAM/Clearpath/`ros_gz` audit list was found missing.
- The repository-local `ros2_ws/install/` result is absent, so the local Phase 1 workspace has not yet been built.
- Gazebo Classic's `gazebo` executable is absent, but it is not classified as a required missing component because the installed Clearpath stack uses Gazebo Sim.
- A usable GPU status was not obtained from `nvidia-smi`; this is undetermined rather than proof that GPU hardware is missing.

## C. Possible Conflicts

1. **Inherited Project-Zero overlays:** The current process contains both `/home/holetown/ali/Project-Zero/install` and `/home/holetown/Project-Zero/install`. Clearpath packages resolve from the first overlay rather than `/opt/ros/humble`. This can make builds and simulation results depend on unrelated workspace artifacts.
2. **Packaged versus overlaid Clearpath versions:** Installed Debian versions (`1.3.x` and Nav2 demos `1.0.0`) are shadowed by active Project-Zero versions (`2.9.3` and Nav2 demos `2.8.0`). Mixing headers, Python modules, resources, and shared libraries from these sources may produce non-reproducible behavior.
3. **Two Gazebo generations:** `ign gazebo` selects Fortress 6.18.0, while `gz sim` selects Harmonic 8.15.0. The installed Humble `ros_gz_sim` package depends on Fortress libraries. A launcher invoking the unintended command generation could select an incompatible simulator/library set.
4. **Python environment layering:** Both `CONDA_PREFIX=/home/holetown/miniforge3` and `VIRTUAL_ENV=/home/holetown/ros2_env` are set. The ROS virtual environment is first on `PATH`, while Conda remains marked active. Interactive Python package resolution could differ from ROS entry points that use `/usr/bin/python3`.
5. **Disk utilization:** The filesystem has substantial free space, but it is already 80% used. Large simulation assets, bags, and experiment results could create later capacity pressure.
6. **GPU status unavailable:** `nvidia-smi` could not communicate with the NVIDIA driver. This was recorded only; it was not investigated.

The current `.bashrc` no longer automatically sources Project-Zero, so the overlay evidence is consistent with a stale environment inherited by the already-running IDE/Codex process.

## Original Audit Recommendation (Superseded)

The original audit recommended a clean ROS-only shell comparison. That read-only comparison is now recorded below; GPU work remains deferred pending explicit approval.

# Clean Shell Validation

Validation date: 2026-08-26 11:54 EDT  
Scope: read-only ROS 2 Humble and Clearpath package-availability comparison  
Launch status: no ROS nodes, simulator, HERCULES process, navigation goal, or physical-robot command was started

The comparison shell was created with an empty environment using `/bin/bash --noprofile --norc`. It retained only minimal identity, locale, terminal, and system `PATH` values, then sourced `/opt/ros/humble/setup.bash`. No startup file was changed. No package, GPU/CUDA, storage, simulator, or robot configuration was modified; only the requested read-only OS, ROS package, and executable checks were performed.

## Operating System

| Check | Result |
|---|---|
| Ubuntu | Ubuntu 22.04.5 LTS (Jammy Jellyfish) |
| Kernel | `6.8.0-138-generic`, x86_64 |
| Declared current shell | `SHELL=/bin/bash` |
| Executing current shell | Bash `5.1.16(1)-release`; non-login shell |
| Comparison shell | `/bin/bash --noprofile --norc`; non-login shell with an initially empty environment |
| Current Python | Python `3.10.12`; `/home/holetown/ros2_env/bin/python3`; `sys.prefix=/home/holetown/ros2_env`; `sys.base_prefix=/usr` |
| Current environment managers | `CONDA_DEFAULT_ENV=base`, `CONDA_PREFIX=/home/holetown/miniforge3`, and `VIRTUAL_ENV=/home/holetown/ros2_env` are all set |
| Clean-shell Python | Python `3.10.12`; `/usr/bin/python3`; `sys.prefix=/usr`; `sys.base_prefix=/usr` |
| Clean environment managers | Conda and `VIRTUAL_ENV` variables are unset |

## ROS 2 Humble

### Core environment and tools

| Check | Current inherited shell | Clean Humble-only shell |
|---|---|---|
| `ROS_DISTRO` | `humble` | `humble` |
| `ROS_VERSION` | `2` | `2` |
| `ROS_PYTHON_VERSION` | `3` | `3` |
| `AMENT_PREFIX_PATH` | 23 components: 18 from `/home/holetown/ali/Project-Zero/install`, 4 from `/home/holetown/Project-Zero/install`, then `/opt/ros/humble` | `/opt/ros/humble` |
| `COLCON_PREFIX_PATH` | `/home/holetown/ali/Project-Zero/install:/home/holetown/Project-Zero/install` | Unset |
| `CMAKE_PREFIX_PATH` | 19 Project-Zero components; no `/opt/ros/humble` component | Unset |
| `PYTHONPATH` | 11 components from both Project-Zero trees and `/opt/ros/humble` | `/opt/ros/humble/lib/python3.10/site-packages:/opt/ros/humble/local/lib/python3.10/dist-packages` |
| `which ros2` | `/opt/ros/humble/bin/ros2` | `/opt/ros/humble/bin/ros2` |
| ROS installation prefix | `ros2cli` and `rclpy` resolve to `/opt/ros/humble` | `ros2cli` and `rclpy` resolve to `/opt/ros/humble` |
| `colcon` | `/usr/bin/colcon`; core package `0.21.0`, common extensions `0.3.0` | `/usr/bin/colcon`; available |
| `rosdep` | `/usr/bin/rosdep`; `0.26.0`; resolves `rclpy` | `/usr/bin/rosdep`; `0.26.0`; resolves `rclpy` |

The current shell's path-variable component ordering was checked directly. Its first ROS package search locations are Project-Zero overlays, whereas the clean shell has only the packaged Humble prefix. `COLCON_PREFIX_PATH` and `CMAKE_PREFIX_PATH` being unset in the clean base-install shell is normal; no local workspace was sourced.

### Clean-shell package resolution

Every requested ROS package resolved successfully after sourcing only `/opt/ros/humble/setup.bash`:

| Package | Clean prefix | Manifest version | Package executables |
|---|---|---:|---|
| `nav2_bringup` | `/opt/ros/humble` | `1.1.20` | None reported; launch/configuration package |
| `navigation2` | `/opt/ros/humble` | `1.1.20` | None reported; metapackage |
| `slam_toolbox` | `/opt/ros/humble` | `2.6.10` | Five SLAM/localization executables reported |
| `clearpath_gz` | `/opt/ros/humble` | `1.3.3` | None reported; launch/integration package |
| `clearpath_simulator` | `/opt/ros/humble` | `1.3.3` | None reported; simulator metapackage |
| `clearpath_nav2_demos` | `/opt/ros/humble` | `1.0.0` | None reported; launch/configuration package |
| `clearpath_viz` | `/opt/ros/humble` | `1.2.1` | None reported; visualization resources package |
| `ros_gz` | `/opt/ros/humble` | `0.244.25` | None reported; metapackage |
| `ros_gz_bridge` | `/opt/ros/humble` | `0.244.25` | Bridge executables reported |
| `ros_gz_sim` | `/opt/ros/humble` | `0.244.25` | `create` executable and test executables reported |

All corresponding requested Debian packages reported state `ii` where a direct package exists. No installation or repair was attempted.

## Clearpath Stack

The Clearpath package set passes the clean-shell availability check. The result differs materially from the inherited shell:

| Package | Current inherited shell | Clean Humble-only shell |
|---|---|---|
| `clearpath_gz` | `/home/holetown/ali/Project-Zero/install/clearpath_gz`, version `2.9.3` | `/opt/ros/humble`, version `1.3.3` |
| `clearpath_simulator` | `/home/holetown/ali/Project-Zero/install/clearpath_simulator`, version `2.9.3` | `/opt/ros/humble`, version `1.3.3` |
| `clearpath_nav2_demos` | `/home/holetown/ali/Project-Zero/install/clearpath_nav2_demos`, version `2.8.0` | `/opt/ros/humble`, version `1.0.0` |
| `clearpath_viz` | `/opt/ros/humble`, version `1.2.1` | `/opt/ros/humble`, version `1.2.1` |

This is a package-resolution pass, not a simulator-launch pass. The absence of direct executables for these launch, resource, and metapackages is not treated as a failure because their prefixes and manifests resolve successfully.

## Nav2 / SLAM

- `nav2_bringup` and `navigation2` both resolve from `/opt/ros/humble` at version `1.1.20` in both shells.
- `slam_toolbox` resolves from `/opt/ros/humble` at version `2.6.10` in both shells.
- `slam_toolbox` reports `async_slam_toolbox_node`, `localization_slam_toolbox_node`, `map_and_localization_slam_toolbox_node`, `merge_maps_kinematic`, and `sync_slam_toolbox_node`.
- Nav2 and SLAM Toolbox pass package-availability validation. No node, lifecycle transition, map, navigation goal, or robot interface was exercised.

## Gazebo / ros_gz

| Check | Current inherited shell | Clean Humble-only shell |
|---|---|---|
| `gz` executable | `/usr/bin/gz` | `/usr/bin/gz` |
| `gz sim --versions` | Gazebo Sim `8.15.0` | Gazebo Sim `8.15.0` |
| `ign` executable | `/usr/bin/ign` | `/usr/bin/ign` |
| `ign gazebo --versions` | Gazebo Fortress `6.18.0` | Gazebo Fortress `6.18.0` |
| `ros_gz` | `/opt/ros/humble`, version `0.244.25` | `/opt/ros/humble`, version `0.244.25` |
| `ros_gz_bridge` | `/opt/ros/humble`; bridge executables available | `/opt/ros/humble`; bridge executables available |
| `ros_gz_sim` | `/opt/ros/humble`; `create` available | `/opt/ros/humble`; `create` available |

During the clean-shell validation, Gazebo and `ros_gz` passed executable/package availability checks. Both Fortress and Harmonic were visible, so package presence alone did not establish which generation the Clearpath launch path would select; simulation had not yet been launched. The smoke test below resolves that question.

## Current Shell vs Clean Shell

| Contamination indicator | Current inherited shell | Clean Humble-only shell |
|---|---|---|
| Conda | Base environment marked active | None |
| Python venv | `/home/holetown/ros2_env` active | None |
| `/home/holetown/ali/Project-Zero` overlay | Present in AMENT, COLCON, CMake, Python, and Gazebo resource paths | None |
| `/home/holetown/Project-Zero` overlay | Present in AMENT, COLCON, CMake, and Python paths | None |
| Repository workspace overlay | None; this repository has no `ros2_ws/install/` | None |
| `IGN_GAZEBO_RESOURCE_PATH` | Starts with an empty component, then Project-Zero and `/opt/ros/humble/share` | Unset |
| `GZ_SIM_RESOURCE_PATH` | Starts with an empty component, then Project-Zero and `/opt/ros/humble/share` | Unset |
| Classic `GAZEBO_*` path variables | Unset | Unset |
| Clearpath package source | Mostly Project-Zero overlay | `/opt/ros/humble` Debian installation |

The current inherited shell is classified **HIGH** contamination because multiple independent layers alter Python and ROS package discovery and demonstrably change which Clearpath versions are selected. The clean comparison shell is classified **NONE** because its contamination scan found no Conda, venv, `ros2_env`, Project-Zero, old-workspace, Gazebo/Ignition path, stale AMENT, stale CMake, or non-Humble `PYTHONPATH` entry.

## Compatible

- Ubuntu 22.04.5, kernel 6.8, ROS 2 Humble, and Python 3.10.12 match the declared Phase 1 software target.
- `ros2`, colcon, and rosdep work in the isolated ROS-only shell.
- Every requested Nav2, SLAM Toolbox, Clearpath, and `ros_gz` package resolves from `/opt/ros/humble` in that shell.
- The required SLAM and ROS-Gazebo bridge/simulator executables are discoverable.
- Both installed Gazebo command families return their versions without launching simulation.

## Missing

- None of the requested ROS, Clearpath, Nav2, SLAM Toolbox, Gazebo, or `ros_gz` components is missing from the clean-shell package-availability check.

## Possible Conflicts

1. The inherited shell's two Project-Zero overlays precede `/opt/ros/humble` and shadow the packaged Clearpath stack.
2. The shadowed Clearpath versions (`2.9.3` and Nav2 demos `2.8.0`) differ from the packaged Humble versions (`1.3.3` and Nav2 demos `1.0.0`).
3. Conda base and `/home/holetown/ros2_env` are simultaneously marked active; Python import behavior can differ from the isolated system-Python ROS environment.
4. The inherited shell has stale Project-Zero entries in AMENT, COLCON, CMake, `PYTHONPATH`, `IGN_GAZEBO_RESOURCE_PATH`, and `GZ_SIM_RESOURCE_PATH`; both Gazebo resource variables also begin with an empty path component.
5. Fortress `6.18.0` and Harmonic `8.15.0` coexist in both shells. At the time of the clean-shell audit, the Clearpath simulator generation had not yet been proven; the later smoke test below confirms that the packaged wrapper selected Fortress.

## Unknown

- At the time of the clean-shell audit, Clearpath/Gazebo launch-time compatibility, world loading, bridge startup, and sensor behavior were unknown because simulation had not yet been launched. The smoke test below resolves these items for the selected Jackal configuration.
- At the time of the clean-shell audit, the Gazebo generation selected by the packaged Clearpath launch path was unknown. The package inspection and runtime evidence below confirm Fortress.
- Physical Jackal/Husky communication and navigation behavior remain untested by design.
- GPU status and compatibility are outside this validation; no GPU, NVIDIA, CUDA, or `nvcc` command was run.

## Recommended Next Action (Completed)

The packaged launch path was inspected and the isolated no-motion smoke test below completed this recommendation.

# Clearpath Jackal Simulator Smoke Test

Run ID: `20260826T160836Z_jackal_clearpath-gz_pre-b0_r01`  
UTC preflight/post-shutdown window: 2026-08-26T16:08:36Z / 2026-08-26T16:21:21Z  
Simulator active interval: 2026-08-26T16:12:38Z / 2026-08-26T16:21:06Z (approximately 508 s)  
Local timezone: EDT (UTC-04:00)  
Git commit: `be4c7a6973f164ef05c2bc840db0d38de815054e`  
Scope: packaged Humble Clearpath Jackal simulator startup, spawn, interface, bridge, and shutdown validation; no Nav2, SLAM, motion command, or physical robot

## Baseline Decision and Fortress Evidence

The reproducible Phase 1 Clearpath baseline uses only `/opt/ros/humble` and targets Gazebo Fortress. Harmonic remains installed but was not selected.

- `clearpath_gz` and `clearpath_simulator` both resolved to `/opt/ros/humble` at version `1.3.3`; `ros_gz_sim` resolved there at version `0.244.25`.
- `/opt/ros/humble/share/ros_gz_sim/launch/gz_sim.launch.py` defaults `gz_version` to `6`; for a version below 7 it invokes `ign gazebo` and appends `--force-version 6`.
- `/opt/ros/humble/share/ros_gz_sim/package.xml` identifies Fortress as the default and declares the Ignition Gazebo 6 dependencies when no version selector is set.
- `/opt/ros/humble/share/clearpath_gz/worlds/warehouse.sdf` loads `ignition::gazebo` systems and Ignition Gazebo plugin libraries.
- The live command was `ruby /usr/bin/ign gazebo warehouse.sdf -r -v 4 --gui-config /tmp/tmplhkzoqhl.config --force-version 6`, and the server and GUI both reported version `6.18.0`.

## Jackal Configuration

| Field | Observed value | Status |
|---|---|---|
| `robot.yaml` | `/etc/clearpath/robot.yaml`; SHA-256 `1dfebdea57c7467f02e3ddc15aaaedbbcc175c4da78eff5c8b6e1d62bc76ac59` | **PASS** |
| Setup path | `/etc/clearpath` | **PASS** |
| Platform | `j100-0000`, Clearpath Jackal J100 | **PASS** |
| ROS namespace | `j100_0000` | **PASS** |
| World | Packaged `warehouse.sdf` | **PASS** |
| Spawn pose | x=0.0, y=0.0, z=0.3, yaw=0.0 | **PASS** |
| Declared external sensor | Velodyne VLP-16 3D LiDAR | **PASS** |
| Platform simulation sensors | IMU and GPS generated by the J100 description | **PASS** |
| Camera | No camera declaration or generated camera launch file | **NOT CONFIGURED** |
| Project-Zero reference | None found in `/etc/clearpath/robot.yaml` or its generated setup files | **PASS** |

The alternative `/home/holetown/clearpath/robot.yaml` also describes a Jackal and adds a RealSense camera, but Project-Zero documentation associates that setup with the old workspace. It was not selected. The repository itself contains no robot configuration yet.

## Isolated Launch Environment

The launch ran in an `env -i` Bash process that sourced only `/opt/ros/humble/setup.bash`. The environment used `ROS_DOMAIN_ID=97`, `ROS_LOCALHOST_ONLY=1`, and the task-specific Ignition partition `resource_aware_smoke_20260826T160836Z`. No Conda, `ros2_env`, Project-Zero, or repository workspace overlay was present. ROS discovery was restricted to localhost, and the selected simulation description used `ign_ros2_control/IgnitionSystem`, not the physical Jackal hardware interface.

The exact ROS launch command was:

```bash
ros2 launch clearpath_gz simulation.launch.py \
  setup_path:=/etc/clearpath \
  world:=warehouse \
  rviz:=false \
  generate:=false
```

`use_sim_time` retained its packaged default of `true`. `generate:=false` avoided rewriting the existing setup. The combined `/etc/clearpath` file digest was identical before and after the run: `bbf9b061f6bef95d3a44f002f79cc43a63a499471ad6620858c072fd136c6b85`.

## Runtime Results

| Check | Runtime evidence | Classification |
|---|---|---|
| Environment isolation | AMENT only `/opt/ros/humble`; no contamination found; localhost-only domain 97 | **PASS** |
| Clearpath package source | `/opt/ros/humble`; version 1.3.3 | **PASS** |
| Gazebo generation | Ignition Gazebo Server/GUI 6.18.0; `--force-version 6` | **PASS** |
| Jackal configuration | `/etc/clearpath/robot.yaml`, J100, namespace `j100_0000` | **PASS** |
| Simulator launch | `warehouse` loaded and world initialized | **PASS** |
| Robot spawn | `create` exited cleanly; Fortress model list contained `j100_0000/robot` | **PASS** |
| `/clock` | One `rosgraph_msgs/msg/Clock` bridge publisher; approximately 333 Hz | **PASS** |
| ROS nodes and core topics | Expected simulator, controller, state, and bridge nodes plus all required core topics were discovered | **PASS** |
| TF | `/j100_0000/tf` and `/j100_0000/tf_static`; odom-to-base_link lookup succeeded repeatedly | **PASS** |
| Odometry | Raw `/j100_0000/platform/odom` approximately 47.6 Hz; filtered topic approximately 50.1 Hz | **PASS** |
| LiDAR | LaserScan approximately 20.0 Hz; PointCloud2 publisher present | **PASS** |
| IMU | Raw `sensor_msgs/msg/Imu` publisher present; filtered output approximately 49.7 Hz | **PASS** |
| Camera | No configured camera or camera topic | **NOT CONFIGURED** |
| GPS | `sensor_msgs/msg/NavSatFix` publisher present and a live message was received | **PASS** |
| `ros_gz` bridge | Bridge nodes were present; clock, TF/odometry, LiDAR, IMU, and GPS produced ROS-side data; the command bridge/interface was present but deliberately not exercised | **PASS** |
| Warnings/errors | Non-blocking warnings were retained below; no blocking runtime error occurred | **PASS** |
| Clean shutdown | Ctrl-C sent only to the foreground launch; launch exited 0; all known task PIDs and process-group members were gone | **PASS** |

### Runtime ROS nodes

```text
/clock_bridge
/j100_0000/cmd_vel_bridge
/j100_0000/controller_manager
/j100_0000/ekf_node
/j100_0000/gps_0_gz_bridge
/j100_0000/gz_ros2_control
/j100_0000/imu_0_gz_bridge
/j100_0000/imu_filter_node
/j100_0000/joint_state_broadcaster
/j100_0000/joy_node
/j100_0000/lidar3d_0_static_tf
/j100_0000/odom_base_tf_bridge
/j100_0000/platform_velocity_controller
/j100_0000/robot_state_publisher
/j100_0000/sensors/lidar3d_0_gz_bridge
/j100_0000/teleop_twist_joy_node
/j100_0000/twist_mux
/j100_0000/twist_server_node
```

An internal transform-listener node was also present. The transient `ros_gz_sim create` process exited successfully after spawning the model.

### Core ROS topics

| Topic | Type | Evidence |
|---|---|---|
| `/clock` | `rosgraph_msgs/msg/Clock` | One bridge publisher; approximately 333 Hz |
| `/j100_0000/tf` | `tf2_msgs/msg/TFMessage` | Four publishers; approximately 52.5 Hz during sampling |
| `/j100_0000/tf_static` | `tf2_msgs/msg/TFMessage` | Two transient-local publishers |
| `/j100_0000/platform/cmd_vel` | `geometry_msgs/msg/Twist` | Interface discovered; nothing was published by this test |
| `/j100_0000/platform/odom` | `nav_msgs/msg/Odometry` | Approximately 47.6 Hz |
| `/j100_0000/platform/odom/filtered` | `nav_msgs/msg/Odometry` | Approximately 50.1 Hz |
| `/j100_0000/sensors/lidar3d_0/scan` | `sensor_msgs/msg/LaserScan` | Approximately 20.0 Hz |
| `/j100_0000/sensors/lidar3d_0/points` | `sensor_msgs/msg/PointCloud2` | One publisher; no payload echo performed |
| `/j100_0000/sensors/imu_0/data_raw` | `sensor_msgs/msg/Imu` | One bridge publisher |
| `/j100_0000/sensors/imu_0/data` | `sensor_msgs/msg/Imu` | Two publishers; approximately 49.7 Hz |
| `/j100_0000/sensors/gps_0/fix` | `sensor_msgs/msg/NavSatFix` | One bridge publisher; one lightweight sample received |

## Warnings and Limitations

- `/dev/input/ps4` was absent, so the optional joystick node retried throughout the run. This did not block the simulator or any required interface.
- Gazebo logged non-fatal QML deprecation/binding warnings, `libEGL` DRI2 warnings, and asset-material warnings. No graphics, GPU, driver, CUDA, or power configuration was inspected or changed.
- The control plugin briefly waited for `robot_state_publisher`, then connected. It also reported that `ign_ros2_control` has been renamed and that the 0.02 s controller period is slower than the 0.003 s simulation period.
- The control plugin skipped an IMU hardware-info entry and the IMU filter briefly reported free-fall during startup; the bridge subsequently produced raw and filtered IMU data at the expected rate.
- Bridge and Gazebo processes later emitted repeated `Unknown message type [8]` messages. Required nodes, topics, message rates, TF, spawn evidence, and bridge output remained available, so this was retained as a non-blocking warning rather than silently ignored.
- Short `ros2 topic hz` probes emitted wait-set errors when `timeout` terminated them; these were inspection-tool shutdown messages, not simulator failures.
- Gazebo was stopped by the requested Ctrl-C, so ROS launch reported its child exit as signal `-2`; the parent launch exited 0 and no task process remained.
- No Nav2, SLAM, camera, physical-robot, or motion behavior was tested. No ROS bag or high-bandwidth topic payload was recorded.

## Smoke-Test Conclusion

All applicable success criteria passed. The packaged Humble Clearpath Jackal baseline is ready at the simulator/interface level, with the warnings above retained for regression tracking. This result does not establish Nav2 or SLAM readiness.

## Recommended Next Phase 1 Action

Build the repository-local ROS 2 workspace from the same isolated `/opt/ros/humble` environment.
