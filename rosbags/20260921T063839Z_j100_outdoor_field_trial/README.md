# 20260921T063839Z_j100_outdoor_field_trial — real Jackal outdoor recording that captured no sensor data

**Date:** 2026-09-21 · **Source:** real Clearpath Jackal, outdoor field trial. **Status: failed recording —
not usable.** The bag contains only 2 `/tf_static` messages: no IMU, odometry, LiDAR, camera or battery data.

## Files

| File | What it is |
|---|---|
| `20260921T063839Z_j100_outdoor_field_trial_0.db3` | the bag (SQLite, 24,576 bytes, Git LFS) |
| `metadata.yaml` | rosbag2 metadata |

## From `metadata.yaml`

Storage `sqlite3`; **2 messages**, both on `/tf_static` (tf2_msgs/TFMessage); duration 45,480 ns (0.00005 s);
starting time 1,789,972,720.50 s since epoch.

## What is known about the failure

`experiments/20260921_outdoor_capture_software/` audited this bag read-only
(`existing_failed_bag_audit.json`, `existing_failed_bag_audit_final.json`): `status: blocked`, every required
stream (IMU, odometry, points, RGB, depth, TF, battery) has 0 messages. The same folder's README says the old
field shell recorder used the wrong namespace and accepted partial topics, and replaced it with a passive Python
recorder with explicit topic configuration for `/j100_0751`. Whether that recorder bug caused this particular
empty bag is not stated there (unverified). The bag was not modified (hashes matched between audits).
