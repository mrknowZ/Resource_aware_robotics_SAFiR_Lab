# Jackal stationary sensor diagnosis and fix plan

Status: offline diagnosis completed; live checks pending on the connected field laptop. Desktop ping failed and its robot route uses campus Wi-Fi. The user confirms the laptop is connected to the powered stationary robot. No remote credentials or onboard access are available in this task. No fixes are claimed applied.

## 1. Capture live evidence before changes

On the field laptop, in its working ROS shell, run the supplied read-only script after transferring it:

```bash
bash scripts/field/collect_stationary_diagnostics.sh /tmp/jackal_sensor_diagnostics_01 /j100_0751
```

The output directory must not exist. Missing commands and eight-second command timeouts are recorded. The tf2_echo timeout is expected for a streaming tool. The script queries graph endpoints, selected parameter names/values and the clock on the machine where it runs. It does not SSH, replay bags, install anything, change parameters, restart services or publish motion commands. It needs the existing correct domain/middleware settings; it does not impose new ones.

From an existing authorized onboard shell, separately run `timedatectl show -p NTPSynchronized -p NTP -p Timezone`, `chronyc tracking`, and `chronyc sources -v`. Capture command availability/results on both machines. Do not install or reconfigure clock software merely because a command is absent. Identify the actual IMU model and installed driver version from the robot's existing hardware/configuration inventory; don't guess the device from a topic name. Share only relevant redacted configuration, not credentials or whole process environments.

## 2. Clock diagnosis, then a reviewed fix if needed

Compare time-service status, reference source and offsets for laptop/onboard. A sensor hardware clock may differ from both OS clocks; inspect driver timestamp conversion. The bag has some headers ahead of storage time by milliseconds, but this alone does not prove which host or sensor is incorrect. Do not rewrite raw timestamps or set arbitrary offsets.

If clocks are demonstrably unsynchronized, prepare the smallest compatible configuration for a common reference (possibly a local reference for isolated field networking), with backup and rollback. A human applies any service/configuration action while the robot is secured, outside recording. Record measured residual uncertainty and drift; the timing budget must be based on speed and allowable spatial registration error, not an arbitrary universal millisecond threshold.

Acceptance: documented clock relationship and repeat recording consistent with the chosen alignment budget; real-time configuration on relevant nodes.

## 3. Identify IMU TF ownership, then remove only the confirmed duplicate

Observed: static `chassis_link -> imu_0_link`, dynamic `odom -> imu_0_link`. Live `topic info --verbose` identifies candidate TF publisher nodes; inspect their selected parameters and subscriptions. Do not infer publisher identity from a bag topic alone.

Candidate, not confirmed: the locally installed Humble imu_filter_madgwick defaults include `publish_tf: true`, `fixed_frame: odom`, `reverse_tf: false`. This matches the duplicate orientation-transform pattern; it is not evidence the real robot runs that node/configuration.

If confirmed that a filter is publishing an optional orientation/debug TF while the robot description owns the physical mount, prepare a node-scoped configuration setting `publish_tf: false` for that filter, retaining its IMU topic and the physical static mount. Do not indiscriminately disable robot_state_publisher or sensor drivers. Verify parameter mutability/persistence and downstream dependencies first. If a visualization frame is genuinely needed, use a separate non-conflicting frame instead. A human applies the reviewed configuration/service action.

Acceptance: each child has one authoritative parent, physical mount unchanged, IMU topic still valid, odom-to-base and odom-to-LiDAR lookup valid. Retain before/after configs and rollback commands.

## 4. Check IMU bias, units and axes

The existing 87-second bag has a stable pitch-rate offset in each third: approximately -0.04086, -0.04080, -0.04077 rad/s. It is not just a startup transient within that recording. Device model, warm-up state, mounting, units, calibration flags and raw-vs-filtered topics are unknown.

Identify those facts. Repeat a warm stationary sample after the documented device warm-up; inspect all axes and compare raw/filtered angular velocity if both exist. Apply only the device's documented calibration, with human execution where onboard configuration changes are involved. Do not subtract an arbitrary mean from all future motion measurements. Any software bias correction must be calibrated on independent stationary data, applied in the correct axes, and versioned with uncertainty/temperature limits.

Acceptance: offset explained or corrected with documented residual against device specifications and downstream label error budget; no unexplained rate while independently known stationary.

## 5. Resolve sampling for the research metric

50 Hz header rate is confirmed. Identify supported hardware/driver rates and filtering. Prefer verified 100 Hz or higher acquisition for the original 1–30 Hz vibration metric, if supported; do not invent a rate parameter or change the IMU node blindly.

If unsupported, preregister a lower-band adaptation (candidate 1–20 Hz) with verified anti-alias support. Do not claim upsampling recovers missing frequencies. Re-record after any approved device change. Acceptance: actual timing/jitter and filtering support the selected band, with model/platform and label configuration preserved.

## 6. Recheck RViz after clocks/TF

Offline analysis found all 863 scan timestamps inside the recorded odometry-TF range. Estimated waiting for bracketing TF/static data was at most 53.42 ms (95th percentile 15.46 ms), based on bag storage order. This is not a reconstruction of live RViz scheduling; a larger queue is not justified by this estimate alone.

Static TF stamps from an earlier startup are normal for time-invariant transforms; their age alone is not a fault. Preserve transient-local static-TF delivery. Verify TF at scan timestamps, not just latest lookup. Compare a minimal LiDAR+TF view with other heavy displays disabled manually, record warning timestamps and system load, and verify discovered QoS compatibility. Change queue depth only when observed live latency/backpressure supports it, one setting at a time with before/after results.

Acceptance: bounded visible stationary RViz sample with explained/absent queue warnings and fresh sensor/TF data; bag continuity checked separately.

## 7. Repeat validation and close individual issues

Collect a new human-confirmed stationary bag after reviewed changes. Preserve the original bag. Re-run the bag inspector and compare counts, header intervals, static/dynamic TF parents, bias statistics and clock offsets. Close each issue only on evidence; all thresholds must be documented before claiming PASS. GNSS configuration remains unchanged; user reports repair, indoor reception unavailable, outdoor verification deferred.

No outdoor moving collection or M2 research dataset generation until these issues are understood. UAV imagery and calibration remain separate prerequisites.

## Evidence and sources

- `experiments/20260914_jackal_sensor_diagnosis/timing_bias.json` and `analyze_timing.py`: fresh offline results, no correction applied.
- `experiments/20260914_field_desktop_validation/report.md`: hashes, counts and earlier findings.
- Local installed `/opt/ros/humble/share/imu_filter_madgwick/config/imu_filter.yaml`: inspected on desktop only.
- [Humble imu_filter_madgwick documentation](https://docs.ros.org/en/humble/p/imu_filter_madgwick/) and [changelog](https://docs.ros.org/en/humble/p/imu_filter_madgwick/__CHANGELOG.html): filter/TF behavior context, not verification of the field deployment.

The collector passed shell syntax validation. It has not been executed on the robot network from this desktop. No Git push or remote configuration occurred.
