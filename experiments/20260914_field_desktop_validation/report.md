# Desktop validation of the real Jackal stationary bag

Source: `field/jackal-stationary-20260914`, commit `06c944cc771e2b43f881f6ab7d45d13e85e0ffe8`.
Read-only checkout: `/home/holetown/jackal_field_validation_06c944c`.
No merge into main, source data modification, recording replay or robot command occurred. Only the selected field LFS object was fetched. The reported unrelated historical LFS omissions on the laptop did not block this download.

## Result

All supplied DB3, metadata and manifest SHA-256 hashes match. Metadata counts match actual SQL counts: 20,680 messages, duration 87.023485710 seconds, 7 topics, no message decode errors. The 87-second duration is a deviation from the requested 60-second baseline, preserved in the field manifest. This passes transfer integrity and decode checks, not full M1 acceptance.

| Stream | Count | Header timing / result |
| --- | ---: | --- |
| IMU | 4,353 | Median 50 Hz; max gap 0.021 s; no gaps above 1.5× median |
| LiDAR scan | 863 | Median 9.915 Hz; max gap 0.101176 s; no gaps above 1.5× median |
| Odometry | 4,352 | Approximately 50 Hz; zero translation and rotation relative to start |
| GNSS | 870 | All 870 invalid fixes |
| Battery | 87 | Finite voltage/current/percentage in all messages; measurement accuracy/energy not validated |
| Dynamic TF | 10,154 | Decodes; inspect edge timings rather than aggregate mixed-publisher message rate |
| Static TF | 1 | Decodes to 12 edges; one retained message is not one transform |

Camera, point clouds, diagnostics and a validated total-power stream are not present. Physical immobilization and visual RViz confirmation are supported by the operator's report, not inferred solely from odometry.

## Findings requiring follow-up

1. **IMU has conflicting TF parents:** `chassis_link → imu_0_link` in static TF and `odom → imu_0_link` in dynamic TF. The latter has 4,353 transforms. Identify the publishing nodes and intended sensor/orientation visualization frame on the laptop/onboard system by read-only inspection. A child should have one authoritative parent. Do not automatically remove an edge or change robot services. The bag does not establish publisher identity or prove this caused the LiDAR queue warnings.
2. **Stationary pitch-rate offset:** mean IMU angular velocity in its reported axes is approximately `[0.002881, -0.040811, 0.002249]` rad/s. Review model, units, bias, frame rotation and calibration before using Momega. Do not subtract the mean without a justified calibration procedure. Odometry is constant but cannot independently prove the sensor was motionless.
3. **Clock timing:** odometry headers are 7.24–10.21 ms ahead of their bag storage timestamps; scan headers are 0.17–7.87 ms ahead. Inspect clock synchronization and timestamp conventions before multi-sensor alignment; these offsets alone do not identify the clock fault or justify timestamp rewriting.
4. **IMU band:** measured 50 Hz headers confirm the full 1–30 Hz label band is unsupported. Obtain verified higher-rate acquisition or preregister a lower-band adaptation; no field label is generated now.
5. **LiDAR queue warnings:** no large scan-header gaps were found in this recording. This supports continuity of recorded scans under the stated check, not zero packet loss or a resolved RViz problem. Correlate TF availability, clocks and RViz diagnostics in a bounded follow-up.
6. **Paired dataset missing:** invalid GNSS, absent aerial imagery/calibration and stationary motion prevent M2/M3 research dataset acceptance. A validated local metric pose reference could be an alternative to GNSS; none is supplied here.

## Reproduce

Run from the main desktop repository; choose fresh output filenames for another validation:

```bash
python3 -m ml.data_readiness.audit /home/holetown/jackal_field_validation_06c944c/rosbags/20260914T185302Z_j100_0751_stationary_final --output /tmp/jackal_field_inventory.json
python3 experiments/20260914_field_desktop_validation/validate.py /home/holetown/jackal_field_validation_06c944c /tmp/jackal_field_inventory.json /tmp/jackal_field_validation.json
```

Machine-readable results: `results/20260914_field_desktop_validation/bag_inventory.json` and `validation.json` in the main desktop repository. Source acquisition manifest and repeat commands remain in the detached checkout. The uncommitted M1–M3 software is preserved; its implementation provenance is recorded by the earlier software-readiness experiment.

Next: resolve TF ownership, stationary IMU offset, timestamp consistency and effective sampling before moving-data acquisition; establish paired imagery/calibration separately. Do not mark M1–M3 complete based on this stationary bag.
