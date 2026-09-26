# Pipeline log -- 20260926_positive_control_wingates

**Dataset B: motion gates relaxed (yaw 1.0 rad/s, speed variation 0.35), chosen label-blind so that every accepted window still travels 5 m +-20% with < 10 deg net heading change**

argv: `scripts/positive_control_pipeline.py 20260926_positive_control_wingates --results-name 20260926_positive_control_eval/B_window_gates --layout results/20260926_test_track/layout.json --settings simulation/hercules/uav_husky/config/pilot_leader_follower.json --capture experiments/20260926_071932_tt_run01_capture:tt_run01:tt_seed0:experiments/20260926_071932_tt_run01_capture/airsim_settings.json --capture experiments/20260926_072106_tt_run02_capture:tt_run02:tt_seed0:experiments/20260926_072106_tt_run02_capture/airsim_settings.json --capture experiments/20260926_072218_tt_run03_capture:tt_run03:tt_seed0:experiments/20260926_072218_tt_run03_capture/airsim_settings.json --capture experiments/20260926_072329_tt_run04_capture:tt_run04:tt_seed0:experiments/20260926_072329_tt_run04_capture/airsim_settings.json --capture experiments/20260926_072440_tt_run05_capture:tt_run05:tt_seed0:experiments/20260926_072440_tt_run05_capture/airsim_settings.json --capture experiments/20260926_072549_tt_run06_capture:tt_run06:tt_seed0:experiments/20260926_072549_tt_run06_capture/airsim_settings.json --capture experiments/20260926_072701_tt_run07_capture:tt_run07:tt_seed0:experiments/20260926_072701_tt_run07_capture/airsim_settings.json --capture experiments/20260926_072812_tt_run08_capture:tt_run08:tt_seed0:experiments/20260926_072812_tt_run08_capture/airsim_settings.json --capture experiments/20260926_072924_tt_run09_capture:tt_run09:tt_seed0:experiments/20260926_072924_tt_run09_capture/airsim_settings.json --capture experiments/20260926_073044_tt_run10_capture:tt_run10:tt_seed0:experiments/20260926_073044_tt_run10_capture/airsim_settings.json --capture experiments/20260926_073157_tt_run11_capture:tt_run11:tt_seed0:experiments/20260926_073157_tt_run11_capture/airsim_settings.json --capture experiments/20260926_073316_tt_run12_capture:tt_run12:tt_seed0:experiments/20260926_073316_tt_run12_capture/airsim_settings.json --capture experiments/20260926_073428_tt_run13_capture:tt_run13:tt_seed0:experiments/20260926_073428_tt_run13_capture/airsim_settings.json --capture experiments/20260926_073548_tt_run14_capture:tt_run14:tt_seed0:experiments/20260926_073548_tt_run14_capture/airsim_settings.json --gate-override max_yaw_rate_rad_s=1.0 --gate-override max_speed_variation_fraction=0.35 --steps dataset,labels --note Dataset B: motion gates relaxed (yaw 1.0 rad/s, speed variation 0.35), chosen label-blind so that every accepted window still travels 5 m +-20% with < 10 deg net heading change`

## dataset (build_route_dataset.py)

- time (UTC): 2026-09-26T11:47:33.394642
- interpreter: /home/holetown/ros2_env/bin/python3
- git commit: 66d470840619d6bebfb46814afa7d6259b03c4d4
- command: `/home/holetown/ros2_env/bin/python3 /home/holetown/resource_aware_exploration/scripts/build_route_dataset.py /home/holetown/resource_aware_exploration/datasets/20260926_positive_control_wingates --settings simulation/hercules/uav_husky/config/pilot_leader_follower.json --capture experiments/20260926_071932_tt_run01_capture:tt_run01:tt_seed0:experiments/20260926_071932_tt_run01_capture/airsim_settings.json --capture experiments/20260926_072106_tt_run02_capture:tt_run02:tt_seed0:experiments/20260926_072106_tt_run02_capture/airsim_settings.json --capture experiments/20260926_072218_tt_run03_capture:tt_run03:tt_seed0:experiments/20260926_072218_tt_run03_capture/airsim_settings.json --capture experiments/20260926_072329_tt_run04_capture:tt_run04:tt_seed0:experiments/20260926_072329_tt_run04_capture/airsim_settings.json --capture experiments/20260926_072440_tt_run05_capture:tt_run05:tt_seed0:experiments/20260926_072440_tt_run05_capture/airsim_settings.json --capture experiments/20260926_072549_tt_run06_capture:tt_run06:tt_seed0:experiments/20260926_072549_tt_run06_capture/airsim_settings.json --capture experiments/20260926_072701_tt_run07_capture:tt_run07:tt_seed0:experiments/20260926_072701_tt_run07_capture/airsim_settings.json --capture experiments/20260926_072812_tt_run08_capture:tt_run08:tt_seed0:experiments/20260926_072812_tt_run08_capture/airsim_settings.json --capture experiments/20260926_072924_tt_run09_capture:tt_run09:tt_seed0:experiments/20260926_072924_tt_run09_capture/airsim_settings.json --capture experiments/20260926_073044_tt_run10_capture:tt_run10:tt_seed0:experiments/20260926_073044_tt_run10_capture/airsim_settings.json --capture experiments/20260926_073157_tt_run11_capture:tt_run11:tt_seed0:experiments/20260926_073157_tt_run11_capture/airsim_settings.json --capture experiments/20260926_073316_tt_run12_capture:tt_run12:tt_seed0:experiments/20260926_073316_tt_run12_capture/airsim_settings.json --capture experiments/20260926_073428_tt_run13_capture:tt_run13:tt_seed0:experiments/20260926_073428_tt_run13_capture/airsim_settings.json --capture experiments/20260926_073548_tt_run14_capture:tt_run14:tt_seed0:experiments/20260926_073548_tt_run14_capture/airsim_settings.json --gate-override max_yaw_rate_rad_s=1.0 --gate-override max_speed_variation_fraction=0.35`
- exit code: 0
- log: `results/20260926_positive_control_eval/B_window_gates/logs/dataset_build.log`

## labels

- time (UTC): 2026-09-26T11:47:33.412747
- interpreter: /home/holetown/ros2_env/bin/python3
- git commit: 66d470840619d6bebfb46814afa7d6259b03c4d4
- output: `datasets/20260926_positive_control_wingates/surface_labels.json`
- surface_source: layout
- per-surface summary: {"fine_gravel": {"count": 55, "mz_mean": 0.7173012242630085, "mz_std": 0.18956268670849127}, "boundary": {"count": 90, "mz_mean": 0.4810857304152313, "mz_std": 0.48202234321148113}, "smooth": {"count": 72, "mz_mean": 0.015628397099757652, "mz_std": 0.011627420341362868}, "coarse_rock": {"count": 32, "mz_mean": 1.644035094255064, "mz_std": 0.2978494463136074}}

## oracle

- time (UTC): 2026-09-26T11:55:30.947704
- interpreter: /home/holetown/ros2_env/bin/python3
- git commit: 66d470840619d6bebfb46814afa7d6259b03c4d4
- output: `results/20260926_positive_control_eval/B_window_gates/oracle/oracle_summary.json`
- n_samples=249 n_runs=14
- d_rmse=-0.26550 ci=[-0.32346913317919246, -0.21284672140583943] h4_pass=True

