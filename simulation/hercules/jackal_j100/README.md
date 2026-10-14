# Jackal J100 HERCULES Mesh Preparation

This directory contains a dependency-free generator for the first custom
Jackal J100 asset needed by HERCULES. It converts the installed Clearpath J100
body and wheel binary STL files into a rigidly skinned glTF 2.0 asset. It does
not install software, modify the HERCULES checkout, open Unreal Engine, or
launch a simulator.

The generated asset is preparation material, not a completed vehicle. Unreal
still requires an imported skeletal mesh, reviewed physics asset, wheel setup,
and a Blueprint derived from `SkidVehiclePawn` before the J100 can move in
HERCULES.

## Source contract

All four input paths are required explicitly. The generator does not assume a
ROS installation prefix and does not copy the input STL files into this
repository.

The expected Clearpath Humble inputs on this workstation are:

- `/opt/ros/humble/share/clearpath_platform_description/meshes/j100/j100_base.stl`
- `/opt/ros/humble/share/clearpath_platform_description/meshes/j100/j100_wheel.stl`
- `/opt/ros/humble/share/clearpath_platform_description/urdf/j100/j100.urdf.xacro`
- `/opt/ros/humble/share/clearpath_platform_description/urdf/j100/wheels/wheel.urdf.xacro`

The generator reads wheelbase, track, wheel offset, wheel dimensions, chassis
dimensions, and visual transforms directly from those Xacro files. It rejects
wheel origins that disagree with the declared dimensions.

The installed `clearpath_platform_description` package declares its license as
BSD. A generated glTF contains transformed geometry derived from the supplied
STLs, so preserve the applicable Clearpath attribution and license information
when distributing that generated asset. This repository intentionally does not
store copies of the Clearpath STL files.

## Generate and validate

Use the system Python interpreter and an isolated staging directory:

```bash
/usr/bin/python3 simulation/hercules/jackal_j100/generate_j100_gltf.py \
  --base-stl /opt/ros/humble/share/clearpath_platform_description/meshes/j100/j100_base.stl \
  --wheel-stl /opt/ros/humble/share/clearpath_platform_description/meshes/j100/j100_wheel.stl \
  --platform-xacro /opt/ros/humble/share/clearpath_platform_description/urdf/j100/j100.urdf.xacro \
  --wheel-xacro /opt/ros/humble/share/clearpath_platform_description/urdf/j100/wheels/wheel.urdf.xacro \
  --output /tmp/jackal_j100_asset/jackal_j100.gltf

/usr/bin/python3 simulation/hercules/jackal_j100/validate_j100_gltf.py \
  /tmp/jackal_j100_asset/jackal_j100.gltf
```

The two outputs are `jackal_j100.gltf` and `jackal_j100.bin`. The JSON records
the input filenames, SHA-256 hashes, Xacro dimensions, coordinate convention,
and wheel centres. No timestamp or absolute source path is embedded, so the
same inputs and output filename produce byte-identical files.

## Coordinate and skeleton contract

The generator applies each URDF visual and joint transform in the ROS frame,
then emits standard right-handed, Y-up glTF coordinates in metres:

```text
gltf = (ros_x, ros_z, -ros_y)
```

Unreal Engine 5.2 Interchange converts this to Unreal's front-right-up frame
and centimetres:

```text
Unreal = (ros_x, -ros_y, ros_z) * 100
```

Do not pre-scale the glTF by 100. The expected wheel centres are:

| Wheel | glTF metres | Expected Unreal centimetres |
| --- | --- | --- |
| Front left | `(0.131, 0.0345, -0.187795)` | `(13.1, -18.7795, 3.45)` |
| Front right | `(0.131, 0.0345, 0.187795)` | `(13.1, 18.7795, 3.45)` |
| Rear left | `(-0.131, 0.0345, -0.187795)` | `(-13.1, -18.7795, 3.45)` |
| Rear right | `(-0.131, 0.0345, 0.187795)` | `(-13.1, 18.7795, 3.45)` |

The skin uses rigid weights and the HERCULES names and order required by the
installed `SkidVehiclePawn` implementation:

1. `CPHusky_Base`
2. `CPHusky_Wheel_BL`
3. `CPHusky_Wheel_BR`
4. `CPHusky_Wheel_FL`
5. `CPHusky_Wheel_FR`

## Unreal import gate

For a future approved Unreal import, use UE 5.4 Interchange (UE 5.2 was removed 2026-10-13) with skeletal mesh
import enabled, scale `1.0`, zero import offsets, and no existing skeleton on
the first import. A generated physics asset may be used only as a starting
point and must be inspected and tuned. The wheel radius, width, suspension,
mass, collision bodies, and centre of mass must be checked against the J100
configuration before any motion test. Wheel spin direction remains a required
visible test because the ROS positive axle direction maps to the same
undirected Unreal axle but may use the opposite animation sign.

## Tests

The tests generate small binary STL and Xacro fixtures in a temporary
directory. They verify reproducibility, URDF and coordinate transforms, exact
bone order, rigid skinning, buffer/accessor integrity, bounds, normals, and
malformed-STL rejection.

```bash
/usr/bin/python3 -m unittest discover \
  -s simulation/hercules/jackal_j100/tests \
  -p 'test_*.py' -v
```
