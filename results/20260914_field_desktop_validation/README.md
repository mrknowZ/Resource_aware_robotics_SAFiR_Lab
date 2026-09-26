# 20260914_field_desktop_validation — desktop check of the real Jackal stationary bag

**Date:** 2026-09-14 · **Status: integrity and decode checks passed; sensor acceptance needs follow-up**
(`validation.json` → `classification: integrity_and_decode_pass; sensor_acceptance_requires_followup`). This is
the only folder in `results/` built from **real robot data**, and the robot was stationary: no terrain label was
generated. The write-up is `experiments/20260914_field_desktop_validation/report.md` (script `validate.py`
there).

## What was run

A read-only check of the real Jackal (`j100_0751`) stationary bag
`20260914T185302Z_j100_0751_stationary_final`, from branch `field/jackal-stationary-20260914` at commit
`06c944cc`, in a separate checkout (`/home/holetown/jackal_field_validation_06c944c`, outside this repository).
Hashes of the DB3, metadata and manifest were compared; every message was decoded; timing, TF and sensor
statistics were computed. No replay, no ROS node, no robot connection.

## Headline numbers (from `validation.json` and `report.md`)

- Hashes match; 20,680 messages over 87.02 s, 7 topics, no decode errors (the protocol asked for 60 s).
- IMU `/j100_0751/sensors/imu_0/data`: 4,353 messages, median 50 Hz — so the paper's 1–30 Hz label band is not
  supported by this IMU.
- LiDAR scan: 863 messages, median 9.915 Hz. Odometry: 4,352. GNSS: 870 fixes, **all invalid**. Battery: 87.
- TF conflict: `imu_0_link` has two parents (`chassis_link` in static TF, `odom` in dynamic TF).
- Other findings needing follow-up: a stationary pitch-rate offset (≈ −0.041 rad/s), odometry and scan header
  timestamps ahead of bag storage time, no camera or aerial imagery — so no paired dataset (M2/M3 blocked).

## Contents

| File | What it is |
|---|---|
| `validation.json` | hashes, duration, message counts, TF parent conflict, notes, classification |
| `bag_inventory.json` | per-topic storage timing and counts of the bag |

Both tracked in git. The bag itself is not in this repository (see the checkout path above).
