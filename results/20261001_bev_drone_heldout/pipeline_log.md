# Pipeline log -- 20261001_bev_drone_heldout

argv: `scripts/positive_control_pipeline.py 20261001_bev_drone_heldout --layout results/20261001_bev_vs_drone/track_seed1/layout.json --settings experiments/20261001_003256_bev_tt_run01_capture/airsim_settings.json --capture experiments/20261001_005053_bev_tth_run01_capture:bev_tth_run01:tt_seed1 --capture experiments/20261001_005203_bev_tth_run02_capture:bev_tth_run02:tt_seed1 --capture experiments/20261001_005315_bev_tth_run03_capture:bev_tth_run03:tt_seed1 --capture experiments/20261001_005433_bev_tth_run04_capture:bev_tth_run04:tt_seed1 --capture experiments/20261001_005546_bev_tth_run05_capture:bev_tth_run05:tt_seed1 --capture experiments/20261001_005706_bev_tth_run06_capture:bev_tth_run06:tt_seed1 --capture experiments/20261001_005819_bev_tth_run07_capture:bev_tth_run07:tt_seed1 --capture experiments/20261001_005928_bev_tth_run08_capture:bev_tth_run08:tt_seed1 --steps dataset,labels,oracle --gate-override max_yaw_rate_rad_s=1.0 --gate-override max_speed_variation_fraction=0.35 --patch-m 2.5 --spacing-m 0.5 --imu-from-motion`

## dataset (build_route_dataset.py)

- time (UTC): 2026-10-01T05:03:10.545237
- interpreter: /home/holetown/ros2_env/bin/python3
- git commit: 85fddb9ea19c17df761a6c7bdb64fc39cbbf32da
- command: `/home/holetown/ros2_env/bin/python3 /home/holetown/resource_aware_exploration/scripts/build_route_dataset.py /home/holetown/resource_aware_exploration/datasets/20261001_bev_drone_heldout --settings experiments/20261001_003256_bev_tt_run01_capture/airsim_settings.json --capture experiments/20261001_005053_bev_tth_run01_capture:bev_tth_run01:tt_seed1 --capture experiments/20261001_005203_bev_tth_run02_capture:bev_tth_run02:tt_seed1 --capture experiments/20261001_005315_bev_tth_run03_capture:bev_tth_run03:tt_seed1 --capture experiments/20261001_005433_bev_tth_run04_capture:bev_tth_run04:tt_seed1 --capture experiments/20261001_005546_bev_tth_run05_capture:bev_tth_run05:tt_seed1 --capture experiments/20261001_005706_bev_tth_run06_capture:bev_tth_run06:tt_seed1 --capture experiments/20261001_005819_bev_tth_run07_capture:bev_tth_run07:tt_seed1 --capture experiments/20261001_005928_bev_tth_run08_capture:bev_tth_run08:tt_seed1 --gate-override max_yaw_rate_rad_s=1.0 --gate-override max_speed_variation_fraction=0.35 --patch-m 2.5 --spacing-m 0.5 --imu-from-motion`
- exit code: 0
- log: `results/20261001_bev_drone_heldout/logs/dataset_build.log`

## labels

- time (UTC): 2026-10-01T05:03:10.569113
- interpreter: /home/holetown/ros2_env/bin/python3
- git commit: 85fddb9ea19c17df761a6c7bdb64fc39cbbf32da
- output: `datasets/20261001_bev_drone_heldout/surface_labels.json`
- surface_source: layout
- per-surface summary: {"coarse_rock": {"count": 58, "mz_mean": 1.5434392299045963, "mz_std": 0.5304882075413517}, "boundary": {"count": 134, "mz_mean": 0.42068648222740673, "mz_std": 0.5166234392097652}, "fine_gravel": {"count": 89, "mz_mean": 0.7669096609108703, "mz_std": 0.3034561233649307}, "smooth": {"count": 64, "mz_mean": 0.007440591076109297, "mz_std": 0.009381275648656776}}

## oracle

- time (UTC): 2026-10-01T05:03:10.895578
- interpreter: /home/holetown/ros2_env/bin/python3
- git commit: 85fddb9ea19c17df761a6c7bdb64fc39cbbf32da
- output: `results/20261001_bev_drone_heldout/oracle/oracle_summary.json`
- n_samples=345 n_runs=8
- d_rmse=-0.21175 ci=[-0.26945031516276274, -0.1501244546650806] h4_pass=True

