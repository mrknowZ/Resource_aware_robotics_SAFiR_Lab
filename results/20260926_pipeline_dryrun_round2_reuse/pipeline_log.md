# Pipeline log -- 20260926_pipeline_dryrun_round2_reuse

**DRY RUN -- reuse of results/20260924_round2_dataset (copied, not a new capture); surface = recorded terrain field, proving the LORO oracle/model code path end to end with >=2 (and >=3) runs**

argv: `scripts/positive_control_pipeline.py 20260926_pipeline_dryrun_round2_reuse --note DRY RUN -- reuse of results/20260924_round2_dataset (copied, not a new capture); surface = recorded terrain field, proving the LORO oracle/model code path end to end with >=2 (and >=3) runs --surface-source terrain --steps labels,oracle`

## labels

- time (UTC): 2026-09-26T06:44:11.102707
- interpreter: /home/holetown/ros2_env/bin/python3
- git commit: 30bc46e2b217473198a35e84396fee341878ca40
- output: `datasets/20260926_pipeline_dryrun_round2_reuse/surface_labels.json`
- surface_source: terrain
- per-surface summary: {"gravel_yard": {"count": 40, "mz_mean": 0.11722485273870809, "mz_std": 0.20567231157862603}, "paved_lot": {"count": 18, "mz_mean": 0.003736855533346897, "mz_std": 0.004174689956768468}, "grass_strip": {"count": 15, "mz_mean": 0.05638210301305981, "mz_std": 0.03950555962384748}, "grass_field": {"count": 28, "mz_mean": 0.009189141130411667, "mz_std": 0.014186784483807162}, "paved_road": {"count": 19, "mz_mean": 0.022288946453032563, "mz_std": 0.026086370768077554}}

## oracle

- time (UTC): 2026-09-26T06:44:11.317216
- interpreter: /home/holetown/ros2_env/bin/python3
- git commit: 30bc46e2b217473198a35e84396fee341878ca40
- output: `results/20260926_pipeline_dryrun_round2_reuse/oracle/oracle_summary.json`
- n_samples=120 n_runs=9
- d_rmse=+0.00146 ci=[-0.017385390872475995, 0.03964745921458584] h4_pass=False

## models (loro_cv.py)

- time (UTC): 2026-09-26T06:46:27.901076
- interpreter: /home/holetown/ros2_env/bin/python3
- git commit: 30bc46e2b217473198a35e84396fee341878ca40
- command: `/home/holetown/ros2_env/bin/python3 /home/holetown/resource_aware_exploration/scripts/loro_cv.py /home/holetown/resource_aware_exploration/datasets/20260926_pipeline_dryrun_round2_reuse/dataset/dataset.json /home/holetown/resource_aware_exploration/results/20260926_pipeline_dryrun_round2_reuse/models --metric Mz --epochs 1 --seeds 0 --device cpu --models resnet18 --ridge`
- exit code: 0
- log: `results/20260926_pipeline_dryrun_round2_reuse/logs/models.log`

## bootstrap (bootstrap_eval.py)

- time (UTC): 2026-09-26T06:46:28.572336
- interpreter: /home/holetown/ros2_env/bin/python3
- git commit: 30bc46e2b217473198a35e84396fee341878ca40
- command: `/home/holetown/ros2_env/bin/python3 /home/holetown/resource_aware_exploration/scripts/bootstrap_eval.py /home/holetown/resource_aware_exploration/results/20260926_pipeline_dryrun_round2_reuse/models --n-boot 5000`
- exit code: 0
- log: `results/20260926_pipeline_dryrun_round2_reuse/logs/bootstrap.log`

