# Pipeline log -- 20261002_paper_locD_drone_p15_strict

argv: `scripts/positive_control_pipeline.py 20261002_paper_locD_drone_p15_strict --results-name 20261002_paper_completion/datasets/20261002_paper_locD_drone_p15_strict --layout results/20261002_third_location/track_D/layout.json --settings experiments/20261002_031437_pcD_run01_capture/airsim_settings.json --capture experiments/20261002_031437_pcD_run01_capture:pcD_run01:track_D:experiments/20261002_031437_pcD_run01_capture/airsim_settings.json --capture experiments/20261002_031601_pcD_run02_capture:pcD_run02:track_D:experiments/20261002_031601_pcD_run02_capture/airsim_settings.json --capture experiments/20261002_031805_pcD_run04_capture:pcD_run04:track_D:experiments/20261002_031805_pcD_run04_capture/airsim_settings.json --capture experiments/20261002_031921_pcD_run05_capture:pcD_run05:track_D:experiments/20261002_031921_pcD_run05_capture/airsim_settings.json --steps dataset --gate-override max_yaw_rate_rad_s=1.0 --gate-override max_speed_variation_fraction=0.35 --patch-m 1.5 --spacing-m 0.3 --imu-from-motion --imu-gaps-per-window`

## dataset (build_route_dataset.py)

- time (UTC): 2026-10-02T08:18:27.039162
- interpreter: /home/holetown/ros2_env/bin/python3
- git commit: 7a49b60ed41bd175da918039e902b65f53d13839
- command: `/home/holetown/ros2_env/bin/python3 /home/holetown/resource_aware_exploration/scripts/build_route_dataset.py /home/holetown/resource_aware_exploration/datasets/20261002_paper_locD_drone_p15_strict --settings experiments/20261002_031437_pcD_run01_capture/airsim_settings.json --capture experiments/20261002_031437_pcD_run01_capture:pcD_run01:track_D:experiments/20261002_031437_pcD_run01_capture/airsim_settings.json --capture experiments/20261002_031601_pcD_run02_capture:pcD_run02:track_D:experiments/20261002_031601_pcD_run02_capture/airsim_settings.json --capture experiments/20261002_031805_pcD_run04_capture:pcD_run04:track_D:experiments/20261002_031805_pcD_run04_capture/airsim_settings.json --capture experiments/20261002_031921_pcD_run05_capture:pcD_run05:track_D:experiments/20261002_031921_pcD_run05_capture/airsim_settings.json --gate-override max_yaw_rate_rad_s=1.0 --gate-override max_speed_variation_fraction=0.35 --patch-m 1.5 --spacing-m 0.3 --imu-from-motion --imu-gaps-per-window`
- exit code: 1
- log: `results/20261002_paper_completion/datasets/20261002_paper_locD_drone_p15_strict/logs/dataset_build.log`

