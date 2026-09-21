# HERCULES Integration and Installation-Readiness Audit

> Scope update (2026-09-14): [../plans/RESEARCH_SCOPE.md](../plans/RESEARCH_SCOPE.md) governs the active paper/DINO workstream; [CURRENT_STATUS.md](CURRENT_STATUS.md) distinguishes current evidence from historical notes. Earlier phase restrictions and proposed architecture below are retained as historical context, not active scope.


Date: 2026-09-02

Scope: diagnosis only; repository and workstation inspection was read-only except for creating this report.

Disposition: **READY_WITH_BLOCKERS**

This audit does not change the official project phase status. The existing Gazebo Fortress/basic-navigation track remains frozen in its current state, and Phase-2 2.5D/3D traversability work remains paused. No package was installed or removed; no simulator was built or launched; no large asset was downloaded; no physical robot command was issued; no NVIDIA, CUDA, firmware, filesystem, mount, `/opt/ros/humble`, `/etc/clearpath`, Fortress, Nav2, or watchdog state was changed. `nvidia-smi`, `nvcc`, and GPU workloads were not run. The external storage device was not written to or modified.

## Executive finding

The workstation has the correct operating system, ROS 2 base, Python and CMake versions, and ample CPU/RAM for a staged trial. HERCULES provides native ROS 2 code, Husky and multirotor models, the requested sensor classes, visible Unreal simulation, and a synchronized heterogeneous data-collection workflow demonstrated by its paper/dataset pipeline. Live synchronized mixed-vehicle ROS output remains unverified. The existing NVIDIA/CUDA stack has no documented need to change for the native core path.

It is not ready to install yet because Unreal Engine 5.2.1 and several compiler/ROS dependencies are absent; GPU/Vulkan execution was deliberately not validated; upstream has no tag or release; its Humble and Iron statements conflict; its documented minimal Blocks project is incomplete in the public tree; its three current ROS executables expose materially different interfaces; and exact HERCULES resource requirements and full dependency-license closure are not published.

## 1. Authoritative implementation

- Source: [lunarlab-gatech/HERCULES](https://github.com/lunarlab-gatech/HERCULES), public GitHub repository from Georgia Tech LunarLab.
- Audited source state: untagged `main` commit `129a0b68767c1cac1dcc3f6f7b8f0a1cf934ecaa`, committed 2026-08-27. There are currently no tags or releases.
- Paper: Sandilya Sai Garimella, Daniel Chase Butterfield, Sean Wilson, and Lu Gan, [“HERCULES: An Open-Source Simulation Framework for Heterogeneous Multi-Robot SLAM, Collaborative Perception, and Exploration”](https://arxiv.org/abs/2606.22756), arXiv:2606.22756v1, DOI 10.48550/arXiv.2606.22756, 2026.
- HERCULES is a modified fork containing Cosys-AirSim/AirSim code; stock AirSim or a separate Cosys-AirSim checkout is not a prerequisite.

## 2. Public source and asset availability

| Item | Availability | Finding |
|---|---|---|
| HERCULES source and paper | Public | Accessible without authentication. GitHub metadata reports a repository size of about 1.06 GiB; a current-tree blob estimate is about 1.19 GiB. |
| Source release or precompiled plugin | Not currently available | The repository has no tags/releases even though installation pages refer to release artifacts. A reproducible supported release is **UNRESOLVED**. |
| Bundled vehicle/plugin assets | Partly public | The source tree includes the `CPHusky`, Pioneer, BoxCar, and other plugin content. The optional high-poly SUV is a public approximately 37 MB Cosys download. |
| Minimal Blocks environment | Incomplete in current public tree | `Unreal/Environments/Blocks` lacks a tracked `Blocks.uproject` and tracked `Content/`; its `.gitignore` excludes both. `DynamicObjects` has content/source fragments but no `.uproject`. The documented out-of-box minimal run is therefore **UNRESOLVED**. A new blank UE project could host the plugin after approval. |
| Desert, forest, and city worlds | Account-gated external assets | The [environment instructions](https://github.com/lunarlab-gatech/HERCULES/blob/main/docs/downloading_hercules_environments.md) identify three free Fab packs, but their raw assets cannot be redistributed. Each must be claimed with an Epic account. On Linux, the documented UE 5.2.1 workflow requires downloading through Epic Games Launcher on Windows/macOS and copying the content. Pre-cooked environments are described as “coming soon.” |
| HERCULES dataset | Public and optional | The [Hugging Face dataset](https://huggingface.co/datasets/GeorgiaTech/HERCULES) is public, not gated, and CC-BY-4.0. Current file metadata totals 672.7 GB decimal (626.5 GiB) compressed. Its card says about 1.1 TB unpacked, but its four listed subsets sum to about 1.36 TB, so the unpacked total is **UNRESOLVED**. It is not needed for the first demonstration and must not be fetched under the current restrictions. |
| Unreal Engine 5.2.1 | Authenticated/proprietary | Epic account, EULA acceptance, and either an authenticated Linux binary/archive or linked GitHub source access are required. Continued unauthenticated availability of the exact historical Linux installed build is **UNRESOLVED**. |

## 3. Version compatibility

| Component | Exact upstream statement | Workstation | Assessment |
|---|---|---|---|
| Ubuntu | Ubuntu 22.04 LTS; other Linux distributions untested | Ubuntu 22.04.5 LTS, kernel 6.8.0-138 | Compatible. |
| ROS 2 | Top-level README says Humble; detailed ROS page says tested on Ubuntu 22.04 with Iron and sources `/opt/ros/iron` | ROS 2 Humble is the only ROS distribution under `/opt/ros` | Direct ROS 2 wrapper exists and no ROS 1 bridge is intended, but an isolated Humble build/runtime test is required. Humble support is **CLAIMED BUT UNVERIFIED**. |
| Unreal Engine | 5.2.1 exactly | Not installed/found | Missing. Do not substitute a newer UE version without a new compatibility decision. |
| AirSim/Cosys-AirSim | Embedded HERCULES fork; exact upstream base commit/tag not declared | Not separately installed | No separate install is needed. Internal labels conflict: Unreal plugin `2.0.0`, Python/ROS packages `3.2.0`, and one HERCULES ROS package `0.0.0`; exact fork version is **UNRESOLVED**. |
| HERCULES compiler | `clang-12`, `libc++-12-dev`, and `libc++abi-12-dev` | No clang/clang++ found | Missing. |
| UE compiler | UE 5.2 release notes identify LLVM/Clang 15.0.1 for Linux | UE/toolchain absent | The HERCULES clang-12 and UE bundled clang-15 toolchains must coexist; neither should replace the system default. ABI compatibility must be proven by build. |
| CMake | At least 3.12 (`setup.sh` uses 3.12.0) | 3.22.1 | Compatible. Do not allow the setup script to add its obsolete Kitware `bionic` repository. |
| Python | 3.10; reference lock captured on 3.10.12 | System and active venv both 3.10.12 | Runtime compatible; the shared/previously contaminated `ros2_env` must not be reused, and its HERCULES dependency compatibility was not validated. |

Primary upstream version evidence: [HERCULES README](https://github.com/lunarlab-gatech/HERCULES#requirements), [Linux install page](https://github.com/lunarlab-gatech/HERCULES/blob/main/docs/install_linux.md), [ROS 2 wrapper page](https://github.com/lunarlab-gatech/HERCULES/blob/main/docs/ros_cplusplus.md), and [UE 5.2 release notes](https://dev.epicgames.com/documentation/unreal-engine/unreal-engine-5.2-release-notes?application_version=5.2).

## 4. Dependencies and licenses

### Direct/core dependencies

| Dependency | Required for | Version | License status |
|---|---|---|---|
| HERCULES, native AirSim code, Cosys changes, `airsim_interfaces`, `airsim_ros_pkgs` | Core | Audited untagged commit; ROS packages mainly 3.2.0 | MIT according to repository LICENSE/manifests. |
| Unreal Engine | Editor/runtime/plugin host | 5.2.1 | Proprietary/source-available under the Epic Unreal Engine EULA. |
| Fab environment content | Photorealistic worlds only | Listing-specific | Epic Content License and seller/listing terms; not covered by HERCULES MIT license. |
| rpclib | RPC | 2.3.0 in `setup.sh` | MIT. The changelog mentions a patched 2.3.1 elsewhere, so the intended patched version is **UNRESOLVED**. |
| Eigen | AirLib mathematics | 3.4.0 in `setup.sh` | Primarily MPL-2.0 with per-file/mixed notices in the distribution. The changelog mentions a patched 3.4.1 elsewhere; intended version is **UNRESOLVED**. |
| clang/libc++/libc++abi | Core build | 12 | Apache-2.0 WITH LLVM-exception. |
| CMake | Build | >=3.12 | BSD-3-Clause. |
| Python | Client | 3.10/reference 3.10.12 | PSF License. |
| Ubuntu build/runtime packages | Build and Vulkan | See next section | Mixed distro-package licenses. Upstream has no consolidated inventory. |
| ROS 2 libraries and messages | ROS wrapper | Humble claimed/Iron tested | Mixed Apache-2.0/BSD and package-specific licenses. Wrapper manifests list MIT, but `ros2/src/hercules-ros2/package.xml` still contains `TODO: License declaration`. |
| Python packages | Python client/tools | Minimal: NumPy and `rpc-msgpack`; reference lock pins 77 packages | Mixed package-specific licenses; upstream provides no license lock/SBOM. Full closure is **UNRESOLVED**. |

The ROS workspace also contains optional packages with BSD and GPL declarations, including IMU and OctoMap utilities. Their inclusion/distribution relationship with Unreal requires a license review if those optional packages are built or redistributed. No legal compatibility conclusion is inferred here.

Required ROS build dependencies include `ament_cmake`; `rclcpp`, `rclpy`; ROSIDL generators/runtime/typesupport; standard, geometry, geographic, sensor, navigation, graph and service messages; TF2 family; image transport and `cv_bridge`; `mavros_msgs`; PCL and `pcl_conversions`; OpenCV; and yaml-cpp. The manifest contains stale ROS 1-era `message_generation`/`message_runtime` keys, while the official rosdep command explicitly skips them.

Authoritative license evidence: [HERCULES LICENSE](https://github.com/lunarlab-gatech/HERCULES/blob/main/LICENSE), [rpclib 2.3.0 LICENSE](https://github.com/rpclib/rpclib/blob/v2.3.0/LICENSE.md), [Eigen 3.4.0 license](https://gitlab.com/libeigen/eigen/-/blob/3.4.0/COPYING.MPL2), [LLVM license](https://github.com/llvm/llvm-project/blob/main/llvm/LICENSE.TXT), [Unreal Engine EULA](https://www.unrealengine.com/eula/unreal), and [Epic Content License](https://www.unrealengine.com/eula/content).

## 5. Workstation inventory

### Already available

- AMD Ryzen Threadripper 9960X: 24 cores/48 threads, up to about 5.49 GHz.
- 125 GiB RAM, approximately 113 GiB available during the audit; 2 GiB swap.
- NVIDIA RTX PRO 6000 Blackwell Workstation Edition visible through PCI enumeration, with the NVIDIA open kernel module and firmware 595.84 loaded. NVIDIA Vulkan ICD/GLVND descriptors are present. VRAM, Vulkan execution, rendering, and user-space/kernel compatibility were not exercised.
- Primary NVMe root filesystem: 1.9 TiB total, 461 GiB free; repository size about 1.5 GiB.
- ROS 2 Humble desktop/base, Nav2, Clearpath/Fortress, and nearly all core wrapper dependencies.
- CMake 3.22.1, Python 3.10.12, Git 2.34.1, Git LFS 3.7.1.
- `lsb-release`, `rsync`, `software-properties-common`, `wget`, `libvulkan1`, `build-essential`, `unzip`, `libunwind-dev`, Eigen 3.4.0 development files, PCL 1.12.1 development files, OpenCV 4.5.4 development files, and yaml-cpp 0.7.0 development files.
- Docker 29.7.2 and NVIDIA Container Toolkit 1.20.0 are already present, but neither is required or recommended for the first native trial.
- CUDA Toolkit packages 13.0/13.1/13.3 are present and `/usr/local/cuda` points to 13.3. Neither `nvcc` nor CUDA execution was tested, and neither is documented as required by the native HERCULES core.

### Missing or unresolved

- HERCULES source, Unreal Engine 5.2.1, and a complete runnable Unreal project/environment.
- `clang-12`, `libc++-12-dev`, `libc++abi-12-dev`, `libstdc++-12-dev`, and `vulkan-tools`.
- `ros-humble-mavros-msgs`, which current wrapper CMake requires.
- Local rpclib 2.3.0 and the dedicated pinned HERCULES Python environment/client packages.
- Epic/EULA/GitHub and Fab entitlement state: **UNRESOLVED**.
- Humble compilation/runtime compatibility, current-main interface behavior, NVIDIA VRAM, Vulkan runtime behavior, and UE 5.2.1 behavior on Blackwell/driver 595.84: **UNRESOLVED**.
- Exact UE acquisition route (authenticated installed build versus source build), its route-specific dependencies/licenses, and the source-plus-UE archive, extracted engine, build intermediates, shader cache, and minimal project storage: **UNRESOLVED**.
- Full transitive dependency license/SBOM: **UNRESOLVED**.

## 6. Hardware and storage readiness

HERCULES publishes no exact minimum or recommended CPU, RAM, GPU/VRAM, driver, or complete disk requirement. Those values are **UNRESOLVED** and must not be guessed.

Useful evidence, not a HERCULES minimum:

- Epic's generic Linux UE guidance recommends a quad-core 2.5 GHz-or-faster CPU, 32 GB RAM, a GeForce 2080-class GPU, at least 8 GB VRAM, and Vulkan. Version-specific validation is still required.
- The HERCULES authors report producing their simulations on Ubuntu 22.04.5 with an i9-13980HX (24 cores/32 threads), 96 GB RAM, RTX 4090 Laptop GPU with 16 GB VRAM and driver 550.144, and NVMe/external SSD storage.
- HERCULES environment instructions recommend at least 200 GB free before acquiring all three Fab worlds. The local 461 GiB free passes only that published planning proxy; it does not prove enough room for UE, source/build products, caches, and all assets together.
- The optional 672.7 GB decimal/626.5 GiB compressed dataset cannot fit the current 461 GiB free NVMe. Its internally inconsistent unpacked estimate is at least about 1.1 TB and is **UNRESOLVED**; it is outside the first demonstration.

The local CPU/RAM and GPU class appear suitable relative to the published reference system, but actual GPU/VRAM/Vulkan suitability remains **UNRESOLVED** because the prohibited diagnostics and workloads were not run.

## 7. System-change requirements

| Change/capability | Required? | Finding |
|---|---|---|
| `sudo` | Yes for the upstream-prescribed native setup | `setup.sh` unconditionally runs `sudo apt-get update/install` and contains conditional dialout user/group changes. It must not be run unchanged. A gated, explicit package list is safer. User-local source/UE/venv/build files do not themselves require sudo. |
| System packages | Yes | Missing compiler/libc++/Vulkan/ROS packages require an approval gate. |
| NVIDIA driver changes | No documented core requirement | Preserve the current stack. Any change would need a separate diagnosis and approval. |
| CUDA Toolkit | No documented core requirement | Already present but not needed for the native core path. |
| `nvcc` | No documented core requirement | Do not invoke it for this integration. |
| Docker | No | Optional. Upstream Docker route additionally requires NVIDIA Container Toolkit, X11 access, and authenticated Epic GHCR access; it adds complexity and is not the preferred first route. |
| Epic authentication/EULA | Yes | Required for UE 5.2.1; Fab authentication/entitlements are required for showcased worlds. |
| Git LFS | No for HERCULES source | No root `.gitattributes`/LFS use was found. Git LFS happens to be installed. The optional dataset uses Hugging Face's large-file backend. |
| Large external assets | UE: yes; showcased worlds: yes; first demo: avoid worlds/dataset | UE is a large download. A blank minimal project can avoid Fab worlds; the full dataset and photorealistic worlds must remain deferred. |

The current GPU/CUDA stack can be preserved through source preparation, dependency staging, a native build, and—if Vulkan validation passes—the first run. Nothing in the audited native core instructions requires CUDA, `nvcc`, driver replacement, firmware changes, or Docker.

## 8. Vehicles and Jackal integration

### Available platforms

- Paper-demonstrated HERCULES platforms: multirotor quadrotors, Clearpath Husky-style differential-drive UGVs, and SUV cars. The first proof should use the stock `CPHusky`.
- Additional inherited/source-listed multirotor configurations: `SimpleFlight`, `PX4Multirotor`, and `ArduCopter`. Their HERCULES-specific validation status is **UNRESOLVED**.
- Additional inherited/source-listed ground configurations: Pioneer P3DX, `PhysXCar`, `ArduRover`, and `BoxCar`. Their HERCULES-specific validation status is **UNRESOLVED**.
- Computer-vision actor mode.
- HERCULES's distinguishing mode supports concurrent multirotor and Husky-style UGV operation in one shared Unreal world with waypoint-level control.

### Jackal support

Clearpath Jackal is **not included** in the authoritative implemented-vehicle list or bundled vehicle tree. Its status is therefore **CUSTOM**, not merely unverified.

Minimum native integration work, after the stock HERCULES baseline passes:

1. Obtain or create a license-compatible Jackal skeletal mesh and Unreal physics asset.
2. Configure four wheel objects, two per side, using the HERCULES/Cosys `SkidWheel` class.
3. Create a Blueprint derived from `SkidVehiclePawn`, using `CPHuskyPawn` as the reference.
4. Set and validate collision, mass/inertia, center of mass, wheel placement/radius, friction/torque, animation, and differential/skid behavior. Upstream warns that Chaos skid steering can be unrealistic and can creep during a left in-place turn.
5. Register the pawn through global `PawnPaths` and the vehicle's `PawnPath`; attach RGB/depth, LiDAR, IMU and GPS sensors with Jackal-correct extrinsics.
6. Generalize the current ROS wrapper's hard-coded `Husky*` ground-vehicle name filter (or use a temporary Husky-prefixed test name), then normalize names/topics and add a REP-105-compatible `map`/`odom`/`base_link` adapter for Nav2.
7. Tune and validate the pure-pursuit/velocity controller against Jackal geometry and dynamics. Exact fidelity criteria and parameters remain **UNRESOLVED**.

Official starting point: [skid-steer vehicle guide](https://github.com/lunarlab-gatech/HERCULES/blob/main/docs/skid_steer_vehicle.md) and [settings/PawnPaths](https://lunarlab-gatech.github.io/HERCULES/settings/#pawnpaths).

## 9. Sensors and data products

| Requested capability | Support | Qualification |
|---|---|---|
| 3D LiDAR | Yes | Configurable multi-channel CPU LiDAR; GPU LiDAR also exists but is optional. Point clouds and optional labels are exposed. |
| RGB camera | Yes | Scene cameras plus semantic/instance/annotation, LWIR and night-vision variants. |
| RGB-D | Yes, as paired streams | RGB and planar/perspective/visualized depth can be configured together; it is not documented as a single hardware-style RGB-D device. Stereo/disparity is also available. |
| IMU | Yes | Default for some multirotor configurations; must be explicitly configured for the UGV demonstration. |
| GNSS/GPS | Yes | `sensor_msgs/NavSatFix` sensor output and an origin geopoint interface. Current UGV global-GPS shortcut validity is **UNRESOLVED**; use an explicitly configured GPS sensor. |
| Odometry | Yes | Simulator/ground-truth `nav_msgs/Odometry`; a wheel-encoder odometry/noise model is not documented and is **UNRESOLVED**. |

Other inherited capabilities include barometer, magnetometer, range, echo/radar-like sensing, UWB/Wi-Fi experimental sensing, segmentation, and annotations. Exact sensor rates and noise must be configured and validated rather than assumed.

## 10. ROS topics, frames, and controls

The audited untagged source contains three executables/interfaces; they must not be conflated:

1. The legacy/documented `airsim_node` still exists. The [published ROS 2 documentation](https://github.com/lunarlab-gatech/HERCULES/blob/main/docs/ros_cplusplus.md) describes its `/airsim_node/<vehicle>/...` graph, including `<vehicle>/odom_local`, configured cameras/sensors, `/tf`, optional `/clock`, active aerial body/world velocity and gimbal subscriptions, `airsim_interfaces/CarControls` for cars, and takeoff/land/reset services.
2. The HERCULES heterogeneous async executable `hercules_node` uses a private `~/` prefix, resolving to `/hercules_node/<vehicle>/...`, and adds `ground_truth/odom_local` plus hard-coded `Drone*`/`Husky*` filtering across RPC ports 41451/41452. In this executable, aerial velocity/gimbal subscriptions are commented out; ground `car_cmd` is created only when API control is enabled.
3. The HERCULES `hercules_synced_node` is a separate Husky/CarRPC-oriented path. It publishes ground-truth odometry, DepthPlanar, segmentation, optional RGB, LiDAR, TF, and `/clock`; with drive explicitly enabled it consumes `/<vehicle>/cmd_vel` (`geometry_msgs/Twist`) and `/<vehicle>/follow_path` (`nav_msgs/Path`). It does not by itself demonstrate live mixed-UAV/UGV ROS synchronization.

Representative `hercules_node` topic patterns are:

- `/hercules_node/<vehicle>/ground_truth/odom_local` — `nav_msgs/msg/Odometry`
- `/hercules_node/<vehicle>/global_gps` and `/hercules_node/<vehicle>/gps/<sensor>` — `sensor_msgs/msg/NavSatFix`; prefer the configured sensor topic until UGV `global_gps` is validated
- `/hercules_node/<vehicle>/imu/<sensor>` — `sensor_msgs/msg/Imu`
- `/hercules_node/<vehicle>/<camera>_<image-type>/image` and `/camera_info`
- `/hercules_node/<vehicle>/lidar/points/<sensor>` and `/lidar/labels/<sensor>`
- equivalent GPU-LiDAR and active/passive echo patterns
- `/tf`, object transforms, segmentation labels, and optional `/clock`

The presence of three materially different graphs is a blocker to freezing an interface contract. The intended executable must be selected and validated before adapter work.

Coordinate/frame behavior:

- ROS messages are converted from AirSim NED to a right-handed ROS-standard NWU-like convention by negating Y/Z; geographic points remain geographic.
- HERCULES async `hercules_node` TF is currently `world -> <vehicle> -> <vehicle>/ground_truth/odom_local -> <vehicle>/<sensor or camera_body> -> camera_optical`.
- Odometry header frame is `<vehicle>` and child frame is `<vehicle>/ground_truth/odom_local`; no standard `base_link` is exposed.
- The synchronized ground node uses a related vehicle/odom/sensor tree referenced to the first vehicle's initial pose.
- This is not REP-105/Nav2-ready. It requires a small ROS interface/TF adapter, but **not a ROS 1 bridge**.

Exact topic, TF, timestamp, QoS, and control behavior for the selected executable must be captured from a pinned commit and validated in the isolated Humble workspace before any planner integration.

## 11. Synchronized data, interaction, and recording

- **Synchronized aerial and ground data: supported by the dataset pipeline.** The paper documents a deterministic global pause-step-resume cycle, one shared simulation clock, strict synchronization or controlled delay/drift, and export to ROS/ROS 2 bags with `/clock` plus PNG/TXT/NPY/CSV/KITTI-style data. Published experiments used two UAVs and two UGVs with synchronized stereo/depth/LiDAR at 20 Hz and IMU at 500 Hz.
- **Live synchronized heterogeneous ROS graph: UNRESOLVED.** The ordinary wrapper uses independent update paths, while the current synchronized ROS executable is UGV-oriented. The first demonstration must test—not assume—mixed vehicle synchronization.
- **Visible interactive simulation: supported.** Unreal Editor viewport/chase/FPV/observer views and keyboard interaction are documented; `NoDisplay` is optional.
- **Recording: supported.** The viewport Record button/`R` and API can record selected per-vehicle camera streams plus pose/kinematics to a configured folder. The dataset pipeline supports ROS 2 bags and synchronized raw exports. Direct encoded desktop/video recording is not documented and is **UNRESOLVED**.

Evidence: [paper data-generation section](https://arxiv.org/html/2606.22756#S5.SS1), [dataset page](https://lunarlab-gatech.github.io/HERCULES/dataset/), and [settings/recording](https://lunarlab-gatech.github.io/HERCULES/settings/#recording).

## 12. Conflicts with the frozen Fortress/Clearpath environment

No inherent binary dependency on Gazebo exists: HERCULES is an Unreal/Cosys-AirSim simulator and can coexist on disk. The risks are environmental and resource conflicts:

- Sourcing the frozen `ros2_ws` and a HERCULES overlay together can shadow packages and repeat the previously observed overlay contamination.
- Concurrent simulators can collide on `/clock`, `/tf`, common ROS names, discovery domain, CPU/GPU/RAM, and display resources.
- Upstream instructions encourage `.bashrc` edits and the unmodified setup script changes apt state and dialout membership. Both are prohibited for this project path.
- Default `~/Documents/AirSim/settings.json` and recording locations are global. Use the supported `-settings=<absolute-path>` option and an explicit recording directory inside the isolated boundary.
- HERCULES uses RPC ports 41451/41452. Reserve them for its session and confirm they are free before a run.
- UE's Clang 15 and HERCULES's Clang 12 must be selected per-build, not made global defaults.

The frozen Fortress/Nav2/watchdog code, `/opt/ros/humble`, `/etc/clearpath`, shell startup files, NVIDIA/CUDA stack, and current project status must remain unchanged.

## 13. Safe isolated layout

After explicit approval, use the existing primary-NVMe boundary:

```text
/home/holetown/resource_aware_exploration/simulation/hercules/
  upstream/HERCULES-<commit>/
  engine/UE_5.2.1/
  build/
  venv/
  ros2_overlay/
  configs/
  runs/
  manifests/
```

Approve an ignore policy before creating large/generated content so it cannot be committed accidentally. Pin all source/download hashes in `manifests/`. Launch from a sanitized allowlisted shell environment that preserves only required display/Vulkan/session variables, source only `/opt/ros/humble/setup.bash` and the HERCULES overlay, use a dedicated `ROS_DOMAIN_ID`, pass the settings path explicitly, and never run Fortress concurrently. Do not use the external FAT32 storage.

## 14. Staged installation plan and approval gates

1. **Read-only validation gate:** separately authorize exact GPU/VRAM and Vulkan diagnostics; obtain maintainer clarification or otherwise freeze written assumptions for the supported commit, Humble versus Iron, runnable minimal project, release artifacts, fork version, and expected disk use. Stop on an incompatible Vulkan result or missing lawful UE artifact.
2. **Layout/source gate:** approve the directory/ignore/manifest design, storage budget, and a pinned source plus required-submodule fetch. No dataset or Fab world download.
3. **System-package gate:** review an apt simulation/dry-run, then separately approve only the missing `clang-12`, libc++/libstdc++, and `vulkan-tools` packages. Do not execute upstream `setup.sh` unchanged; do not add repositories, alter dialout membership, or install anything into `/opt/ros/humble`.
4. **Epic/UE gate:** confirm Epic authentication, EULA acceptance, exact UE 5.2.1 artifact/hash, download size, extracted size, and destination; approve its user-owned installation. No driver, CUDA, `nvcc`, or firmware change.
5. **Dependency/build gate:** approve small pinned rpclib/Eigen/Python downloads and a source-pinned `mavros_msgs` dependency inside the isolated overlay; generate an SBOM/license report; build HERCULES and the ROS overlay without modifying `/opt/ros/humble` or the frozen workspace. Stop on compiler/ABI/Humble failures and document them.
6. **Stationary demonstration gate:** approve a visible minimal Unreal run with one stock CPHusky, API control disabled, and no motion commands. Verify deterministic shutdown and bounded outputs before any mixed team, Jackal, Nav2, world, dataset, or physical-robot work.
7. **Later expansion gates:** separately approve mixed UAV/UGV synchronization, Jackal integration, Nav2 adapter work, Fab environments, data retention, and any controlled simulated motion. None is part of the first proof.

## 15. Smallest first demonstration

Use a locally created blank/minimal UE 5.2.1 project with the pinned HERCULES plugin—rather than the missing Blocks artifact or photorealistic Fab worlds. Spawn one stock `CPHusky` stationary in the visible viewport, with API/drive control disabled. Connect the selected isolated Humble wrapper and prove:

1. the viewport starts and the HERCULES RPC endpoint responds;
2. one ROS ground-truth odometry topic and one configured sensor topic (preferably a small RGB image) contain valid, correctly framed messages; and
3. the simulator and wrapper shut down cleanly.

This is the smallest smoke proof of the HERCULES plugin/RPC/ROS/sensor path without Jackal, Nav2, autonomous motion, GPU-LiDAR, CUDA, PX4, large worlds, or the dataset. A second, separately approved acceptance stage should add one `SimpleFlight` multirotor and test shared-clock UAV/UGV RGB/depth/LiDAR/IMU/GPS capture plus a bounded bag. If current main cannot provide synchronized mixed-vehicle ROS output, record that as a failed acceptance criterion rather than adding unplanned bridge code.

## Audit evidence and limitations

Local evidence was collected with repository/document reads, Git status/tree metadata, OS/CPU/memory/disk inspection, command/version discovery, dpkg/apt metadata, Python import metadata, process inspection, PCI enumeration, and read-only `/proc/driver/nvidia` files. The repository was clean before this report; this report is the only intended change.

Upstream evidence is limited to public source, API metadata, official HERCULES documentation/paper/dataset, Epic documentation, and direct dependency license pages. No repository or asset was cloned; no authenticated Epic/Fab content was inspected. Any item not supported by those sources is explicitly marked **UNRESOLVED**.
