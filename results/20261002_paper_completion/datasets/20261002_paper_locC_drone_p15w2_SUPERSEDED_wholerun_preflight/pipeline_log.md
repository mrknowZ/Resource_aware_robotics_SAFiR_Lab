# Pipeline log -- 20261002_paper_locC_drone_p15w2

argv: `scripts/positive_control_pipeline.py 20261002_paper_locC_drone_p15w2 --results-name 20261002_paper_completion/datasets/20261002_paper_locC_drone_p15w2 --layout results/20261002_paper_completion/captures/track_C_rebuild/layout.json --settings experiments/20261002_034128_pcC_run01_capture/airsim_settings.json --capture experiments/20261002_034128_pcC_run01_capture:pcC_run01:track_C:experiments/20261002_034128_pcC_run01_capture/airsim_settings.json --capture experiments/20261002_034354_pcC_run03_capture:pcC_run03:track_C:experiments/20261002_034354_pcC_run03_capture/airsim_settings.json --capture experiments/20261002_034522_pcC_run04_capture:pcC_run04:track_C:experiments/20261002_034522_pcC_run04_capture/airsim_settings.json --capture experiments/20261002_034729_pcC_run05_capture:pcC_run05:track_C:experiments/20261002_034729_pcC_run05_capture/airsim_settings.json --capture experiments/20261002_034847_pcC_run06_capture:pcC_run06:track_C:experiments/20261002_034847_pcC_run06_capture/airsim_settings.json --capture experiments/20261002_035004_pcC_run07_capture:pcC_run07:track_C:experiments/20261002_035004_pcC_run07_capture/airsim_settings.json --capture experiments/20261002_035132_pcC_run08_capture:pcC_run08:track_C:experiments/20261002_035132_pcC_run08_capture/airsim_settings.json --steps dataset,labels,oracle --gate-override max_yaw_rate_rad_s=1.0 --gate-override max_speed_variation_fraction=0.35 --patch-m 1.5 --spacing-m 0.3 --imu-from-motion --label-window-min-s 2.0 --multi-view`

## dataset (build_route_dataset.py)

- time (UTC): 2026-10-02T07:53:41.319648
- interpreter: /home/holetown/ros2_env/bin/python3
- git commit: 7a49b60ed41bd175da918039e902b65f53d13839
- command: `/home/holetown/ros2_env/bin/python3 /home/holetown/resource_aware_exploration/scripts/build_route_dataset.py /home/holetown/resource_aware_exploration/datasets/20261002_paper_locC_drone_p15w2 --settings experiments/20261002_034128_pcC_run01_capture/airsim_settings.json --capture experiments/20261002_034128_pcC_run01_capture:pcC_run01:track_C:experiments/20261002_034128_pcC_run01_capture/airsim_settings.json --capture experiments/20261002_034354_pcC_run03_capture:pcC_run03:track_C:experiments/20261002_034354_pcC_run03_capture/airsim_settings.json --capture experiments/20261002_034522_pcC_run04_capture:pcC_run04:track_C:experiments/20261002_034522_pcC_run04_capture/airsim_settings.json --capture experiments/20261002_034729_pcC_run05_capture:pcC_run05:track_C:experiments/20261002_034729_pcC_run05_capture/airsim_settings.json --capture experiments/20261002_034847_pcC_run06_capture:pcC_run06:track_C:experiments/20261002_034847_pcC_run06_capture/airsim_settings.json --capture experiments/20261002_035004_pcC_run07_capture:pcC_run07:track_C:experiments/20261002_035004_pcC_run07_capture/airsim_settings.json --capture experiments/20261002_035132_pcC_run08_capture:pcC_run08:track_C:experiments/20261002_035132_pcC_run08_capture/airsim_settings.json --gate-override max_yaw_rate_rad_s=1.0 --gate-override max_speed_variation_fraction=0.35 --patch-m 1.5 --spacing-m 0.3 --imu-from-motion --label-window-min-s 2.0 --multi-view`
- exit code: 0
- log: `results/20261002_paper_completion/datasets/20261002_paper_locC_drone_p15w2/logs/dataset_build.log`

## labels

- time (UTC): 2026-10-02T07:53:41.336692
- interpreter: /home/holetown/ros2_env/bin/python3
- git commit: 7a49b60ed41bd175da918039e902b65f53d13839
- output: `datasets/20261002_paper_locC_drone_p15w2/surface_labels.json`
- surface_source: layout
- per-surface summary: {"smooth": {"count": 38, "mz_mean": 0.026164267654310753, "mz_std": 0.027436628146988353}, "boundary": {"count": 79, "mz_mean": 0.6242410331670029, "mz_std": 0.6522511696123277}, "coarse_rock": {"count": 30, "mz_mean": 1.6096569219294308, "mz_std": 0.36947110354764606}, "fine_gravel": {"count": 46, "mz_mean": 0.9339982983410199, "mz_std": 0.3119266737449343}}

## oracle

- time (UTC): 2026-10-02T07:53:41.585326
- interpreter: /home/holetown/ros2_env/bin/python3
- git commit: 7a49b60ed41bd175da918039e902b65f53d13839
- output: `results/20261002_paper_completion/datasets/20261002_paper_locC_drone_p15w2/oracle/oracle_summary.json`
- n_samples=193 n_runs=3
- d_rmse=-0.19635 ci=[-0.20606356678819449, -0.18696735192945074] h4_pass=True

