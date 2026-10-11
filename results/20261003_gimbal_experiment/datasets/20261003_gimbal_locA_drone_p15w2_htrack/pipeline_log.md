# Pipeline log -- 20261003_gimbal_locA_drone_p15w2_htrack

argv: `scripts/positive_control_pipeline.py 20261003_gimbal_locA_drone_p15w2_htrack --results-name 20261003_gimbal_experiment/datasets/20261003_gimbal_locA_drone_p15w2_htrack --layout results/20261003_gimbal_experiment/track_A/layout.json --settings experiments/20261003_175209_pgA_run01_capture/airsim_settings.json --capture experiments/20261003_175209_pgA_run01_capture:pgA_run01:track_A:experiments/20261003_175209_pgA_run01_capture/airsim_settings.json --capture experiments/20261003_175324_pgA_run02_capture:pgA_run02:track_A:experiments/20261003_175324_pgA_run02_capture/airsim_settings.json --capture experiments/20261003_175602_pgA_run04_capture:pgA_run04:track_A:experiments/20261003_175602_pgA_run04_capture/airsim_settings.json --capture experiments/20261003_175730_pgA_run05_capture:pgA_run05:track_A:experiments/20261003_175730_pgA_run05_capture/airsim_settings.json --capture experiments/20261003_175855_pgA_run06_capture:pgA_run06:track_A:experiments/20261003_175855_pgA_run06_capture/airsim_settings.json --capture experiments/20261003_180015_pgA_run07_capture:pgA_run07:track_A:experiments/20261003_180015_pgA_run07_capture/airsim_settings.json --capture experiments/20261003_180150_pgA_run08_capture:pgA_run08:track_A:experiments/20261003_180150_pgA_run08_capture/airsim_settings.json --steps dataset,labels,oracle --gate-override max_yaw_rate_rad_s=1.0 --gate-override max_speed_variation_fraction=0.35 --patch-m 1.5 --spacing-m 0.3 --imu-from-motion --imu-gaps-per-window --label-window-min-s 2.0 --multi-view --drone-projection level --drone-ground husky_track`

## dataset (build_route_dataset.py)

- time (UTC): 2026-10-04T05:59:19.578533
- interpreter: /home/holetown/ros2_env/bin/python3
- git commit: 0918871e99e522a98213ba43ef024dfc08913e53
- command: `/home/holetown/ros2_env/bin/python3 /home/holetown/resource_aware_exploration/scripts/build_route_dataset.py /home/holetown/resource_aware_exploration/datasets/20261003_gimbal_locA_drone_p15w2_htrack --settings experiments/20261003_175209_pgA_run01_capture/airsim_settings.json --capture experiments/20261003_175209_pgA_run01_capture:pgA_run01:track_A:experiments/20261003_175209_pgA_run01_capture/airsim_settings.json --capture experiments/20261003_175324_pgA_run02_capture:pgA_run02:track_A:experiments/20261003_175324_pgA_run02_capture/airsim_settings.json --capture experiments/20261003_175602_pgA_run04_capture:pgA_run04:track_A:experiments/20261003_175602_pgA_run04_capture/airsim_settings.json --capture experiments/20261003_175730_pgA_run05_capture:pgA_run05:track_A:experiments/20261003_175730_pgA_run05_capture/airsim_settings.json --capture experiments/20261003_175855_pgA_run06_capture:pgA_run06:track_A:experiments/20261003_175855_pgA_run06_capture/airsim_settings.json --capture experiments/20261003_180015_pgA_run07_capture:pgA_run07:track_A:experiments/20261003_180015_pgA_run07_capture/airsim_settings.json --capture experiments/20261003_180150_pgA_run08_capture:pgA_run08:track_A:experiments/20261003_180150_pgA_run08_capture/airsim_settings.json --gate-override max_yaw_rate_rad_s=1.0 --gate-override max_speed_variation_fraction=0.35 --patch-m 1.5 --spacing-m 0.3 --imu-from-motion --label-window-min-s 2.0 --multi-view --imu-gaps-per-window --drone-ground husky_track`
- exit code: 0
- log: `results/20261003_gimbal_experiment/datasets/20261003_gimbal_locA_drone_p15w2_htrack/logs/dataset_build.log`

## labels

- time (UTC): 2026-10-04T05:59:19.613943
- interpreter: /home/holetown/ros2_env/bin/python3
- git commit: 0918871e99e522a98213ba43ef024dfc08913e53
- output: `datasets/20261003_gimbal_locA_drone_p15w2_htrack/surface_labels.json`
- surface_source: layout
- per-surface summary: {"fine_gravel": {"count": 103, "mz_mean": 0.8249002060522634, "mz_std": 0.34545384155714004}, "boundary": {"count": 172, "mz_mean": 0.42642584469297345, "mz_std": 0.6281298798043385}, "smooth": {"count": 97, "mz_mean": 0.018575933081607154, "mz_std": 0.02398265500004937}, "coarse_rock": {"count": 72, "mz_mean": 1.5579952948695435, "mz_std": 0.5914582957167007}}

## oracle

- time (UTC): 2026-10-04T05:59:20.020311
- interpreter: /home/holetown/ros2_env/bin/python3
- git commit: 0918871e99e522a98213ba43ef024dfc08913e53
- output: `results/20261003_gimbal_experiment/datasets/20261003_gimbal_locA_drone_p15w2_htrack/oracle/oracle_summary.json`
- n_samples=444 n_runs=7
- d_rmse=-0.20011 ci=[-0.2675883411321568, -0.12622437680884874] h4_pass=True

