# 20261011_data_audit

**What:** Audit of all three real sessions: stream timing, camera/odometry vs IMU lag, site overlap, label repeatability, LiDAR mount, BEV content.

**Made by:** `scripts/field/audit_stream_timing.py`, `audit_camera_imu_lag.py`, `audit_sites_driving.py`

**Open first:** `AUDIT.md`

**Conclusion / status:** s1/s2 are the same ground as s3 (cross-day, not cross-site); same-spot labels repeat poorly; timing errors ≤ 5 cm.

REAL Jackal data (session 3 = 7 Oct 2026; s1 = 26 Sep; s2 = 4 Oct). Context: `docs/plans/CLOSING_WORKPLAN_2026-10-11.md`.
