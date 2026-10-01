# Pipeline log -- 20261001_bev_drone_seed0

argv: `scripts/positive_control_pipeline.py 20261001_bev_drone_seed0 --layout results/20261001_bev_vs_drone/track_seed0/layout.json --settings experiments/20261001_003256_bev_tt_run01_capture/airsim_settings.json --capture experiments/20261001_003256_bev_tt_run01_capture:bev_tt_run01:tt_seed0 --capture experiments/20261001_003405_bev_tt_run02_capture:bev_tt_run02:tt_seed0 --capture experiments/20261001_003518_bev_tt_run03_capture:bev_tt_run03:tt_seed0 --capture experiments/20261001_003627_bev_tt_run04_capture:bev_tt_run04:tt_seed0 --capture experiments/20261001_003740_bev_tt_run05_capture:bev_tt_run05:tt_seed0 --capture experiments/20261001_003849_bev_tt_run06_capture:bev_tt_run06:tt_seed0 --capture experiments/20261001_004001_bev_tt_run07_capture:bev_tt_run07:tt_seed0 --capture experiments/20261001_004111_bev_tt_run08_capture:bev_tt_run08:tt_seed0 --capture experiments/20261001_004223_bev_tt_run09_capture:bev_tt_run09:tt_seed0 --capture experiments/20261001_004344_bev_tt_run10_capture:bev_tt_run10:tt_seed0 --capture experiments/20261001_004504_bev_tt_run11_capture:bev_tt_run11:tt_seed0 --capture experiments/20261001_004624_bev_tt_run12_capture:bev_tt_run12:tt_seed0 --capture experiments/20261001_004736_bev_tt_run13_capture:bev_tt_run13:tt_seed0 --capture experiments/20261001_004856_bev_tt_run14_capture:bev_tt_run14:tt_seed0 --steps dataset,labels,oracle --gate-override max_yaw_rate_rad_s=1.0 --gate-override max_speed_variation_fraction=0.35 --patch-m 2.5 --spacing-m 0.5 --imu-from-motion`

## dataset (build_route_dataset.py)

- time (UTC): 2026-10-01T05:02:55.647923
- interpreter: /home/holetown/ros2_env/bin/python3
- git commit: 85fddb9ea19c17df761a6c7bdb64fc39cbbf32da
- command: `/home/holetown/ros2_env/bin/python3 /home/holetown/resource_aware_exploration/scripts/build_route_dataset.py /home/holetown/resource_aware_exploration/datasets/20261001_bev_drone_seed0 --settings experiments/20261001_003256_bev_tt_run01_capture/airsim_settings.json --capture experiments/20261001_003256_bev_tt_run01_capture:bev_tt_run01:tt_seed0 --capture experiments/20261001_003405_bev_tt_run02_capture:bev_tt_run02:tt_seed0 --capture experiments/20261001_003518_bev_tt_run03_capture:bev_tt_run03:tt_seed0 --capture experiments/20261001_003627_bev_tt_run04_capture:bev_tt_run04:tt_seed0 --capture experiments/20261001_003740_bev_tt_run05_capture:bev_tt_run05:tt_seed0 --capture experiments/20261001_003849_bev_tt_run06_capture:bev_tt_run06:tt_seed0 --capture experiments/20261001_004001_bev_tt_run07_capture:bev_tt_run07:tt_seed0 --capture experiments/20261001_004111_bev_tt_run08_capture:bev_tt_run08:tt_seed0 --capture experiments/20261001_004223_bev_tt_run09_capture:bev_tt_run09:tt_seed0 --capture experiments/20261001_004344_bev_tt_run10_capture:bev_tt_run10:tt_seed0 --capture experiments/20261001_004504_bev_tt_run11_capture:bev_tt_run11:tt_seed0 --capture experiments/20261001_004624_bev_tt_run12_capture:bev_tt_run12:tt_seed0 --capture experiments/20261001_004736_bev_tt_run13_capture:bev_tt_run13:tt_seed0 --capture experiments/20261001_004856_bev_tt_run14_capture:bev_tt_run14:tt_seed0 --gate-override max_yaw_rate_rad_s=1.0 --gate-override max_speed_variation_fraction=0.35 --patch-m 2.5 --spacing-m 0.5 --imu-from-motion`
- exit code: 0
- log: `results/20261001_bev_drone_seed0/logs/dataset_build.log`

## labels

- time (UTC): 2026-10-01T05:02:55.684638
- interpreter: /home/holetown/ros2_env/bin/python3
- git commit: 85fddb9ea19c17df761a6c7bdb64fc39cbbf32da
- output: `datasets/20261001_bev_drone_seed0/surface_labels.json`
- surface_source: layout
- per-surface summary: {"fine_gravel": {"count": 129, "mz_mean": 0.7847896729898063, "mz_std": 0.2538933175651696}, "boundary": {"count": 226, "mz_mean": 0.40652788997300254, "mz_std": 0.5861679374229157}, "smooth": {"count": 130, "mz_mean": 0.01389740146640271, "mz_std": 0.014097932091737021}, "coarse_rock": {"count": 99, "mz_mean": 1.6622093959398656, "mz_std": 0.5648246067758793}}

## oracle

- time (UTC): 2026-10-01T05:02:56.164521
- interpreter: /home/holetown/ros2_env/bin/python3
- git commit: 85fddb9ea19c17df761a6c7bdb64fc39cbbf32da
- output: `results/20261001_bev_drone_seed0/oracle/oracle_summary.json`
- n_samples=584 n_runs=14
- d_rmse=-0.24964 ci=[-0.2910184563253834, -0.21002316307384247] h4_pass=True

