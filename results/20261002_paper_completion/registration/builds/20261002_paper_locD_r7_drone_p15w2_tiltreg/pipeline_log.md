# Pipeline log -- 20261002_paper_locD_r7_drone_p15w2_tiltreg

argv: `scripts/positive_control_pipeline.py 20261002_paper_locD_r7_drone_p15w2_tiltreg --results-name 20261002_paper_completion/registration/builds/20261002_paper_locD_r7_drone_p15w2_tiltreg --layout results/20261002_third_location/track_D/layout.json --settings experiments/20261002_031437_pcD_run01_capture/airsim_settings.json --capture experiments/20261002_031437_pcD_run01_capture:pcD_run01:track_D:experiments/20261002_031437_pcD_run01_capture/airsim_settings.json --capture experiments/20261002_031601_pcD_run02_capture:pcD_run02:track_D:experiments/20261002_031601_pcD_run02_capture/airsim_settings.json --capture experiments/20261002_031805_pcD_run04_capture:pcD_run04:track_D:experiments/20261002_031805_pcD_run04_capture/airsim_settings.json --capture experiments/20261002_031921_pcD_run05_capture:pcD_run05:track_D:experiments/20261002_031921_pcD_run05_capture/airsim_settings.json --capture experiments/20261002_113948_pcD_run09_capture:pcD_run09:track_D:experiments/20261002_113948_pcD_run09_capture/airsim_settings.json --capture experiments/20261002_114107_pcD_run10_capture:pcD_run10:track_D:experiments/20261002_114107_pcD_run10_capture/airsim_settings.json --capture experiments/20261002_114227_pcD_run11_capture:pcD_run11:track_D:experiments/20261002_114227_pcD_run11_capture/airsim_settings.json --steps dataset,labels,oracle --gate-override max_yaw_rate_rad_s=1.0 --gate-override max_speed_variation_fraction=0.35 --patch-m 1.5 --spacing-m 0.3 --imu-from-motion --label-window-min-s 2.0 --multi-view --imu-gaps-per-window --drone-projection tilt --drone-ground husky_track`

## dataset (build_route_dataset.py)

- time (UTC): 2026-10-02T19:27:06.103927
- interpreter: /home/holetown/ros2_env/bin/python3
- git commit: dec004abfa5ab917bd7ca3ac6454bec387c78896
- command: `/home/holetown/ros2_env/bin/python3 /home/holetown/resource_aware_exploration/scripts/build_route_dataset.py /home/holetown/resource_aware_exploration/datasets/20261002_paper_locD_r7_drone_p15w2_tiltreg --settings experiments/20261002_031437_pcD_run01_capture/airsim_settings.json --capture experiments/20261002_031437_pcD_run01_capture:pcD_run01:track_D:experiments/20261002_031437_pcD_run01_capture/airsim_settings.json --capture experiments/20261002_031601_pcD_run02_capture:pcD_run02:track_D:experiments/20261002_031601_pcD_run02_capture/airsim_settings.json --capture experiments/20261002_031805_pcD_run04_capture:pcD_run04:track_D:experiments/20261002_031805_pcD_run04_capture/airsim_settings.json --capture experiments/20261002_031921_pcD_run05_capture:pcD_run05:track_D:experiments/20261002_031921_pcD_run05_capture/airsim_settings.json --capture experiments/20261002_113948_pcD_run09_capture:pcD_run09:track_D:experiments/20261002_113948_pcD_run09_capture/airsim_settings.json --capture experiments/20261002_114107_pcD_run10_capture:pcD_run10:track_D:experiments/20261002_114107_pcD_run10_capture/airsim_settings.json --capture experiments/20261002_114227_pcD_run11_capture:pcD_run11:track_D:experiments/20261002_114227_pcD_run11_capture/airsim_settings.json --gate-override max_yaw_rate_rad_s=1.0 --gate-override max_speed_variation_fraction=0.35 --patch-m 1.5 --spacing-m 0.3 --imu-from-motion --label-window-min-s 2.0 --multi-view --imu-gaps-per-window --drone-projection tilt --drone-ground husky_track`
- exit code: 0
- log: `results/20261002_paper_completion/registration/builds/20261002_paper_locD_r7_drone_p15w2_tiltreg/logs/dataset_build.log`

## labels

- time (UTC): 2026-10-02T19:27:06.143825
- interpreter: /home/holetown/ros2_env/bin/python3
- git commit: dec004abfa5ab917bd7ca3ac6454bec387c78896
- output: `datasets/20261002_paper_locD_r7_drone_p15w2_tiltreg/surface_labels.json`
- surface_source: layout
- per-surface summary: {"coarse_rock": {"count": 93, "mz_mean": 1.6606228514409551, "mz_std": 0.5793315000198761}, "boundary": {"count": 192, "mz_mean": 0.46645879349215574, "mz_std": 0.635715622289763}, "smooth": {"count": 120, "mz_mean": 0.0004992826065156746, "mz_std": 0.0006135488902455803}, "fine_gravel": {"count": 95, "mz_mean": 0.7704879164454002, "mz_std": 0.2570180524801276}}

## oracle

- time (UTC): 2026-10-02T19:27:06.586867
- interpreter: /home/holetown/ros2_env/bin/python3
- git commit: dec004abfa5ab917bd7ca3ac6454bec387c78896
- output: `results/20261002_paper_completion/registration/builds/20261002_paper_locD_r7_drone_p15w2_tiltreg/oracle/oracle_summary.json`
- n_samples=500 n_runs=7
- d_rmse=-0.24612 ci=[-0.3030442616673208, -0.17783804070747414] h4_pass=True

