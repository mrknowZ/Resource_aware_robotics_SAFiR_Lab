# 20260926_pipeline_dryrun -- DRY RUN, not a research result

**Purpose:** validate `scripts/positive_control_pipeline.py` (workstream P,
`docs/plans/POSITIVE_CONTROL_PROGRAM_2026-09-26.md`) end to end on data that already
exists, before workstream S has produced any real test-track captures or
`results/20260926_test_track/layout.json` (checked: only `frames/` and `STATUS.md`
exist there as of this run). **Every number below is either a null/negative result on
an already-known-null dataset, or a deliberate refusal. None of it is evidence about
a real positive control.**

Git commit for every run below: `30bc46e2b217473198a35e84396fee341878ca40`. Interpreter:
`/home/holetown/ros2_env/bin/python3` throughout, logged per command in each run's
`pipeline_log.md`.

## Part 1 -- single real capture, geometric labels, LORO refusal (proves the labels-step geometry)

Fixture layout: `results/20260926_pipeline_dryrun/layout_fixture.json` (`"fixture": true`),
two 6 m-wide strips built directly from
`experiments/20260924_173730_ra01_test03_asphalt_to_gravel_capture/Husky1/pose_world_frame.txt`
(start (n,e) = (-0.955, -0.560), unit heading (0.6599, -0.7514), whole 22.28 m drive has
max lateral deviation 1.8 cm from that line): `section_A` 0-8 m along-track,
`section_B` 9-21 m, 1 m gap left deliberately unlabelled.

```
scripts/positive_control_pipeline.py 20260926_pipeline_dryrun_single \
  --settings simulation/hercules/uav_husky/config/pilot_leader_follower.json \
  --capture experiments/20260924_173730_ra01_test03_asphalt_to_gravel_capture:RA01T3:asphalt_to_gravel \
  --layout results/20260926_pipeline_dryrun/layout_fixture.json \
  --steps dataset,labels,oracle
```

- **dataset** (`datasets/20260926_pipeline_dryrun_single/`): 13 samples, 1 run.
  `acceptance.json`: `accepted: false` -- `mz_not_speed_driven` fails (Spearman(Mz,
  speed) = +0.335, over the 0.30 threshold; with only 13 samples this is a noisy
  estimate, not asserted as a real speed confound). Reported as found, not adjusted.
- **labels** (`datasets/20260926_pipeline_dryrun_single/surface_labels.json`): every
  sample's along-track position recovered from `xy_yaw` and the frame conversion below
  lines up with the capture's own independent `check.json` segment split
  (`asphalt_1_7m`, `gravel_9_21m`, computed on 2026-09-24 from the raw IMU, unrelated to
  this pipeline): 1 sample at ~6.3 m -> `fixture_surface_A`, 3 samples in the 7-8.5 m
  boundary gap -> `boundary`, 9 samples at 8.9-20 m -> `fixture_surface_B`. This is the
  concrete evidence the NED/ENU conversion and point-in-polygon/boundary logic are
  correct on real data, not just on synthetic unit-test squares.
- **oracle**: refused cleanly (by design) -- `"the oracle step needs >= 2 runs for
  leave-one-run-out; found 1 (['RA01T3'])."`, written to
  `results/20260926_pipeline_dryrun_single/oracle/REFUSED.txt`.
- Run time: all three steps completed in under 2 seconds (dataset build is the only
  child process and it is small: 22 s of capture, 22 frames).

## Part 2 -- existing 9-run dataset, terrain field as "surface" (proves the oracle/model/bootstrap code path)

`datasets/20260926_pipeline_dryrun_round2_reuse/` is an exact copy of
`results/20260924_round2_dataset/dataset/dataset.json` + `patches/` (120 samples, 9
runs, 5 terrains) and its `acceptance.json`, made so this step could run without a
test track; **the original `results/20260924_round2_dataset/` was not modified.**
`--surface-source terrain` uses each sample's own recorded `terrain` field as
"surface" instead of layout geometry -- documented in the labels output as
`"note": "surface = each sample's recorded terrain field, NOT strip geometry"`.

```
scripts/positive_control_pipeline.py 20260926_pipeline_dryrun_round2_reuse \
  --surface-source terrain --steps labels,oracle

scripts/positive_control_pipeline.py 20260926_pipeline_dryrun_round2_reuse \
  --models resnet18 --epochs 1 --seeds 0 --device cpu --ridge --steps models,bootstrap
```

- **labels**: 120/120 samples labelled by terrain (gravel_yard 40, paved_lot 18,
  grass_strip 15, grass_field 28, paved_road 19); per-surface Mz mean/std in
  `results/20260926_pipeline_dryrun_round2_reuse/pipeline_log.md`.
- **oracle** (H4 code path, `results/20260926_pipeline_dryrun_round2_reuse/oracle/`):
  9-fold leave-one-run-out, cluster bootstrap by run (5000 resamples). d(RMSE) =
  +0.00146, 95% CI [-0.0174, +0.0396] -- **does not exclude 0: H4 not established on
  this dataset**, consistent with this dataset's already-documented null result
  (`results/20260924_round2_eval_by_run/`). This is expected, not a new finding.
- **models/bootstrap** (H5 code path, `results/20260926_pipeline_dryrun_round2_reuse/models/`):
  **quick config only** -- `resnet18` (random-init, no pretrained weights),
  `epochs=1`, `seed=[0]`, `--device cpu`, plus colour ridge and constant. DINOv2/DINOv3
  were **not** run in this dry run: DINOv2's local pinned weights exist
  (`~/.cache/aerial_demo/dinov2_vits14_pretrain.pth`) but DINOv3 loads
  `facebook/dinov3-vits16-pretrain-lvd1689m` via `transformers.from_pretrained`, an
  untested network/gated-model dependency in this session; more importantly, workstream
  S was actively running the UE5 simulator on this machine's only GPU
  (`nvidia-smi` showed `UnrealEditor` holding ~4.2 GB, confirmed by `ps aux` before this
  step ran) while this dry run executed, so `--device cpu` and the cheapest model were
  chosen deliberately to avoid contending with or destabilizing S's live capture. Total
  wall time for `loro_cv.py` (9 folds x 2 models) + `bootstrap_eval.py`: ~2 min 16 s.
  1-epoch random-init ResNet18 is worse than the constant predictor (RMSE +0.172,
  MAE +0.216 over constant) -- expected and correct for an untrained model, not a
  finding about ResNet18's real skill (see `docs/plans/POSITIVE_CONTROL_PROGRAM_2026-09-26.md`:
  H5 is only meant to be read once H4 passes; it was run here purely to prove the
  code path, exactly as this section's heading says).
  `BOOTSTRAP.md`, `loro_summary.json`, `protocol.json` are in
  `results/20260926_pipeline_dryrun_round2_reuse/models/`.

## Frame-convention check (also unit-tested)

`ml/aerial_features/hercules_import.py`'s `ned_pose_row_to_enu` converts a world-NED
pose row to `(t, x_enu=east=y_ned, y_enu=north=x_ned, yaw_enu, height_up)`; a
dataset sample's `xy_yaw` is exactly that `(x_east, y_north, yaw)`. `layout.json`
polygons are `[north, east]` pairs in the same NED-origin metres as
`pose_world_frame.txt`'s `px, py` columns. `enu_xy_to_ne(x_east, y_north) -> (north,
east) = (y_north, x_east)` inverts this. Verified two ways:
1. Unit test `test_ned_to_enu_roundtrip_matches_importer`
   (`scripts/tests/test_positive_control_pipeline.py`) round-trips an arbitrary NED
   pose row through the real importer function and back.
2. Part 1 above: the geometric labels this produced on real RA01 capture data land
   exactly where that capture's independently-computed `check.json` segments
   (`asphalt_1_7m`, `gravel_9_21m`) say the asphalt/gravel transition is.

## Unit tests

`PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 /home/holetown/ros2_env/bin/python3 -m pytest -q
scripts/tests/test_positive_control_pipeline.py`: **16 passed** (point-in-polygon,
point-segment distance, boundary-margin classification including the multi-strip
overlap case and the exactly-on-a-shared-edge case, NED/ENU round-trip, per-surface
summary, terrain-source labelling, cluster-bootstrap determinism/zero-error sanity
checks). Full `scripts/tests/` suite: 28 passed, nothing regressed.

## How to run on the real track captures

Once workstream S has produced `results/20260926_test_track/layout.json` and >= 3
capture runs across the strips:

```
scripts/positive_control_pipeline.py 20260926_positive_control \
  --layout results/20260926_test_track/layout.json \
  --settings simulation/hercules/uav_husky/config/pilot_leader_follower.json \
  --capture experiments/<run1>_capture:R1:mixed \
  --capture experiments/<run2>_capture:R2:mixed \
  --capture experiments/<run3>_capture:R3:mixed \
  --models resnet18 dinov2 dinov3 --ridge --epochs 40 --seeds 0 1 2 --device cuda
```

(add one `--capture` per run; `--steps dataset,labels,oracle,models,bootstrap` is the
default and can be narrowed with `--steps`; `--force` reruns a step, moving its
previous output aside with a timestamp rather than deleting it.)
