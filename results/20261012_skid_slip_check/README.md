# 20261012_skid_slip_check

**What:** first look at slip on the skid-steer Jackal from its two motor sides (REAL, session 3 run R1, 7 Oct).
Turn rate from the wheels, (v_right − v_left) / B_eff, is compared with the turn rate the IMU gyro measures (gz).
A gap means the wheels and the body disagree, i.e. skidding/slip.

**Made by:** `yaw_slip.py` (this folder; numpy, CPU, seconds — light table read, no GPU path needed). Output: `output.txt`.
Inputs: `datasets/field/20261007_jackal_outdoor_s3/20261007T212358Z_j100_0751_s3_clean_v1/tables/`
(`platform__motors__feedback`, 50 Hz per-side `measured_velocity` in rad/s; `sensors__imu_0__data_raw`), wheel radius
0.098 m (assumed: 5.5 rad/s × 0.098 = 0.54 m/s matches the wheel speed), segments from
`results/20261011_outcome_labels/s3r1/s3r1_segment_2p5m.csv`, surfaces from `results/20261012_SAFIR_dataset/labels/labels_all.csv`.

## Result (preliminary)
- Fitted effective track B_eff = 0.522 m; corr(wheel turn, gyro turn) = 0.75 while moving.
- Straight 2.5 m segments (n = 251): median |wheel − gyro| turn-rate gap ≈ 0.06 (packed gravel) to 0.13 rad/s (grass,
  n = 3). Most segments have no surface label (183) and per-surface counts are tiny: no surface ranking is claimed.
- Spearman(gap, motor energy) = 0.81; Spearman(gap, Mz) = 0.11. The gap follows energy, not vibration. Confounds not
  removed: gyro bias, steering corrections, slope.
- Limit: this sees **turning (yaw) slip**. Straight-line slip (both sides spin equally) is invisible without an
  outside speed reference (drone cone track).
