# Reproduce the audited results

Run from `/home/holetown/resource_aware_exploration`. This audit began at `main` `2b96413`; field analysis is on `field/jackal-s1-s2-labels-20261004` `33dafd6`. The current tree also contains pre-existing uncommitted source and untracked captures, so a commit hash alone does not recreate every input. Check `git status --short` first. The previous handoff identifies the substep HERCULES plugin as `ce52a62e`.

## Inputs and environment

| Item | Location / version | Domain |
|---|---|---|
| Paired E5 images/labels | `datasets/20261003_gimbal_pair_drone_ACD/dataset/dataset.json`; 1,456 samples, 23 runs, A/C/D | synthetic simulation |
| E5 folds and predictions | `results/20261003_gimbal_experiment/e1_S/{drone,front}_{Mz,Momega}/` | synthetic simulation |
| Planner surveys / route plans | `results/20260926_test_track_heldout/frames/`; `results/20261006_planner_models/plan_*/drive_plan.json` | simulation |
| Substep manifests | `results/20261003_power_model/validation/runs/20261006_{162045_s1_bare,170513_s2_track_D,173136_s2_track_C}/manifest.jsonl` | simulation; incomplete |
| Geometry check | `results/20261006_geometric_predictors/validation_seed0/validation.json` | simulation, measured-pose diagnostic |
| Real Jackal labels | field branch `results/20261004_jackal_s1_s2_labels/`; raw releases under `datasets/field/` as documented there | real; exploratory |

Ubuntu 22.04 / Python 3.10.12 is the target. `.venv-terrain`: numpy 1.21.5, scipy 1.8.0, torch 2.10.0+cu128. Energy analyzer uses system `python3` plus numpy. ROS 2 Humble is the target stack; no ROS node or physical controller is run by these commands.

## Offline commands verified in this session

```bash
python3 results/20261006_sprint/recompute_e5.py
PYTHONPATH=. PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 pytest -q scripts/tests/test_trajectory_outcomes.py ml/costmap/test_multiobjective.py
.venv-terrain/bin/python scripts/plan_multiobjective.py reproduce \
  --plans results/20261006_planner_models/plan_resnet18_s0_inflate2p5/drive_plan.json \
          results/20261006_planner_models/plan_dinov3_s0_inflate2p5/drive_plan.json \
          results/20260930_costmap_drive_test/plan_dinov2_s0_inflate2p5/drive_plan.json \
  --out results/20261006_sprint/planner_reproduction
```

The first writes `results/20261006_sprint/RECOMPUTED_E5.json`. The second passed 40 tests. The third writes `results/20261006_sprint/planner_reproduction/reproduction.json` and printed `REPRODUCED`. The E5 script computes pooled point estimates; the saved E5 Table I contains the original run-cluster confidence intervals.

To rerun each substep signal on the existing **partial** validation captures (5,000 bootstrap resamples, seed 0; no fixture allowance):

```bash
for signal in P_shaft_ss P_trac_ss; do
  python3 results/20261003_power_model/validation/analyze_power_validation.py \
    --manifest results/20261003_power_model/validation/runs/20261006_162045_s1_bare/manifest.jsonl \
               results/20261003_power_model/validation/runs/20261006_170513_s2_track_D/manifest.jsonl \
               results/20261003_power_model/validation/runs/20261006_173136_s2_track_C/manifest.jsonl \
    --signal "$signal" --out "results/20261006_sprint/energy_partial/$signal"
done
```

These write under `results/20261006_sprint/energy_partial/`. Review `validation_report.json`, exclusions and actual values; a successful command is not a PASS. The data reject both signals even though two planned parts are missing.

Field results can be inspected without changing the active checkout:

```bash
git show field/jackal-s1-s2-labels-20261004:results/20261004_jackal_s1_s2_labels/README.md
git show field/jackal-s1-s2-labels-20261004:results/20261004_jackal_s1_s2_labels/grass_vs_asphalt.json
```

The field branch's `results/20261004_jackal_s1_s2_labels/run_all.sh` contains raw-release commands. It was executed in a detached worktree with the local releases, and five key CSV/JSON artifacts were byte-identical to the branch's tracked versions ([FIELD_REPRODUCTION.md](FIELD_REPRODUCTION.md)). It requires the verified raw releases in `datasets/field/` and the branch's source files. No physical robot commands appear here.

## Integrity checks before reuse

- Read `DATASET_AUDIT.json` for domain, folds and run overlap. Do not use Protocol P as held-out evidence.
- Keep E5 image patch size (1.5 m), sampling spacing (0.3 m), minimum label window (2 s), and trajectory segment length (2.5 m) distinct.
- Keep the 2026-09-17 fabricated-data quarantine excluded. A fixture, proxy or simulation label must remain tagged with its true domain.
- Check simulator manifests and capture gate status before aggregating; the energy report excluded one gapped run and retained the missing-capture incident.
