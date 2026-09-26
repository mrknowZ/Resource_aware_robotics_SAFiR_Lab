# Pipeline log -- 20260926_positive_control_heldout_wingates

**Held-out track (seed 1, permuted strips) built with the SAME builder settings as primary dataset B (gates yaw 1.0 rad/s, speed variation 0.35); INVALID run05 (stuck) excluded**

argv: `scripts/positive_control_pipeline.py 20260926_positive_control_heldout_wingates --results-name 20260926_positive_control_eval/H_heldout_window_gates --layout results/20260926_test_track_heldout/layout.json --settings simulation/hercules/uav_husky/config/pilot_leader_follower.json --capture experiments/20260926_075818_tth_run01_capture:tth_run01:tt_seed1:experiments/20260926_075818_tth_run01_capture/airsim_settings.json --capture experiments/20260926_080011_tth_run02_capture:tth_run02:tt_seed1:experiments/20260926_080011_tth_run02_capture/airsim_settings.json --capture experiments/20260926_080129_tth_run03_capture:tth_run03:tt_seed1:experiments/20260926_080129_tth_run03_capture/airsim_settings.json --capture experiments/20260926_080244_tth_run04_capture:tth_run04:tt_seed1:experiments/20260926_080244_tth_run04_capture/airsim_settings.json --capture experiments/20260926_080511_tth_run05_capture:tth_run05:tt_seed1:experiments/20260926_080511_tth_run05_capture/airsim_settings.json --capture experiments/20260926_080627_tth_run06_capture:tth_run06:tt_seed1:experiments/20260926_080627_tth_run06_capture/airsim_settings.json --capture experiments/20260926_080742_tth_run07_capture:tth_run07:tt_seed1:experiments/20260926_080742_tth_run07_capture/airsim_settings.json --capture experiments/20260926_080859_tth_run08_capture:tth_run08:tt_seed1:experiments/20260926_080859_tth_run08_capture/airsim_settings.json --gate-override max_yaw_rate_rad_s=1.0 --gate-override max_speed_variation_fraction=0.35 --steps dataset,labels,oracle --note Held-out track (seed 1, permuted strips) built with the SAME builder settings as primary dataset B (gates yaw 1.0 rad/s, speed variation 0.35); INVALID run05 (stuck) excluded`

## dataset (build_route_dataset.py)

- time (UTC): 2026-09-26T15:27:49.120778
- interpreter: /home/holetown/ros2_env/bin/python3
- git commit: 7e02304e54a1f050c6e4c88d42585843ee3cb7d6
- command: `/home/holetown/ros2_env/bin/python3 /home/holetown/resource_aware_exploration/scripts/build_route_dataset.py /home/holetown/resource_aware_exploration/datasets/20260926_positive_control_heldout_wingates --settings simulation/hercules/uav_husky/config/pilot_leader_follower.json --capture experiments/20260926_075818_tth_run01_capture:tth_run01:tt_seed1:experiments/20260926_075818_tth_run01_capture/airsim_settings.json --capture experiments/20260926_080011_tth_run02_capture:tth_run02:tt_seed1:experiments/20260926_080011_tth_run02_capture/airsim_settings.json --capture experiments/20260926_080129_tth_run03_capture:tth_run03:tt_seed1:experiments/20260926_080129_tth_run03_capture/airsim_settings.json --capture experiments/20260926_080244_tth_run04_capture:tth_run04:tt_seed1:experiments/20260926_080244_tth_run04_capture/airsim_settings.json --capture experiments/20260926_080511_tth_run05_capture:tth_run05:tt_seed1:experiments/20260926_080511_tth_run05_capture/airsim_settings.json --capture experiments/20260926_080627_tth_run06_capture:tth_run06:tt_seed1:experiments/20260926_080627_tth_run06_capture/airsim_settings.json --capture experiments/20260926_080742_tth_run07_capture:tth_run07:tt_seed1:experiments/20260926_080742_tth_run07_capture/airsim_settings.json --capture experiments/20260926_080859_tth_run08_capture:tth_run08:tt_seed1:experiments/20260926_080859_tth_run08_capture/airsim_settings.json --gate-override max_yaw_rate_rad_s=1.0 --gate-override max_speed_variation_fraction=0.35`
- exit code: 0
- log: `results/20260926_positive_control_eval/H_heldout_window_gates/logs/dataset_build.log`

## labels

- time (UTC): 2026-09-26T15:27:49.132248
- interpreter: /home/holetown/ros2_env/bin/python3
- git commit: 7e02304e54a1f050c6e4c88d42585843ee3cb7d6
- output: `datasets/20260926_positive_control_heldout_wingates/surface_labels.json`
- surface_source: layout
- per-surface summary: {"smooth": {"count": 27, "mz_mean": 0.005035634735379393, "mz_std": 0.002255792618358631}, "boundary": {"count": 52, "mz_mean": 0.46611788257048475, "mz_std": 0.3656931627646413}, "fine_gravel": {"count": 40, "mz_mean": 0.7194385497575988, "mz_std": 0.20802421905208932}, "coarse_rock": {"count": 23, "mz_mean": 1.4086060610969136, "mz_std": 0.460965971917652}}

## oracle

- time (UTC): 2026-09-26T15:27:49.364356
- interpreter: /home/holetown/ros2_env/bin/python3
- git commit: 7e02304e54a1f050c6e4c88d42585843ee3cb7d6
- output: `results/20260926_positive_control_eval/H_heldout_window_gates/oracle/oracle_summary.json`
- n_samples=142 n_runs=7
- d_rmse=-0.20484 ci=[-0.26918208677017746, -0.13659132966594886] h4_pass=True

