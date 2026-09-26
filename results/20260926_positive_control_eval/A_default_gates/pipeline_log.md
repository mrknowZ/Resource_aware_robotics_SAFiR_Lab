# Pipeline log -- 20260926_positive_control

argv: `scripts/positive_control_pipeline.py 20260926_positive_control --results-name 20260926_positive_control_eval --layout results/20260926_test_track/layout.json --settings simulation/hercules/uav_husky/config/pilot_leader_follower.json --capture experiments/20260926_071932_tt_run01_capture:tt_run01:tt_seed0:experiments/20260926_071932_tt_run01_capture/airsim_settings.json --capture experiments/20260926_072106_tt_run02_capture:tt_run02:tt_seed0:experiments/20260926_072106_tt_run02_capture/airsim_settings.json --capture experiments/20260926_072218_tt_run03_capture:tt_run03:tt_seed0:experiments/20260926_072218_tt_run03_capture/airsim_settings.json --capture experiments/20260926_072329_tt_run04_capture:tt_run04:tt_seed0:experiments/20260926_072329_tt_run04_capture/airsim_settings.json --capture experiments/20260926_072440_tt_run05_capture:tt_run05:tt_seed0:experiments/20260926_072440_tt_run05_capture/airsim_settings.json --capture experiments/20260926_072549_tt_run06_capture:tt_run06:tt_seed0:experiments/20260926_072549_tt_run06_capture/airsim_settings.json --capture experiments/20260926_072701_tt_run07_capture:tt_run07:tt_seed0:experiments/20260926_072701_tt_run07_capture/airsim_settings.json --capture experiments/20260926_072812_tt_run08_capture:tt_run08:tt_seed0:experiments/20260926_072812_tt_run08_capture/airsim_settings.json --capture experiments/20260926_072924_tt_run09_capture:tt_run09:tt_seed0:experiments/20260926_072924_tt_run09_capture/airsim_settings.json --capture experiments/20260926_073044_tt_run10_capture:tt_run10:tt_seed0:experiments/20260926_073044_tt_run10_capture/airsim_settings.json --capture experiments/20260926_073157_tt_run11_capture:tt_run11:tt_seed0:experiments/20260926_073157_tt_run11_capture/airsim_settings.json --capture experiments/20260926_073316_tt_run12_capture:tt_run12:tt_seed0:experiments/20260926_073316_tt_run12_capture/airsim_settings.json --capture experiments/20260926_073428_tt_run13_capture:tt_run13:tt_seed0:experiments/20260926_073428_tt_run13_capture/airsim_settings.json --capture experiments/20260926_073548_tt_run14_capture:tt_run14:tt_seed0:experiments/20260926_073548_tt_run14_capture/airsim_settings.json --steps dataset,labels`

## dataset (build_route_dataset.py)

- time (UTC): 2026-09-26T11:43:23.901709
- interpreter: /home/holetown/ros2_env/bin/python3
- git commit: 66d470840619d6bebfb46814afa7d6259b03c4d4
- command: `/home/holetown/ros2_env/bin/python3 /home/holetown/resource_aware_exploration/scripts/build_route_dataset.py /home/holetown/resource_aware_exploration/datasets/20260926_positive_control --settings simulation/hercules/uav_husky/config/pilot_leader_follower.json --capture experiments/20260926_071932_tt_run01_capture:tt_run01:tt_seed0:experiments/20260926_071932_tt_run01_capture/airsim_settings.json --capture experiments/20260926_072106_tt_run02_capture:tt_run02:tt_seed0:experiments/20260926_072106_tt_run02_capture/airsim_settings.json --capture experiments/20260926_072218_tt_run03_capture:tt_run03:tt_seed0:experiments/20260926_072218_tt_run03_capture/airsim_settings.json --capture experiments/20260926_072329_tt_run04_capture:tt_run04:tt_seed0:experiments/20260926_072329_tt_run04_capture/airsim_settings.json --capture experiments/20260926_072440_tt_run05_capture:tt_run05:tt_seed0:experiments/20260926_072440_tt_run05_capture/airsim_settings.json --capture experiments/20260926_072549_tt_run06_capture:tt_run06:tt_seed0:experiments/20260926_072549_tt_run06_capture/airsim_settings.json --capture experiments/20260926_072701_tt_run07_capture:tt_run07:tt_seed0:experiments/20260926_072701_tt_run07_capture/airsim_settings.json --capture experiments/20260926_072812_tt_run08_capture:tt_run08:tt_seed0:experiments/20260926_072812_tt_run08_capture/airsim_settings.json --capture experiments/20260926_072924_tt_run09_capture:tt_run09:tt_seed0:experiments/20260926_072924_tt_run09_capture/airsim_settings.json --capture experiments/20260926_073044_tt_run10_capture:tt_run10:tt_seed0:experiments/20260926_073044_tt_run10_capture/airsim_settings.json --capture experiments/20260926_073157_tt_run11_capture:tt_run11:tt_seed0:experiments/20260926_073157_tt_run11_capture/airsim_settings.json --capture experiments/20260926_073316_tt_run12_capture:tt_run12:tt_seed0:experiments/20260926_073316_tt_run12_capture/airsim_settings.json --capture experiments/20260926_073428_tt_run13_capture:tt_run13:tt_seed0:experiments/20260926_073428_tt_run13_capture/airsim_settings.json --capture experiments/20260926_073548_tt_run14_capture:tt_run14:tt_seed0:experiments/20260926_073548_tt_run14_capture/airsim_settings.json`
- exit code: 0
- log: `results/20260926_positive_control_eval/A_default_gates/logs/dataset_build.log (moved there from results/20260926_positive_control_eval/logs/ on 2026-09-26 by workstream E)`

## labels

- time (UTC): 2026-09-26T11:43:23.913022
- interpreter: /home/holetown/ros2_env/bin/python3
- git commit: 66d470840619d6bebfb46814afa7d6259b03c4d4
- output: `datasets/20260926_positive_control/surface_labels.json`
- surface_source: layout
- per-surface summary: {"fine_gravel": {"count": 43, "mz_mean": 0.7159062568699859, "mz_std": 0.19512194688733162}, "smooth": {"count": 53, "mz_mean": 0.011820488188361948, "mz_std": 0.007577787433904469}, "boundary": {"count": 53, "mz_mean": 0.3609590020517561, "mz_std": 0.38752406488424923}, "coarse_rock": {"count": 6, "mz_mean": 1.4696904797544201, "mz_std": 0.1737666449514966}}

## oracle

- time (UTC): 2026-09-26T11:55:31.273367
- interpreter: /home/holetown/ros2_env/bin/python3
- git commit: 66d470840619d6bebfb46814afa7d6259b03c4d4
- output: `results/20260926_positive_control_eval/A_default_gates/oracle/oracle_summary.json`
- n_samples=155 n_runs=14
- d_rmse=-0.17467 ci=[-0.24469590837276659, -0.13033293164666115] h4_pass=True

