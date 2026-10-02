# Pipeline log -- 20261002_paper_regA_heldout_drone_p15w2_tiltreg

argv: `scripts/positive_control_pipeline.py 20261002_paper_regA_heldout_drone_p15w2_tiltreg --results-name 20261002_paper_completion/registration/builds/20261002_paper_regA_heldout_drone_p15w2_tiltreg --layout results/20261001_bev_vs_drone/track_seed1/layout.json --settings experiments/20261001_003256_bev_tt_run01_capture/airsim_settings.json --capture experiments/20261001_005053_bev_tth_run01_capture:bev_tth_run01:tt_seed1:experiments/20261001_005053_bev_tth_run01_capture/airsim_settings.json --capture experiments/20261001_005203_bev_tth_run02_capture:bev_tth_run02:tt_seed1:experiments/20261001_005203_bev_tth_run02_capture/airsim_settings.json --capture experiments/20261001_005315_bev_tth_run03_capture:bev_tth_run03:tt_seed1:experiments/20261001_005315_bev_tth_run03_capture/airsim_settings.json --capture experiments/20261001_005433_bev_tth_run04_capture:bev_tth_run04:tt_seed1:experiments/20261001_005433_bev_tth_run04_capture/airsim_settings.json --capture experiments/20261001_005546_bev_tth_run05_capture:bev_tth_run05:tt_seed1:experiments/20261001_005546_bev_tth_run05_capture/airsim_settings.json --capture experiments/20261001_005706_bev_tth_run06_capture:bev_tth_run06:tt_seed1:experiments/20261001_005706_bev_tth_run06_capture/airsim_settings.json --capture experiments/20261001_005819_bev_tth_run07_capture:bev_tth_run07:tt_seed1:experiments/20261001_005819_bev_tth_run07_capture/airsim_settings.json --capture experiments/20261001_005928_bev_tth_run08_capture:bev_tth_run08:tt_seed1:experiments/20261001_005928_bev_tth_run08_capture/airsim_settings.json --steps dataset,labels,oracle --gate-override max_yaw_rate_rad_s=1.0 --gate-override max_speed_variation_fraction=0.35 --patch-m 1.5 --spacing-m 0.3 --imu-from-motion --label-window-min-s 2.0 --multi-view --drone-projection tilt --drone-ground husky_track`

## dataset (build_route_dataset.py)

- time (UTC): 2026-10-02T15:55:54.712059
- interpreter: /home/holetown/ros2_env/bin/python3
- git commit: 1bb7c14561e55d2673ff51f7faf18bec82fe8967
- command: `/home/holetown/ros2_env/bin/python3 /home/holetown/resource_aware_exploration/scripts/build_route_dataset.py /home/holetown/resource_aware_exploration/datasets/20261002_paper_regA_heldout_drone_p15w2_tiltreg --settings experiments/20261001_003256_bev_tt_run01_capture/airsim_settings.json --capture experiments/20261001_005053_bev_tth_run01_capture:bev_tth_run01:tt_seed1:experiments/20261001_005053_bev_tth_run01_capture/airsim_settings.json --capture experiments/20261001_005203_bev_tth_run02_capture:bev_tth_run02:tt_seed1:experiments/20261001_005203_bev_tth_run02_capture/airsim_settings.json --capture experiments/20261001_005315_bev_tth_run03_capture:bev_tth_run03:tt_seed1:experiments/20261001_005315_bev_tth_run03_capture/airsim_settings.json --capture experiments/20261001_005433_bev_tth_run04_capture:bev_tth_run04:tt_seed1:experiments/20261001_005433_bev_tth_run04_capture/airsim_settings.json --capture experiments/20261001_005546_bev_tth_run05_capture:bev_tth_run05:tt_seed1:experiments/20261001_005546_bev_tth_run05_capture/airsim_settings.json --capture experiments/20261001_005706_bev_tth_run06_capture:bev_tth_run06:tt_seed1:experiments/20261001_005706_bev_tth_run06_capture/airsim_settings.json --capture experiments/20261001_005819_bev_tth_run07_capture:bev_tth_run07:tt_seed1:experiments/20261001_005819_bev_tth_run07_capture/airsim_settings.json --capture experiments/20261001_005928_bev_tth_run08_capture:bev_tth_run08:tt_seed1:experiments/20261001_005928_bev_tth_run08_capture/airsim_settings.json --gate-override max_yaw_rate_rad_s=1.0 --gate-override max_speed_variation_fraction=0.35 --patch-m 1.5 --spacing-m 0.3 --imu-from-motion --label-window-min-s 2.0 --multi-view --drone-projection tilt --drone-ground husky_track`
- exit code: 0
- log: `results/20261002_paper_completion/registration/builds/20261002_paper_regA_heldout_drone_p15w2_tiltreg/logs/dataset_build.log`

## labels

- time (UTC): 2026-10-02T15:55:54.756467
- interpreter: /home/holetown/ros2_env/bin/python3
- git commit: 1bb7c14561e55d2673ff51f7faf18bec82fe8967
- output: `datasets/20261002_paper_regA_heldout_drone_p15w2_tiltreg/surface_labels.json`
- surface_source: layout
- per-surface summary: {"coarse_rock": {"count": 101, "mz_mean": 1.55730585623825, "mz_std": 0.5957058741208862}, "boundary": {"count": 202, "mz_mean": 0.40312337432879514, "mz_std": 0.5233781983308553}, "fine_gravel": {"count": 142, "mz_mean": 0.7775766885965503, "mz_std": 0.33609238883989895}, "smooth": {"count": 107, "mz_mean": 0.007232327028468201, "mz_std": 0.009582066438055543}}

## oracle

- time (UTC): 2026-10-02T15:55:55.249096
- interpreter: /home/holetown/ros2_env/bin/python3
- git commit: 1bb7c14561e55d2673ff51f7faf18bec82fe8967
- output: `results/20261002_paper_completion/registration/builds/20261002_paper_regA_heldout_drone_p15w2_tiltreg/oracle/oracle_summary.json`
- n_samples=552 n_runs=8
- d_rmse=-0.21895 ci=[-0.28321526757624194, -0.148489732887505] h4_pass=True

