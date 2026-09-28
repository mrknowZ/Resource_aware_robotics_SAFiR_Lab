# Field readiness check — 2026-09-26 (indoor, robot stationary)

Field laptop (`enp2s0` 192.168.131.100) cabled to `cpr-j100-0751` (192.168.131.1).
Checkout: `~/rae_field` = `origin/main` @ `08b343d`, created as a git worktree with LFS smudge off;
the old `field/jackal-stationary-20260914` checkout and its stash were not touched.
Read-only: no robot parameters, services, controllers or motion commands were changed or sent.

## Result: BLOCKED for outdoor recording (3 blockers)

| # | Blocker | Evidence | Fix (human-applied) |
|---|---|---|---|
| B1 | Laptop disk 97% full, 8.1 GB free; recorder requires 20 GiB free | `df -h ~`; `~/Videos/Screencasts` = 139 GB; no external drive attached (`lsblk`) | Move/delete screencasts or attach an external SSD and record to it |
| B2 | TF conflict `imu_0_link` parents `chassis_link` (static) + `odom` (dynamic, 50 Hz) | `preflight_indoor.json`; live `/j100_0751/imu_filter_madgwick` params `publish_tf=True`, `use_mag=True`, `fixed_frame=odom` | Root cause **confirmed**: generated `imu_filter.yaml` keys params under `imu_filter_node`, but the launched node is `imu_filter_madgwick` (upstream `clearpath_platform` 0.3.4 default vs generator 1.3.11), so the file's `publish_tf: False` is never applied. Patch: `robot_yaml_proposed.diff` (extras for `imu_filter_madgwick`) |
| B3 | D435 color/depth topics missing | D435 enumerated on USB 3 (`8086:0b07`, bus 002); `ros-humble-realsense2-camera` 4.58.2 installed; **no `camera` entry in `robot.yaml`** | Add camera entry (same diff). Mount `xyz/rpy` must be measured first. After restart, compare topic names with `config/field/j100_0751_recording.json` candidates (Clearpath may publish `color/image`, not `color/image_raw`) |

## Passing streams (10 s preflight)

IMU `sensors/imu_0/data` 503 msgs (~50 Hz; `data_raw` also exists), odom 501 (~50 Hz),
VLP-16 points 99 (~10 Hz), scan 99, TF 1168, tf_static 1, battery 10 (29.12 V, 1.64 A), diagnostics 110.

## Other findings

- Clocks: robot NTP-synchronised (`timedatectl`), UTC; laptop/robot wall clock agree within the SSH round trip. `chronyc` not installed on the robot. Header-vs-receipt offsets in preflight are ~ms.
- GNSS: `microstrain_inertial_driver` for the GQ7 exits at boot (no `/dev/microstrain_main`, no MicroStrain USB device). `/sensors/gps_1/fix` comes from `nmea_topic_driver` with repeated invalid-checksum warnings; 16/16 fixes invalid indoors. Outdoor check still pending. The EKF `imu1` (`sensors/gps_1/imu/data`) input therefore does not exist.
- IMU band: 50 Hz cannot support the 1–30 Hz label; preflight warns as designed. Use the declared lower band (plan: candidate 1–20 Hz) unless a higher rate is verified.
- `platform/odom` was absent from one `ros2 topic list` but preflight received 501 messages on it (discovery timing).
- Commands appear on `platform/cmd_vel_unstamped` (Twist); config's optional `{ns}/cmd_vel` TwistStamped not observed. Optional; not a blocker.
- DJI files in `~/Videos` are dated `1999-12-31`: the drone clock is unset. Filenames cannot be used for timing; use visible sync events (runbook §4).
- `pytest scripts/field/tests`: 18 passed.

## Applying B2/B3 (human, robot secured, e-stop engaged)

Restarting `clearpath-robot` relaunches the drive controllers, so a human does this.

```bash
ssh administrator@192.168.131.1
sudo cp /etc/clearpath/robot.yaml /etc/clearpath/robot.yaml.bak_20260926
sudo nano /etc/clearpath/robot.yaml          # apply robot_yaml_proposed.diff; set measured camera xyz/rpy
sudo systemctl restart clearpath-robot
# rollback: sudo cp /etc/clearpath/robot.yaml.bak_20260926 /etc/clearpath/robot.yaml && sudo systemctl restart clearpath-robot
```

Acceptance (laptop): `ros2 param get /j100_0751/imu_filter_madgwick publish_tf` → False;
`ros2 topic list | grep camera_0`; then a new preflight must report no TF conflict and no missing camera.
If the extras key is not merged into the imu filter params, fall back to editing the generated
`/etc/clearpath/platform/config/imu_filter.yaml` key — but that file is regenerated on restart, so confirm persistence.

## Files

- `preflight_indoor.json` — preflight report 20260926T163021Z
- `robot.yaml.live_20260926`, `imu_filter.yaml.live_20260926` — live robot config snapshots
- `robot_yaml_proposed.diff` — proposed change (not applied)
