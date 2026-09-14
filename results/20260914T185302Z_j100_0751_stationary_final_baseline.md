# Stationary field baseline — J100-0751

Date analyzed: 2026-09-14
Source: `rosbags/20260914T185302Z_j100_0751_stationary_final`
Manifest: `experiments/20260914T185302Z_j100_0751_stationary_final/manifest.yaml`
Analysis: offline read-only inspection; raw bag and manifest were not modified.

Source hashes:

```text
6747fd74e630529ea1b1c7885e946bb4decc420652b84e0267a43b7ec9fe3f1a  ..._0.db3
777e32e69758433bad3cc8a285aa0a64205f9cfcf44a1f154a0751338a863d82  metadata.yaml
23fac5f0af4e67b93a8e9a86b0dd3bb5a5bd8f5dec790f1017ed5c5130a881de  manifest.yaml
```

## Stream inventory and timing

| Stream | Samples | Observed timing | Result |
|---|---:|---:|---|
| IMU `/sensors/imu_0/data` | 4,353 | header gaps 10.34–35.92 ms; median 20.08 ms | Present, approximately 50 Hz |
| LiDAR `/sensors/lidar3d_0/scan` | 863 | header gaps 100.52–101.18 ms; median 100.86 ms | Present, approximately 10 Hz; every scan had valid in-range returns |
| Odometry `/platform/odom` | 4,352 | header gaps 18.05–21.95 ms; median 20.00 ms | Present, approximately 50 Hz |
| Battery `/platform/bms/state` | 87 | gaps 992.8–1,008.0 ms; median 1.000 s | Present, approximately 1 Hz |
| GNSS `/sensors/gps_0/fix` | 870 | approximately 10 Hz | Publishing, but invalid in every sample |
| Dynamic TF `/tf` | 10,154 messages / 14,504 transforms | bag timing present | `odom -> base_link` and sensor-related transforms decoded |
| Static TF `/tf_static` | 1 message / 12 transforms | one latched message | Sensor frame chain present |

## Stationary noise and energy baseline

The recorded odometry pose span was exactly `0 m` in x, y, and z. Absolute odometry twist maxima were approximately `3.27e-17 m/s` linear x and `1.49e-15 rad/s` angular z; the other components were zero at recorded precision.

IMU sample statistics (population standard deviation):

| Quantity | x | y | z |
|---|---:|---:|---:|
| Linear acceleration mean (m/s²) | -0.286663 | -0.231169 | 9.69383 |
| Linear acceleration std (m/s²) | 0.048339 | 0.024329 | 0.028631 |
| Angular velocity mean (rad/s) | 0.002881 | -0.040811 | 0.002249 |
| Angular velocity std (rad/s) | 0.000479 | 0.001341 | 0.000564 |

Battery readings:

- Voltage: mean 25.9909 V, range 25.9701–26.0086 V.
- Current: mean 1.87453 A, range 1.83913–1.92291 A.
- Instantaneous electrical power estimate `V × I`: mean 48.7207 W, range 47.7982–49.9940 W.
- Percentage: mean 59.431%, range 59.346–59.5004%.
- This is a stationary power baseline, not an energy integral; elapsed-time integration and total battery power telemetry remain unimplemented.

## LiDAR/RViz diagnosis status

The bag demonstrates regular scan headers and regular odometry headers. The nearest recorded odometry header to each scan header differed by -9.97 to +9.98 ms, with median approximately zero. The scan frame was `lidar3d_0_laser`; odometry was `odom -> base_link`.

The static LiDAR transforms were present, but their header stamp was approximately 8,299.7 s older than the bag timestamp. Because `/tf_static` is transient-local/static, this is not by itself proof of the RViz drop cause; it is a concrete timestamp anomaly requiring a live TF-buffer/message-filter test. The recorded QoS offered by the scan publisher was reliable/volatile, while the RViz LaserScan display is configured best-effort/volatile; this pairing is DDS-compatible, so QoS incompatibility is not established as the cause. Queue depth must not be changed until a live test identifies whether drops are caused by stale transforms, startup ordering, clock skew, or executor/backpressure.

## GNSS and missing sensors

All 870 GNSS samples had status `-1`, non-finite latitude/longitude/altitude, and non-finite position covariance. The recording therefore provides no evidence that GNSS is suitable for UAV–robot alignment. An outdoor clear-sky test with a valid status, finite position, and finite covariance is still required.

The validated bag contains no camera, PointCloud2, diagnostics, or MCU total-power stream. The manifest records camera unavailable, PointCloud2 excluded for bounded storage, and diagnostics/MCU power discovery unstable. The recorder script defines QoS overrides for diagnostics and MCU power but does not include those topics in its actual recording topic array; this is a documentation/configuration gap to resolve before the next stationary capture.

## Safety and separation

The manifest records no motion commands, no navigation start, and no onboard service changes. A controlled motion experiment remains separately gated and requires explicit confirmation of the physical-robot safety procedure. HERCULES and ML outputs remain simulation/synthetic evidence and must not be merged with this field baseline.

## Open blockers / next actions

1. On the robot network, perform read-only live topic/QoS/TF-buffer checks and capture RViz/message-filter timestamps before any queue-depth change.
2. Perform the outdoor clear-sky GNSS validation and record fix status/covariance and alignment suitability.
3. Discover camera, PointCloud2, diagnostics, and total-power topics; update the next recorder only after confirming actual advertised topics and QoS.
4. After sensor health is confirmed, record a new stationary baseline. Plan motion separately; do not publish motion or send navigation goals until the safety procedure is explicitly confirmed.
