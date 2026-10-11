# Camera ↔ IMU / odometry time offset (part B) — REAL data

Image yaw rate (sideways phase-correlation shift / stamp difference) cross-correlated with the gyro. Lag > 0: camera stamps are early relative to the IMU (the image event matches the gyro L ms later). gain/fx ≈ 1 confirms the shift measures rotation with the camera_info focal length.

| recording | pairs | pair dt ms | camera vs IMU lag ms (r) | camera vs odom lag ms (r) | odom vs IMU lag ms (r) | gain / fx |
|---|---|---|---|---|---|---|
| s1 | 16700 | 33.4 | 45.4 (0.983) | 196.4 (0.939) | -145.6 (0.95) | 1.018 |
| s2 | 10259 | 33.4 | 45.3 (0.923) | 165.1 (0.607) | -134.3 (0.864) | 0.929 |
| s3r1 | 47977 | 33.4 | 40.5 (0.98) | 156.6 (0.927) | -113.9 (0.934) | 1.01 |
| s3r2 | 9009 | 33.4 | 34.3 (0.972) | 178.6 (0.903) | -140.4 (0.897) | 0.985 |
