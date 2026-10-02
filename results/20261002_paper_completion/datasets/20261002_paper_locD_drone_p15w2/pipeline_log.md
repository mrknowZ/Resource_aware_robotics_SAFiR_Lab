# Pipeline log -- 20261002_paper_locD_drone_p15w2

argv: `scripts/positive_control_pipeline.py 20261002_paper_locD_drone_p15w2 --results-name 20261002_paper_completion/datasets/20261002_paper_locD_drone_p15w2 --layout results/20261002_third_location/track_D/layout.json --settings experiments/20261002_031437_pcD_run01_capture/airsim_settings.json --capture experiments/20261002_031437_pcD_run01_capture:pcD_run01:track_D:experiments/20261002_031437_pcD_run01_capture/airsim_settings.json --capture experiments/20261002_031601_pcD_run02_capture:pcD_run02:track_D:experiments/20261002_031601_pcD_run02_capture/airsim_settings.json --capture experiments/20261002_031805_pcD_run04_capture:pcD_run04:track_D:experiments/20261002_031805_pcD_run04_capture/airsim_settings.json --capture experiments/20261002_031921_pcD_run05_capture:pcD_run05:track_D:experiments/20261002_031921_pcD_run05_capture/airsim_settings.json --steps dataset,labels,oracle --gate-override max_yaw_rate_rad_s=1.0 --gate-override max_speed_variation_fraction=0.35 --patch-m 1.5 --spacing-m 0.3 --imu-from-motion --imu-gaps-per-window --label-window-min-s 2.0 --multi-view`

## dataset (build_route_dataset.py)

- time (UTC): 2026-10-02T08:19:39.140289
- interpreter: /home/holetown/ros2_env/bin/python3
- git commit: 7a49b60ed41bd175da918039e902b65f53d13839
- command: `/home/holetown/ros2_env/bin/python3 /home/holetown/resource_aware_exploration/scripts/build_route_dataset.py /home/holetown/resource_aware_exploration/datasets/20261002_paper_locD_drone_p15w2 --settings experiments/20261002_031437_pcD_run01_capture/airsim_settings.json --capture experiments/20261002_031437_pcD_run01_capture:pcD_run01:track_D:experiments/20261002_031437_pcD_run01_capture/airsim_settings.json --capture experiments/20261002_031601_pcD_run02_capture:pcD_run02:track_D:experiments/20261002_031601_pcD_run02_capture/airsim_settings.json --capture experiments/20261002_031805_pcD_run04_capture:pcD_run04:track_D:experiments/20261002_031805_pcD_run04_capture/airsim_settings.json --capture experiments/20261002_031921_pcD_run05_capture:pcD_run05:track_D:experiments/20261002_031921_pcD_run05_capture/airsim_settings.json --gate-override max_yaw_rate_rad_s=1.0 --gate-override max_speed_variation_fraction=0.35 --patch-m 1.5 --spacing-m 0.3 --imu-from-motion --label-window-min-s 2.0 --multi-view --imu-gaps-per-window`
- exit code: 0
- log: `results/20261002_paper_completion/datasets/20261002_paper_locD_drone_p15w2/logs/dataset_build.log`

## labels

- time (UTC): 2026-10-02T08:19:39.164794
- interpreter: /home/holetown/ros2_env/bin/python3
- git commit: 7a49b60ed41bd175da918039e902b65f53d13839
- output: `datasets/20261002_paper_locD_drone_p15w2/surface_labels.json`
- surface_source: layout
- per-surface summary: {"coarse_rock": {"count": 51, "mz_mean": 1.5240848964814264, "mz_std": 0.6098866055087037}, "boundary": {"count": 113, "mz_mean": 0.4299177588374419, "mz_std": 0.5908411793858458}, "smooth": {"count": 68, "mz_mean": 0.0004370500744767595, "mz_std": 0.0004906397192354515}, "fine_gravel": {"count": 54, "mz_mean": 0.8016272293593781, "mz_std": 0.24597282012457847}}

## oracle

- time (UTC): 2026-10-02T08:19:39.471390
- interpreter: /home/holetown/ros2_env/bin/python3
- git commit: 7a49b60ed41bd175da918039e902b65f53d13839
- output: `results/20261002_paper_completion/datasets/20261002_paper_locD_drone_p15w2/oracle/oracle_summary.json`
- n_samples=286 n_runs=4
- d_rmse=-0.20796 ci=[-0.2754039775555889, -0.12611407521552614] h4_pass=True

