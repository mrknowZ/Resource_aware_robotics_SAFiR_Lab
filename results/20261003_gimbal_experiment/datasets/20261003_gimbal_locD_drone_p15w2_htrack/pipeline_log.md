# Pipeline log -- 20261003_gimbal_locD_drone_p15w2_htrack

argv: `scripts/positive_control_pipeline.py 20261003_gimbal_locD_drone_p15w2_htrack --results-name 20261003_gimbal_experiment/datasets/20261003_gimbal_locD_drone_p15w2_htrack --layout results/20261003_gimbal_experiment/track_D/layout.json --settings experiments/20261003_172732_pgD_run01_capture/airsim_settings.json --capture experiments/20261003_172732_pgD_run01_capture:pgD_run01:track_D:experiments/20261003_172732_pgD_run01_capture/airsim_settings.json --capture experiments/20261003_172851_pgD_run02_capture:pgD_run02:track_D:experiments/20261003_172851_pgD_run02_capture/airsim_settings.json --capture experiments/20261003_173011_pgD_run03_capture:pgD_run03:track_D:experiments/20261003_173011_pgD_run03_capture/airsim_settings.json --capture experiments/20261003_173131_pgD_run04_capture:pgD_run04:track_D:experiments/20261003_173131_pgD_run04_capture/airsim_settings.json --capture experiments/20261003_173342_pgD_run05_capture:pgD_run05:track_D:experiments/20261003_173342_pgD_run05_capture/airsim_settings.json --capture experiments/20261003_173502_pgD_run06_capture:pgD_run06:track_D:experiments/20261003_173502_pgD_run06_capture/airsim_settings.json --capture experiments/20261003_173622_pgD_run07_capture:pgD_run07:track_D:experiments/20261003_173622_pgD_run07_capture/airsim_settings.json --capture experiments/20261003_173741_pgD_run08_capture:pgD_run08:track_D:experiments/20261003_173741_pgD_run08_capture/airsim_settings.json --steps dataset,labels,oracle --gate-override max_yaw_rate_rad_s=1.0 --gate-override max_speed_variation_fraction=0.35 --patch-m 1.5 --spacing-m 0.3 --imu-from-motion --imu-gaps-per-window --label-window-min-s 2.0 --multi-view --drone-projection level --drone-ground husky_track`

## dataset (build_route_dataset.py)

- time (UTC): 2026-10-04T05:55:29.974217
- interpreter: /home/holetown/ros2_env/bin/python3
- git commit: 6274358c17b692002c110eb87e358dc96640878f
- command: `/home/holetown/ros2_env/bin/python3 /home/holetown/resource_aware_exploration/scripts/build_route_dataset.py /home/holetown/resource_aware_exploration/datasets/20261003_gimbal_locD_drone_p15w2_htrack --settings experiments/20261003_172732_pgD_run01_capture/airsim_settings.json --capture experiments/20261003_172732_pgD_run01_capture:pgD_run01:track_D:experiments/20261003_172732_pgD_run01_capture/airsim_settings.json --capture experiments/20261003_172851_pgD_run02_capture:pgD_run02:track_D:experiments/20261003_172851_pgD_run02_capture/airsim_settings.json --capture experiments/20261003_173011_pgD_run03_capture:pgD_run03:track_D:experiments/20261003_173011_pgD_run03_capture/airsim_settings.json --capture experiments/20261003_173131_pgD_run04_capture:pgD_run04:track_D:experiments/20261003_173131_pgD_run04_capture/airsim_settings.json --capture experiments/20261003_173342_pgD_run05_capture:pgD_run05:track_D:experiments/20261003_173342_pgD_run05_capture/airsim_settings.json --capture experiments/20261003_173502_pgD_run06_capture:pgD_run06:track_D:experiments/20261003_173502_pgD_run06_capture/airsim_settings.json --capture experiments/20261003_173622_pgD_run07_capture:pgD_run07:track_D:experiments/20261003_173622_pgD_run07_capture/airsim_settings.json --capture experiments/20261003_173741_pgD_run08_capture:pgD_run08:track_D:experiments/20261003_173741_pgD_run08_capture/airsim_settings.json --gate-override max_yaw_rate_rad_s=1.0 --gate-override max_speed_variation_fraction=0.35 --patch-m 1.5 --spacing-m 0.3 --imu-from-motion --label-window-min-s 2.0 --multi-view --imu-gaps-per-window --drone-ground husky_track`
- exit code: 0
- log: `results/20261003_gimbal_experiment/datasets/20261003_gimbal_locD_drone_p15w2_htrack/logs/dataset_build.log`

## labels

- time (UTC): 2026-10-04T05:55:30.021800
- interpreter: /home/holetown/ros2_env/bin/python3
- git commit: 6274358c17b692002c110eb87e358dc96640878f
- output: `datasets/20261003_gimbal_locD_drone_p15w2_htrack/surface_labels.json`
- surface_source: layout
- per-surface summary: {"coarse_rock": {"count": 99, "mz_mean": 1.4058605455198967, "mz_std": 0.5485910361280536}, "boundary": {"count": 216, "mz_mean": 0.33341568781932385, "mz_std": 0.5022913523301565}, "smooth": {"count": 139, "mz_mean": 0.0003868157776088662, "mz_std": 0.00039918746418293803}, "fine_gravel": {"count": 121, "mz_mean": 0.8600457355136342, "mz_std": 0.30992274675702247}}

## oracle

- time (UTC): 2026-10-04T05:55:30.509146
- interpreter: /home/holetown/ros2_env/bin/python3
- git commit: 6274358c17b692002c110eb87e358dc96640878f
- output: `results/20261003_gimbal_experiment/datasets/20261003_gimbal_locD_drone_p15w2_htrack/oracle/oracle_summary.json`
- n_samples=575 n_runs=8
- d_rmse=-0.22076 ci=[-0.2654749085381229, -0.1799457786546222] h4_pass=True

