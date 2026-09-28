# Handoff — 2026-09-28

Current state for the next session. **Overwrite this file at the end of every session, don't append** (rule in
`AGENTS.md`); git keeps the history, and older dated handoffs are in `docs/handoffs/`.

## Verified (with evidence)
- **Positive control passed (simulation only).** LORO ΔRMSE vs constant (RMSE 0.580): ResNet18 −0.355, DINOv2 −0.339,
  DINOv3 −0.314. Held-out permuted track: −0.161 / −0.187 / −0.199; colour-only and position-only fail. No robust
  backbone ranking. Evidence: `results/20260926_positive_control_eval/RESULTS.md`, commit 08b343d.
- **Physical Jackal signals (offline, from the 2026-09-14 stationary bag, sha256 6747fd74…).** IMU
  `/j100_0751/sensors/imu_0/data` at 50.0 Hz, so the label band is ≤ ~20 Hz; the BMS current is positive while
  discharging; GNSS has no fix; the bag has no camera or point cloud. Evidence: `docs/SIGNAL_AUDIT_2026-09-28.md`,
  `results/20260928_signal_audit/`, commit b603b11. The robot was **not** reachable live from the desktop.

## Changed (commits)
- b603b11: read-only signal audit, `scripts/field/bag_signal_audit.py`, `scripts/field/bag_tf_dump.py`.
- This session also added the end-of-session handoff rule to `AGENTS.md` and created this file.

## Running or left open
- Nothing is running: no simulator process, no scheduled jobs (checked with `ps` and `crontab -l`, 2026-09-28).
- The positive-control programme is DONE (`docs/plans/POSITIVE_CONTROL_PROGRESS.md`).

## Open blockers (first outdoor pilot; full ranked list in `docs/SIGNAL_AUDIT_2026-09-28.md`)
1. The camera and point cloud were missing in the last recording, but the recorder requires both. The user must decide:
   vibration-only pilot, or make them publish.
2. `label_band_hz` is still [1, 30] in `config/field/j100_0751_recording.json`; it must be ≤ ~20 Hz for a 50 Hz IMU.
3. There is no position reference for patches (no GNSS fix): it needs a marker on the robot or RTK.
4. Unknown: whether the drone writes SRT/telemetry, and the clock-sync status (chrony).

## Next gate
The field-laptop preflight passes: run the read-only commands at the end of the audit on the field laptop
(`record_outdoor.py preflight`, `ros2 topic hz` on the IMU, `chronyc tracking`) and turn each UNKNOWN into VERIFIED or
NOT FOUND. The robot is not moved.
