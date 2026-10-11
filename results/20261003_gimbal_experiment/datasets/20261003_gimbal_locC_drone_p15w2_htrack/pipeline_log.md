# Pipeline log -- 20261003_gimbal_locC_drone_p15w2_htrack

argv: `scripts/positive_control_pipeline.py 20261003_gimbal_locC_drone_p15w2_htrack --results-name 20261003_gimbal_experiment/datasets/20261003_gimbal_locC_drone_p15w2_htrack --layout results/20261003_gimbal_experiment/track_C/layout.json --settings experiments/20261003_174025_pgC_run01_capture/airsim_settings.json --capture experiments/20261003_174025_pgC_run01_capture:pgC_run01:track_C:experiments/20261003_174025_pgC_run01_capture/airsim_settings.json --capture experiments/20261003_174152_pgC_run02_capture:pgC_run02:track_C:experiments/20261003_174152_pgC_run02_capture/airsim_settings.json --capture experiments/20261003_174310_pgC_run03_capture:pgC_run03:track_C:experiments/20261003_174310_pgC_run03_capture/airsim_settings.json --capture experiments/20261003_174438_pgC_run04_capture:pgC_run04:track_C:experiments/20261003_174438_pgC_run04_capture/airsim_settings.json --capture experiments/20261003_174556_pgC_run05_capture:pgC_run05:track_C:experiments/20261003_174556_pgC_run05_capture/airsim_settings.json --capture experiments/20261003_174714_pgC_run06_capture:pgC_run06:track_C:experiments/20261003_174714_pgC_run06_capture/airsim_settings.json --capture experiments/20261003_174832_pgC_run07_capture:pgC_run07:track_C:experiments/20261003_174832_pgC_run07_capture/airsim_settings.json --capture experiments/20261003_175001_pgC_run08_capture:pgC_run08:track_C:experiments/20261003_175001_pgC_run08_capture/airsim_settings.json --steps dataset,labels,oracle --gate-override max_yaw_rate_rad_s=1.0 --gate-override max_speed_variation_fraction=0.35 --patch-m 1.5 --spacing-m 0.3 --imu-from-motion --imu-gaps-per-window --label-window-min-s 2.0 --multi-view --drone-projection level --drone-ground husky_track`

## dataset (build_route_dataset.py)

- time (UTC): 2026-10-04T05:57:20.797417
- interpreter: /home/holetown/ros2_env/bin/python3
- git commit: 6274358c17b692002c110eb87e358dc96640878f
- command: `/home/holetown/ros2_env/bin/python3 /home/holetown/resource_aware_exploration/scripts/build_route_dataset.py /home/holetown/resource_aware_exploration/datasets/20261003_gimbal_locC_drone_p15w2_htrack --settings experiments/20261003_174025_pgC_run01_capture/airsim_settings.json --capture experiments/20261003_174025_pgC_run01_capture:pgC_run01:track_C:experiments/20261003_174025_pgC_run01_capture/airsim_settings.json --capture experiments/20261003_174152_pgC_run02_capture:pgC_run02:track_C:experiments/20261003_174152_pgC_run02_capture/airsim_settings.json --capture experiments/20261003_174310_pgC_run03_capture:pgC_run03:track_C:experiments/20261003_174310_pgC_run03_capture/airsim_settings.json --capture experiments/20261003_174438_pgC_run04_capture:pgC_run04:track_C:experiments/20261003_174438_pgC_run04_capture/airsim_settings.json --capture experiments/20261003_174556_pgC_run05_capture:pgC_run05:track_C:experiments/20261003_174556_pgC_run05_capture/airsim_settings.json --capture experiments/20261003_174714_pgC_run06_capture:pgC_run06:track_C:experiments/20261003_174714_pgC_run06_capture/airsim_settings.json --capture experiments/20261003_174832_pgC_run07_capture:pgC_run07:track_C:experiments/20261003_174832_pgC_run07_capture/airsim_settings.json --capture experiments/20261003_175001_pgC_run08_capture:pgC_run08:track_C:experiments/20261003_175001_pgC_run08_capture/airsim_settings.json --gate-override max_yaw_rate_rad_s=1.0 --gate-override max_speed_variation_fraction=0.35 --patch-m 1.5 --spacing-m 0.3 --imu-from-motion --label-window-min-s 2.0 --multi-view --imu-gaps-per-window --drone-ground husky_track`
- exit code: 0
- log: `results/20261003_gimbal_experiment/datasets/20261003_gimbal_locC_drone_p15w2_htrack/logs/dataset_build.log`

## labels

- time (UTC): 2026-10-04T05:57:20.832368
- interpreter: /home/holetown/ros2_env/bin/python3
- git commit: 6274358c17b692002c110eb87e358dc96640878f
- output: `datasets/20261003_gimbal_locC_drone_p15w2_htrack/surface_labels.json`
- surface_source: layout
- per-surface summary: {"smooth": {"count": 91, "mz_mean": 0.03234258604515449, "mz_std": 0.03706016960430362}, "boundary": {"count": 183, "mz_mean": 0.5583835188908723, "mz_std": 0.6707172814338143}, "coarse_rock": {"count": 92, "mz_mean": 1.6509557039391198, "mz_std": 0.5948524682114196}, "fine_gravel": {"count": 74, "mz_mean": 0.9025227575643271, "mz_std": 0.2499321770882161}}

## oracle

- time (UTC): 2026-10-04T05:57:21.225974
- interpreter: /home/holetown/ros2_env/bin/python3
- git commit: 6274358c17b692002c110eb87e358dc96640878f
- output: `results/20261003_gimbal_experiment/datasets/20261003_gimbal_locC_drone_p15w2_htrack/oracle/oracle_summary.json`
- n_samples=440 n_runs=8
- d_rmse=-0.22346 ci=[-0.29186806833399953, -0.14012583369271267] h4_pass=True

