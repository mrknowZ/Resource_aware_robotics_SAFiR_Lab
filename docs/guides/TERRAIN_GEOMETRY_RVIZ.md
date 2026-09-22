# Terrain geometry and RViz

A passive ROS 2 package (`terrain_geometry`) now estimates terrain elevation,
slope, obstacle height and height discontinuities from a gravity-aligned LiDAR
cloud. It displays actual 3D returns and a **2.5D surface/cost grid**. This is
not a full volumetric occupancy map, calibrated terrain classifier or approved
navigation layer. It does not publish velocity commands or start controllers.

## Open the simulator view

The package is built in `ros2_ws/install`. With HERCULES already running:

```bash
source /opt/ros/humble/setup.bash
source ros2_ws/install/setup.bash
ros2 launch terrain_geometry terrain.launch.py simulator:=true
```

One instance has been left running for this task. Avoid launching duplicates.
The launch's simulator option defaults to false; true starts only the new
read-only LiDAR adapter. Its RPC calls are `getLidarData` and
`simGetVehiclePose` on localhost, not control/arming/reset calls. It neither
starts Unreal nor moves/repositions the Husky/UAV. Do not use the old
`start_rviz.sh` for this passive view: that script enables Husky API control.

The simulator adapter requires the existing HERCULES Python environment;
`sim_python:=/path/to/python` overrides the interpreter. Other dependencies
are declared in `ros2_ws/src/terrain_geometry/package.xml` and `setup.py`.
No additional dependency installation was required on this machine.

## What is displayed

| Topic/display | Meaning |
| --- | --- |
| `/terrain/surface_mesh`, Smooth observed terrain | Display-only triangles over observed cells; does not fill unknown areas |
| `/terrain/input_points`, 3D LiDAR height | Live simulator point returns, coloured by Z |
| `/terrain/surface`, Surface slope | Observed cell centres at estimated elevation; `slope_deg` in degrees |
| `/terrain/surface`, Obstacle height (toggle) | `obstacle_height` in metres above estimated lower surface/local plane |
| `/terrain/obstacles`, red hazard returns | Full 3D returns in cells exceeding any geometric threshold; not object detections |
| `/terrain/costmap`, cost projection (toggle) | OccupancyGrid transport: -1 unknown, 0–99 increasing geometric risk, 100 hazard; not occupancy probabilities |
| `/terrain/status` | Freshness, received/rejected clouds, known/hazard cells; navigation approval is always false |

RViz now displays a connected, display-only terrain mesh by default: green to amber for increasing slope, red for classified hazards. Shared corner heights are averaged only within supported neighboring cells with the same hazard class and height difference no greater than the step threshold. Unknown cells remain holes, and the numeric terrain/cost outputs are unchanged. Raw slope and LiDAR height displays remain available as toggles. Toggle obstacle height or cost
projection in the Displays panel to inspect them. Selecting a surface point
exposes its numeric fields: x/y/z, slope_deg, obstacle_height, step_height, cost.
The grid is 24 m wide at 0.4 m resolution. Elevation Z is relative to the
simulator vehicle's initial pose, **not sea level or a surveyed ground datum**.
`terrain_map` uses X north, Y west, Z up. `terrain_sensor` is a translation-only
tracking frame for the viewer, not a calibrated physical sensor frame.

```mermaid
flowchart LR
    A[LiDAR PointCloud2] --> B[Validate stamp and transform into gravity-aligned frame]
    B --> C[Bounded recent points: rolling XY grid]
    C --> D[Lower surface and local plane]
    D --> E[Slope / elevation / height / step / residual]
    E --> F[3D surface and hazard returns]
    E --> G[2D geometric cost projection]
    F --> H[RViz]
    G --> H
```

## Parameters and limitations

`ros2_ws/src/terrain_geometry/config/terrain.yaml` holds all initial settings.
Slope 20 degrees, obstacle height 0.25 m, step 0.20 m and plane residual 0.10 m
are **prototype thresholds**, not Clearpath-certified limits. Grade is the
angle of a locally fitted lower-return plane. A cell needs at least three
returns and six neighboring supported cells with two-dimensional spread.
Vertical span, detrended neighboring height changes and plane residual guard
against fitting a smooth surface through walls/steps. Bad fits become hazards;
insufficient support remains unknown. No numerical output is a safety proof.

The mapper bounds memory (20 clouds / 100,000 processed points) and expires
observations after two seconds. Stale input produces an unknown grid and empty
surface/hazard outputs. It does not fill holes, infer negative obstacles,
ray-trace free space, inflate by robot footprint or evaluate overhead clearance.
Multiple floors/overhangs are not represented by the single-height surface.
Small obstacles and sparse distant terrain can be missed or remain unknown.

Simulator-specific frame handling was checked against the local fork's
`UnrealLidarSensor.cpp` (`shootLaser` returns lidar-body points) and
`LidarSimple.hpp` (non-external sensor pose is relative to the vehicle).
The bridge uses that sensor mount followed by the queried vehicle pose and
NED-to-NWU conversion. It is for the configured, attached Husky sensor only;
external sensors/other AirSim forks need their own frame verification.
The queried vehicle pose is near scan receipt, not synchronized per point.
Motion distortion/latency can affect estimates. This bridge must not be used
as a verified research clock source or calibrated ground-truth elevation map.

## Jackal VLP-16 input (not field-tested)

Use the ordinary mapper without the simulator adapter. Copy `terrain.yaml`
and set `input_topic` to the verified VLP-16 PointCloud2 topic (expected candidate:
`/j100_0751/sensors/lidar3d_0/points`), `fixed_frame` to the verified gravity-aligned
odom/map frame and `tracking_frame` to the actual robot base TF frame. Confirm
sensor extrinsics, units, timestamps and TF at cloud acquisition times first.

```bash
ros2 launch terrain_geometry terrain.launch.py config:=/absolute/path/to/jackal_terrain.yaml rviz:=false
```

Load the RViz configuration separately and change its Fixed Frame/Target Frame
and raw-cloud display topic to those verified values. No guessed TF is created.
The D435 and UAV imagery are not fused in this first geometric implementation.
Physical sensor validation and footprint/clearance testing must precede any
future connection to Nav2. Today's work has not changed Nav2 configuration.

## Verification and evidence

`experiments/20260921_terrain_geometry/` contains the build/test reports, live
output statistics and RViz screenshot. Ten tests cover analytic flat/ramp/step/
obstacle scenes, sparse support, transforms, actual ROS message decoding,
duplicate/stale timestamps and expiration to unknown. They are fixtures only.

The live run used real output from the **simulator**, not Jackal field data.
The recorded sample had 1,103 supported surface points, median slope about
4.11 degrees and maximum obstacle-height estimate about 2.05 m. Status and
surface were asynchronous samples; their cell counts need not match. No
reference terrain survey or detection-accuracy evaluation was performed.
The first live attempt failed on structured-array decoding; its log is retained,
the decoder corrected and ROS-level regression tests added. RViz was visually
checked with Global Status OK after the fix.
