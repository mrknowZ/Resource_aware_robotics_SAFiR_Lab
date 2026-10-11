# Pipeline log -- 20261002_paper_locC_drone_p15w2_tiltreg

argv: `scripts/positive_control_pipeline.py 20261002_paper_locC_drone_p15w2_tiltreg --results-name 20261002_paper_completion/registration/builds/20261002_paper_locC_drone_p15w2_tiltreg --layout results/20261002_paper_completion/captures/track_C_rebuild/layout.json --settings experiments/20261002_034128_pcC_run01_capture/airsim_settings.json --capture experiments/20261002_034128_pcC_run01_capture:pcC_run01:track_C:experiments/20261002_034128_pcC_run01_capture/airsim_settings.json --capture experiments/20261002_034354_pcC_run03_capture:pcC_run03:track_C:experiments/20261002_034354_pcC_run03_capture/airsim_settings.json --capture experiments/20261002_034522_pcC_run04_capture:pcC_run04:track_C:experiments/20261002_034522_pcC_run04_capture/airsim_settings.json --capture experiments/20261002_034729_pcC_run05_capture:pcC_run05:track_C:experiments/20261002_034729_pcC_run05_capture/airsim_settings.json --capture experiments/20261002_034847_pcC_run06_capture:pcC_run06:track_C:experiments/20261002_034847_pcC_run06_capture/airsim_settings.json --capture experiments/20261002_035004_pcC_run07_capture:pcC_run07:track_C:experiments/20261002_035004_pcC_run07_capture/airsim_settings.json --capture experiments/20261002_035132_pcC_run08_capture:pcC_run08:track_C:experiments/20261002_035132_pcC_run08_capture/airsim_settings.json --steps dataset,labels,oracle --gate-override max_yaw_rate_rad_s=1.0 --gate-override max_speed_variation_fraction=0.35 --patch-m 1.5 --spacing-m 0.3 --imu-from-motion --label-window-min-s 2.0 --multi-view --imu-gaps-per-window --drone-projection tilt --drone-ground husky_track`

## dataset (build_route_dataset.py)

- time (UTC): 2026-10-02T19:24:52.071053
- interpreter: /home/holetown/ros2_env/bin/python3
- git commit: dec004abfa5ab917bd7ca3ac6454bec387c78896
- command: `/home/holetown/ros2_env/bin/python3 /home/holetown/resource_aware_exploration/scripts/build_route_dataset.py /home/holetown/resource_aware_exploration/datasets/20261002_paper_locC_drone_p15w2_tiltreg --settings experiments/20261002_034128_pcC_run01_capture/airsim_settings.json --capture experiments/20261002_034128_pcC_run01_capture:pcC_run01:track_C:experiments/20261002_034128_pcC_run01_capture/airsim_settings.json --capture experiments/20261002_034354_pcC_run03_capture:pcC_run03:track_C:experiments/20261002_034354_pcC_run03_capture/airsim_settings.json --capture experiments/20261002_034522_pcC_run04_capture:pcC_run04:track_C:experiments/20261002_034522_pcC_run04_capture/airsim_settings.json --capture experiments/20261002_034729_pcC_run05_capture:pcC_run05:track_C:experiments/20261002_034729_pcC_run05_capture/airsim_settings.json --capture experiments/20261002_034847_pcC_run06_capture:pcC_run06:track_C:experiments/20261002_034847_pcC_run06_capture/airsim_settings.json --capture experiments/20261002_035004_pcC_run07_capture:pcC_run07:track_C:experiments/20261002_035004_pcC_run07_capture/airsim_settings.json --capture experiments/20261002_035132_pcC_run08_capture:pcC_run08:track_C:experiments/20261002_035132_pcC_run08_capture/airsim_settings.json --gate-override max_yaw_rate_rad_s=1.0 --gate-override max_speed_variation_fraction=0.35 --patch-m 1.5 --spacing-m 0.3 --imu-from-motion --label-window-min-s 2.0 --multi-view --imu-gaps-per-window --drone-projection tilt --drone-ground husky_track`
- exit code: 0
- log: `results/20261002_paper_completion/registration/builds/20261002_paper_locC_drone_p15w2_tiltreg/logs/dataset_build.log`

## labels

- time (UTC): 2026-10-02T19:24:52.106221
- interpreter: /home/holetown/ros2_env/bin/python3
- git commit: dec004abfa5ab917bd7ca3ac6454bec387c78896
- output: `datasets/20261002_paper_locC_drone_p15w2_tiltreg/surface_labels.json`
- surface_source: layout
- per-surface summary: {"smooth": {"count": 75, "mz_mean": 0.030721515115450432, "mz_std": 0.0296664037874393}, "boundary": {"count": 202, "mz_mean": 0.5880405247742678, "mz_std": 0.6350381560055851}, "coarse_rock": {"count": 72, "mz_mean": 1.5675445828631471, "mz_std": 0.43885463932519464}, "fine_gravel": {"count": 80, "mz_mean": 0.9694771711699982, "mz_std": 0.3492644107881916}}

## oracle

- time (UTC): 2026-10-02T19:24:52.532255
- interpreter: /home/holetown/ros2_env/bin/python3
- git commit: dec004abfa5ab917bd7ca3ac6454bec387c78896
- output: `results/20261002_paper_completion/registration/builds/20261002_paper_locC_drone_p15w2_tiltreg/oracle/oracle_summary.json`
- n_samples=429 n_runs=7
- d_rmse=-0.18251 ci=[-0.21788946940465798, -0.150557846589921] h4_pass=True

