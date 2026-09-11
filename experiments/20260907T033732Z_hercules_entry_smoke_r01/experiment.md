# HERCULES CPHusky Minimal Bring-Up Smoke Test

Experiment ID: `20260907T033732Z_hercules_entry_smoke_r01`

Status: `pass_with_limitations`

This was a diagnostic simulation smoke test requested interactively. It was
not a planner experiment, did not advance or pass an official project phase,
and did not use a physical robot.

## Objective

Restart the existing isolated HERCULES installation and prove the smallest
working chain without rebuilding, reinstalling, downloading assets, changing
the NVIDIA/CUDA stack, or enabling vehicle control:

1. start Unreal Engine 5.2.1 in visible game mode;
2. load the HERCULES AirSim plugin and included `CPHusky` vehicle;
3. expose the RPC server locally;
4. connect the existing ROS 2 Humble wrapper; and
5. receive passive odometry and at least one simulated sensor stream.

## Configuration

- Project repository commit:
  `5928db4244aa5f4f668bb73905d7d978ec5a8b79`
- HERCULES commit:
  `129a0b68767c1cac1dcc3f6f7b8f0a1cf934ecaa`
- Unreal Engine: `5.2.1-26001984`
- Project: `Blocks`
- Runtime map: `/Engine/Maps/Entry`
- Simulation mode: `SkidVehicle`
- Vehicle: `Husky1`, type `CPHusky`
- RPC: `127.0.0.1:41451`
- ROS: ROS 2 Humble, localhost-only domain 116
- API control: disabled
- Vehicle commands: none

Both the project repository and external HERCULES checkout were dirty before
this run. Their pre-existing changes were preserved. The settings file hash
was:

```text
d7530457c501d455a223a7f40beb9dde8156910aaf42305100cdbfb7479f3e70
```

## Commands

Unreal was launched directly from the isolated installed build. A clean
process environment was used instead of the repository helper scripts, which
contain installation, rebuild, or global-configuration side effects.

```bash
/home/holetown/hercules_ws/UE_5.2/Engine/Binaries/Linux/UnrealEditor \
  /home/holetown/hercules_ws/HERCULES/Unreal/Environments/Blocks/Blocks.uproject \
  -game \
  -windowed \
  -ResX=1280 \
  -ResY=720 \
  -NoSplash \
  -NoSound \
  -settings=/home/holetown/Documents/AirSim/settings.json \
  -log
```

The existing ROS overlay was sourced separately and connected with motion
control disabled:

```bash
source /opt/ros/humble/setup.bash
source /home/holetown/hercules_ws/HERCULES/ros2/install/setup.bash
export ROS_LOCALHOST_ONLY=1
export ROS_DOMAIN_ID=116
export ROS2CLI_DISABLE_DAEMON=1

ros2 launch airsim_ros_pkgs airsim_node.launch.py \
  host_ip:=127.0.0.1 \
  host_port:=41451 \
  publish_clock:=True \
  enable_api_control:=False \
  enable_object_transforms_list:=False
```

## Evidence

- A visible X11 window titled `Blocks Environment for Cosys-AirSim` was
  present at 1280 by 720 pixels.
- The Unreal log reported `AirSimGameMode`, loaded `CPHuskyPawn`, created
  `Husky1`, and completed engine initialization.
- `UnrealEditor` listened on TCP port 41451.
- The ROS wrapper reported `Connected!`, detected `SimMode: SkidVehicle`,
  selected CAR mode, and reported `AirsimROSWrapper Initialized!`.
- `/airsim_node` was the only HERCULES ROS node in isolated domain 116.
- `/airsim_node/Husky1/odom_local` published
  `nav_msgs/msg/Odometry` at approximately 100 Hz.
- `/airsim_node/Husky1/global_gps` published
  `sensor_msgs/msg/NavSatFix` at approximately 100 Hz.
- `/airsim_node/Husky1/car_state` reported speed `0.0 m/s`.
- No `car_cmd` or `cmd_vel` interface was created because API control was
  disabled. No motion command was sent.

The sampled odometry frame was `Husky1` with child frame
`Husky1/odom_local`. The sampled position was approximately
`(0.00505, 0.000002, -0.49127)` metres, with zero reported linear and angular
velocity. The sampled global position was approximately latitude
`47.64147296`, longitude `-122.14015447`, altitude `123.5888 m`.

## Result

The minimal native HERCULES, CPHusky, local RPC, and ROS 2 Humble chain is
running and passed the smoke-test objective. This establishes direct Humble
runtime interoperability for the legacy `airsim_node` path at the pinned
source state used here.

It does not establish a photorealistic environment, terrain physics,
camera/LiDAR/IMU output, Nav2 compatibility, mixed UAV/UGV synchronization,
recording, repeatability, or Jackal support.

## Limitations and warnings

- `/Engine/Maps/Entry` is a generic minimal Unreal map, not one of the
  HERCULES desert, forest, or city environments.
- The minimal settings expose odometry, global GPS, car state, environment,
  TF, and clock. RGB, depth, LiDAR, and IMU were not configured.
- A non-fatal WeatherActor warning reported a missing world-context actor.
- The ROS overlay had been built before this run. Its prior build log contains
  inherited Conda and CUDA paths even though every package returned code 0.
  A clean rebuild remains necessary before claiming reproducibility.
- The run was documented immediately after startup rather than preregistered.
- GPU utilization and temperature were not queried.

## Runtime disposition

At the evidence cutoff, Unreal and the ROS bridge were intentionally left
running for the user. Closing the visible HERCULES window or interrupting the
two foreground launch sessions will end the smoke test. No official phase
status was changed.
