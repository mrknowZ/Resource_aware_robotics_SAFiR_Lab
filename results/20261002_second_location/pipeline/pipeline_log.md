# Pipeline log -- 20261002_second_location_trackC_wingates

**Second location (Track C, seed 2, E-W lanes) built with the SAME builder settings as the Region A held-out dataset; INVALID ttc_run07 (stuck in coarse rock) excluded**

argv: `scripts/positive_control_pipeline.py 20261002_second_location_trackC_wingates --results-name 20261002_second_location/pipeline --layout results/20261002_second_location/track_C/layout.json --settings simulation/hercules/uav_husky/config/pilot_leader_follower.json --capture experiments/20261002_010850_ttc_run01_capture:ttc_run01:tt_seed2_locC:experiments/20261002_010850_ttc_run01_capture/airsim_settings.json --capture experiments/20261002_011012_ttc_run02_capture:ttc_run02:tt_seed2_locC:experiments/20261002_011012_ttc_run02_capture/airsim_settings.json --capture experiments/20261002_011128_ttc_run03_capture:ttc_run03:tt_seed2_locC:experiments/20261002_011128_ttc_run03_capture/airsim_settings.json --capture experiments/20261002_011414_ttc_run04_capture:ttc_run04:tt_seed2_locC:experiments/20261002_011414_ttc_run04_capture/airsim_settings.json --capture experiments/20261002_011526_ttc_run05_capture:ttc_run05:tt_seed2_locC:experiments/20261002_011526_ttc_run05_capture/airsim_settings.json --capture experiments/20261002_011639_ttc_run06_capture:ttc_run06:tt_seed2_locC:experiments/20261002_011639_ttc_run06_capture/airsim_settings.json --capture experiments/20261002_012018_ttc_run08_capture:ttc_run08:tt_seed2_locC:experiments/20261002_012018_ttc_run08_capture/airsim_settings.json --gate-override max_yaw_rate_rad_s=1.0 --gate-override max_speed_variation_fraction=0.35 --steps dataset,labels --note Second location (Track C, seed 2, E-W lanes) built with the SAME builder settings as the Region A held-out dataset; INVALID ttc_run07 (stuck in coarse rock) excluded`

## dataset (build_route_dataset.py)

- time (UTC): 2026-10-02T05:21:46.948452
- interpreter: /home/holetown/ros2_env/bin/python3
- git commit: 0e060c5f93be5f94263e656a15a4d4fad7d5d1d1
- command: `/home/holetown/ros2_env/bin/python3 /home/holetown/resource_aware_exploration/scripts/build_route_dataset.py /home/holetown/resource_aware_exploration/datasets/20261002_second_location_trackC_wingates --settings simulation/hercules/uav_husky/config/pilot_leader_follower.json --capture experiments/20261002_010850_ttc_run01_capture:ttc_run01:tt_seed2_locC:experiments/20261002_010850_ttc_run01_capture/airsim_settings.json --capture experiments/20261002_011012_ttc_run02_capture:ttc_run02:tt_seed2_locC:experiments/20261002_011012_ttc_run02_capture/airsim_settings.json --capture experiments/20261002_011128_ttc_run03_capture:ttc_run03:tt_seed2_locC:experiments/20261002_011128_ttc_run03_capture/airsim_settings.json --capture experiments/20261002_011414_ttc_run04_capture:ttc_run04:tt_seed2_locC:experiments/20261002_011414_ttc_run04_capture/airsim_settings.json --capture experiments/20261002_011526_ttc_run05_capture:ttc_run05:tt_seed2_locC:experiments/20261002_011526_ttc_run05_capture/airsim_settings.json --capture experiments/20261002_011639_ttc_run06_capture:ttc_run06:tt_seed2_locC:experiments/20261002_011639_ttc_run06_capture/airsim_settings.json --capture experiments/20261002_012018_ttc_run08_capture:ttc_run08:tt_seed2_locC:experiments/20261002_012018_ttc_run08_capture/airsim_settings.json --gate-override max_yaw_rate_rad_s=1.0 --gate-override max_speed_variation_fraction=0.35`
- exit code: 0
- log: `results/20261002_second_location/pipeline/logs/dataset_build.log`

## labels

- time (UTC): 2026-10-02T05:21:46.956325
- interpreter: /home/holetown/ros2_env/bin/python3
- git commit: 0e060c5f93be5f94263e656a15a4d4fad7d5d1d1
- output: `datasets/20261002_second_location_trackC_wingates/surface_labels.json`
- surface_source: layout
- per-surface summary: {"smooth": {"count": 18, "mz_mean": 0.030991016160664367, "mz_std": 0.02368608631982089}, "boundary": {"count": 34, "mz_mean": 0.8382469710802055, "mz_std": 0.49716011184528425}, "coarse_rock": {"count": 9, "mz_mean": 1.8873133911070892, "mz_std": 0.16273562043250692}, "fine_gravel": {"count": 23, "mz_mean": 0.9635114496120771, "mz_std": 0.2374988922301313}}

