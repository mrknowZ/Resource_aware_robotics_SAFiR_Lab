# Pipeline log -- 20261002_paper_locA_drone_p15w2

argv: `scripts/positive_control_pipeline.py 20261002_paper_locA_drone_p15w2 --results-name 20261002_paper_completion/datasets/20261002_paper_locA_drone_p15w2 --layout results/20261002_paper_completion/captures/track_A_rebuild/layout.json --settings experiments/20261002_035429_pcA_run01_capture/airsim_settings.json --capture experiments/20261002_035429_pcA_run01_capture:pcA_run01:track_A:experiments/20261002_035429_pcA_run01_capture/airsim_settings.json --capture experiments/20261002_035545_pcA_run02_capture:pcA_run02:track_A:experiments/20261002_035545_pcA_run02_capture/airsim_settings.json --capture experiments/20261002_035702_pcA_run03_capture:pcA_run03:track_A:experiments/20261002_035702_pcA_run03_capture/airsim_settings.json --capture experiments/20261002_035827_pcA_run04_capture:pcA_run04:track_A:experiments/20261002_035827_pcA_run04_capture/airsim_settings.json --capture experiments/20261002_035944_pcA_run05_capture:pcA_run05:track_A:experiments/20261002_035944_pcA_run05_capture/airsim_settings.json --capture experiments/20261002_040109_pcA_run06_capture:pcA_run06:track_A:experiments/20261002_040109_pcA_run06_capture/airsim_settings.json --capture experiments/20261002_040227_pcA_run07_capture:pcA_run07:track_A:experiments/20261002_040227_pcA_run07_capture/airsim_settings.json --capture experiments/20261002_040358_pcA_run08_capture:pcA_run08:track_A:experiments/20261002_040358_pcA_run08_capture/airsim_settings.json --steps dataset,labels,oracle --gate-override max_yaw_rate_rad_s=1.0 --gate-override max_speed_variation_fraction=0.35 --patch-m 1.5 --spacing-m 0.3 --imu-from-motion --imu-gaps-per-window --label-window-min-s 2.0 --multi-view`

## dataset (build_route_dataset.py)

- time (UTC): 2026-10-02T08:13:01.958130
- interpreter: /home/holetown/ros2_env/bin/python3
- git commit: 7a49b60ed41bd175da918039e902b65f53d13839
- command: `/home/holetown/ros2_env/bin/python3 /home/holetown/resource_aware_exploration/scripts/build_route_dataset.py /home/holetown/resource_aware_exploration/datasets/20261002_paper_locA_drone_p15w2 --settings experiments/20261002_035429_pcA_run01_capture/airsim_settings.json --capture experiments/20261002_035429_pcA_run01_capture:pcA_run01:track_A:experiments/20261002_035429_pcA_run01_capture/airsim_settings.json --capture experiments/20261002_035545_pcA_run02_capture:pcA_run02:track_A:experiments/20261002_035545_pcA_run02_capture/airsim_settings.json --capture experiments/20261002_035702_pcA_run03_capture:pcA_run03:track_A:experiments/20261002_035702_pcA_run03_capture/airsim_settings.json --capture experiments/20261002_035827_pcA_run04_capture:pcA_run04:track_A:experiments/20261002_035827_pcA_run04_capture/airsim_settings.json --capture experiments/20261002_035944_pcA_run05_capture:pcA_run05:track_A:experiments/20261002_035944_pcA_run05_capture/airsim_settings.json --capture experiments/20261002_040109_pcA_run06_capture:pcA_run06:track_A:experiments/20261002_040109_pcA_run06_capture/airsim_settings.json --capture experiments/20261002_040227_pcA_run07_capture:pcA_run07:track_A:experiments/20261002_040227_pcA_run07_capture/airsim_settings.json --capture experiments/20261002_040358_pcA_run08_capture:pcA_run08:track_A:experiments/20261002_040358_pcA_run08_capture/airsim_settings.json --gate-override max_yaw_rate_rad_s=1.0 --gate-override max_speed_variation_fraction=0.35 --patch-m 1.5 --spacing-m 0.3 --imu-from-motion --label-window-min-s 2.0 --multi-view --imu-gaps-per-window`
- exit code: 0
- log: `results/20261002_paper_completion/datasets/20261002_paper_locA_drone_p15w2/logs/dataset_build.log`

## labels

- time (UTC): 2026-10-02T08:13:02.000823
- interpreter: /home/holetown/ros2_env/bin/python3
- git commit: 7a49b60ed41bd175da918039e902b65f53d13839
- output: `datasets/20261002_paper_locA_drone_p15w2/surface_labels.json`
- surface_source: layout
- per-surface summary: {"fine_gravel": {"count": 111, "mz_mean": 0.7602954564179512, "mz_std": 0.33533306817720837}, "boundary": {"count": 208, "mz_mean": 0.4601838828413518, "mz_std": 0.6469183324408159}, "smooth": {"count": 107, "mz_mean": 0.014300534986687215, "mz_std": 0.016803202564011067}, "coarse_rock": {"count": 88, "mz_mean": 1.4682568451700184, "mz_std": 0.6388152548944394}}

## oracle

- time (UTC): 2026-10-02T08:13:02.456388
- interpreter: /home/holetown/ros2_env/bin/python3
- git commit: 7a49b60ed41bd175da918039e902b65f53d13839
- output: `results/20261002_paper_completion/datasets/20261002_paper_locA_drone_p15w2/oracle/oracle_summary.json`
- n_samples=514 n_runs=8
- d_rmse=-0.17214 ci=[-0.22130629194049958, -0.12258044041053329] h4_pass=True

