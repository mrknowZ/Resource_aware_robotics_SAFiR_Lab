# Pipeline log -- 20260926_pipeline_dryrun_single

**DRY RUN -- single RA01 capture, one run only (LORO refusal expected at oracle step)**

argv: `scripts/positive_control_pipeline.py 20260926_pipeline_dryrun_single --note DRY RUN -- single RA01 capture, one run only (LORO refusal expected at oracle step) --settings simulation/hercules/uav_husky/config/pilot_leader_follower.json --capture experiments/20260924_173730_ra01_test03_asphalt_to_gravel_capture:RA01T3:asphalt_to_gravel --layout results/20260926_pipeline_dryrun/layout_fixture.json --steps dataset,labels,oracle`

## dataset (build_route_dataset.py)

- time (UTC): 2026-09-26T06:43:10.912304
- interpreter: /home/holetown/ros2_env/bin/python3
- git commit: 30bc46e2b217473198a35e84396fee341878ca40
- command: `/home/holetown/ros2_env/bin/python3 /home/holetown/resource_aware_exploration/scripts/build_route_dataset.py /home/holetown/resource_aware_exploration/datasets/20260926_pipeline_dryrun_single --settings simulation/hercules/uav_husky/config/pilot_leader_follower.json --capture experiments/20260924_173730_ra01_test03_asphalt_to_gravel_capture:RA01T3:asphalt_to_gravel`
- exit code: 0
- log: `results/20260926_pipeline_dryrun_single/logs/dataset_build.log`

## labels

- time (UTC): 2026-09-26T06:43:10.916223
- interpreter: /home/holetown/ros2_env/bin/python3
- git commit: 30bc46e2b217473198a35e84396fee341878ca40
- output: `datasets/20260926_pipeline_dryrun_single/surface_labels.json`
- surface_source: layout
- per-surface summary: {"fixture_surface_A": {"count": 1, "mz_mean": 0.00017257429167487438, "mz_std": 0.0}, "boundary": {"count": 3, "mz_mean": 0.000590229070807201, "mz_std": 0.00024508019848013587}, "fixture_surface_B": {"count": 9, "mz_mean": 0.0017649206729000552, "mz_std": 0.0007309559506613808}}

## oracle

- time (UTC): 2026-09-26T06:43:10.917886
- interpreter: /home/holetown/ros2_env/bin/python3
- git commit: 30bc46e2b217473198a35e84396fee341878ca40
- REFUSED: the oracle step needs >= 2 runs for leave-one-run-out; found 1 (['RA01T3']). Refusing.

