# Pipeline log -- 20261002_third_location_trackD_wingates

**Third location (Track D, seed 3, E-W lanes) built with the SAME builder settings as the Region A held-out dataset; INVALID ttd_run03 (stuck in coarse rock) excluded**

argv: `scripts/positive_control_pipeline.py 20261002_third_location_trackD_wingates --results-name 20261002_third_location/pipeline --layout results/20261002_third_location/track_D/layout.json --settings simulation/hercules/uav_husky/config/pilot_leader_follower.json --capture experiments/20261002_020742_ttd_run01_capture:ttd_run01:tt_seed3_locD:experiments/20261002_020742_ttd_run01_capture/airsim_settings.json --capture experiments/20261002_020856_ttd_run02_capture:ttd_run02:tt_seed3_locD:experiments/20261002_020856_ttd_run02_capture/airsim_settings.json --capture experiments/20261002_021100_ttd_run04_capture:ttd_run04:tt_seed3_locD:experiments/20261002_021100_ttd_run04_capture/airsim_settings.json --capture experiments/20261002_021215_ttd_run05_capture:ttd_run05:tt_seed3_locD:experiments/20261002_021215_ttd_run05_capture/airsim_settings.json --capture experiments/20261002_021331_ttd_run06_capture:ttd_run06:tt_seed3_locD:experiments/20261002_021331_ttd_run06_capture/airsim_settings.json --capture experiments/20261002_021444_ttd_run07_capture:ttd_run07:tt_seed3_locD:experiments/20261002_021444_ttd_run07_capture/airsim_settings.json --capture experiments/20261002_021559_ttd_run08_capture:ttd_run08:tt_seed3_locD:experiments/20261002_021559_ttd_run08_capture/airsim_settings.json --gate-override max_yaw_rate_rad_s=1.0 --gate-override max_speed_variation_fraction=0.35 --steps dataset,labels --note Third location (Track D, seed 3, E-W lanes) built with the SAME builder settings as the Region A held-out dataset; INVALID ttd_run03 (stuck in coarse rock) excluded`

## dataset (build_route_dataset.py)

- time (UTC): 2026-10-02T06:17:07.117496
- interpreter: /home/holetown/ros2_env/bin/python3
- git commit: 91fc658f6c2cd8737f2506b860d06d339195cdf1
- command: `/home/holetown/ros2_env/bin/python3 /home/holetown/resource_aware_exploration/scripts/build_route_dataset.py /home/holetown/resource_aware_exploration/datasets/20261002_third_location_trackD_wingates --settings simulation/hercules/uav_husky/config/pilot_leader_follower.json --capture experiments/20261002_020742_ttd_run01_capture:ttd_run01:tt_seed3_locD:experiments/20261002_020742_ttd_run01_capture/airsim_settings.json --capture experiments/20261002_020856_ttd_run02_capture:ttd_run02:tt_seed3_locD:experiments/20261002_020856_ttd_run02_capture/airsim_settings.json --capture experiments/20261002_021100_ttd_run04_capture:ttd_run04:tt_seed3_locD:experiments/20261002_021100_ttd_run04_capture/airsim_settings.json --capture experiments/20261002_021215_ttd_run05_capture:ttd_run05:tt_seed3_locD:experiments/20261002_021215_ttd_run05_capture/airsim_settings.json --capture experiments/20261002_021331_ttd_run06_capture:ttd_run06:tt_seed3_locD:experiments/20261002_021331_ttd_run06_capture/airsim_settings.json --capture experiments/20261002_021444_ttd_run07_capture:ttd_run07:tt_seed3_locD:experiments/20261002_021444_ttd_run07_capture/airsim_settings.json --capture experiments/20261002_021559_ttd_run08_capture:ttd_run08:tt_seed3_locD:experiments/20261002_021559_ttd_run08_capture/airsim_settings.json --gate-override max_yaw_rate_rad_s=1.0 --gate-override max_speed_variation_fraction=0.35`
- exit code: 0
- log: `results/20261002_third_location/pipeline/logs/dataset_build.log`

## labels

- time (UTC): 2026-10-02T06:17:07.128104
- interpreter: /home/holetown/ros2_env/bin/python3
- git commit: 91fc658f6c2cd8737f2506b860d06d339195cdf1
- output: `datasets/20261002_third_location_trackD_wingates/surface_labels.json`
- surface_source: layout
- per-surface summary: {"coarse_rock": {"count": 15, "mz_mean": 1.83085199927083, "mz_std": 0.41777795910129106}, "boundary": {"count": 44, "mz_mean": 0.437835933575381, "mz_std": 0.4954342615726041}, "smooth": {"count": 41, "mz_mean": 0.0011351285597777606, "mz_std": 0.0015415037756438751}, "fine_gravel": {"count": 30, "mz_mean": 0.9505669854548826, "mz_std": 0.25508364329715866}}

