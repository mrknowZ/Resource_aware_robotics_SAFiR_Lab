# Field equipment inventory

Updated: 2026-09-21. Source: explicit user confirmation in this conversation. Hardware identity is user-reported; no physical inspection or current live-rate validation was performed.

| Component | Confirmed identity | Still to verify |
|---|---|---|
| Ground robot | Clearpath Jackal J100; ROS namespace `/j100_0751` | Serial/configuration snapshot and current active topic list |
| Ground LiDAR | Velodyne VLP-16 | RPM, return mode, native point-cloud/packet rates, timestamp source, extrinsics |
| Ground RGB-D camera | Intel RealSense D435 | Enabled RGB/depth profiles, actual rates, CameraInfo, intrinsics/extrinsics, outdoor depth validity |
| UAV | DJI Mini 5 Pro | Controller, battery variant, firmware, camera calibration and recording settings |
| Ground IMU | Model not yet supplied | Model, native supported rates, filtering, bias, mounting and timestamps |

D435 was reported, not D435i; do not assume the camera supplies the Jackal IMU. The namespace does not identify its IMU model. The D435 is the ground camera; Mini 5 Pro imagery is the aerial source.

Historical measured rates (not current live verification): September 14 Jackal bag had 50 Hz IMU, approximately 50 Hz odometry and approximately 10 Hz LaserScan. Camera and full point-cloud streams were absent from that bag.

Manufacturer context: VLP-16 rotation can be 5–20 Hz; the actual configuration must be checked. Clearpath's D435 example uses 640×480 RGB at 30 fps and depth at 15 fps; these are example profiles, not confirmed installed settings.

Sources: [VLP-16 datasheet](https://docs.clearpathrobotics.com/assets/files/clearpath_robotics_011703-TDS2-7ff55388f43738df9b51da2a7fc1110a.pdf), [Clearpath D435 documentation](https://docs.clearpathrobotics.com/docs_robots/accessories/sensors/cameras/realsense_d435/), [DJI Mini 5 Pro specifications](https://www.dji.com/au/mini-5-pro/specs).

Operational instructions: [outdoor capture runbook](../guides/JACKAL_OUTDOOR_CAPTURE.md), with the passive recorder and `/j100_0751` topic configuration. Actual streams must pass a stationary preflight on the field laptop.

Related planning artifacts: `/home/holetown/resource-aware-review-20260921-f6dzdmg2/field-plan/FIELD_PLAN.md` and its checklist/slide outline. Location/country, crew and installed IMU remain unknown. The inventory itself is user-reported, not live sensor verification.
