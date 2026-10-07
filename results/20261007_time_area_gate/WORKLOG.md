# Time/stall/area gate — work log

## Before seed-4 drives (2026-10-07)

- Registered the design at `a98643d` and corrected its nine-frame survey count at `dcc22d0`, both before seed-4 captures. `specs.json` fixes the 30 route names, positions, speeds and 10 area-primary drives.
- Stopped only the related `drone_follow.py` process for exclusive simulator use; set `results/20261002_paper_completion/GPU_HOLD`. Parked the simulated Husky at N9/E9, then built seed 4 (`build_track.log`): 2,112 terrain objects, parked IMU 52.6/s. Layout and raw captures are under `results/20261007_time_area_gate/track_seed4/` and `experiments/`, respectively.
- Captured nine RGB/depth survey frames under `experiments/20261007_seed4_survey/frames/`. `SURVEY_CHECK.json`: all nine files have different image hashes, settled drone pose, tilt <0.5° and valid depth. No drone frame is a fixture.
- Initial `build_costmap.py` run wrote a map then failed at its optional Dijkstra demo path: the default start E8/N9 was masked around the parked robot (`build_costmap.log`). Re-ran with mapped demo start E8/N13.5 and goal E8/N44.5; command completed (`build_costmap_complete.log`). Every array in the two costmap NPZs is identical. The complete DINOv2 map has predicted strip means smooth 0.174, fine gravel 0.593, coarse rock 1.197. This map order is a plausibility check, not a new test result.
- `trajectory_stall_test.py fit` used 610 mapped segments from 48 existing drives, with six noncompletion events. `predict` wrote route risks for all 30 seed-4 references; no map gap. The minimum and maximum route risks are 0.076 and 0.670. All source labels predate this layout.
- `trajectory_test.py run --predict-only` fitted on 993 existing windows from 83 drives and wrote time/outcome predictions for all 30 seed-4 references; no cost-map gap. To verify that the new predict-only path did not change the original model, ran it for seed 1 and compared 50 image predictions with the saved primary results (maximum absolute difference 5.2e-14).
- `geometric_predictors.py plans --restrict-known` wrote 30 survey-region area/clearance predictions (`geometry_pre_drive/`). The 15 m footprint of every reference is 81.4% or more within known survey cells (`COVERAGE_CHECK.json`); all labels will use precisely those known cells. This does not retrospectively change the old all-cell FAIL.
- Targeted tests: 47 passed with `PYTHONPATH=. PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 pytest -q scripts/tests/test_trajectory_test_area.py scripts/tests/test_trajectory_stall_test.py scripts/tests/test_trajectory_outcomes.py ml/costmap/test_multiobjective.py`.

The predicted outputs and their SHA-256 hashes are in `FREEZE.json`. No seed-4 outcome capture existed when they were written.

## Captures and scores (2026-10-07 UTC)

- `bash results/20261007_time_area_gate/drive_set.sh --go` finished at 03:08 UTC with 30/30 manifest entries and no
  missing or duplicate frozen route. Raw recordings are in `experiments/20261006_*_ta_s4_*_capture/` (local-time names),
  manifest in `runs/20261007_022104_seed4/`, console output in `drive_set_go.log`. Two real simulator stalls were
  retained; eight `check.json` files have gate failures. The first two speed failures were inspected during capture.
- Area scorer was committed as `95d5715` while captures were underway; it implements the registered 10-name area
  rule. Scoring code commit `f2a89d5` then made both area and stall scorers enforce the **already registered** capture
  gate and made the stall score require an observed event. This was after observing the first two speed-check failures,
  before aggregate outcomes were scored. No model, tolerance, drive, map, prediction or capture check was changed.
- Labels: `/home/holetown/hercules_ws/herculesvenv/bin/python scripts/trajectory_outcomes.py --manifest
  results/20261007_time_area_gate/runs/20261007_022104_seed4/manifest.jsonl --out
  results/20261007_time_area_gate/labels`. Thirty drives, 385 measured segments; 28 complete, two stalled.
- Risk: `/home/holetown/ros2_env/bin/python3 scripts/trajectory_stall_test.py score --predictions
  results/20261007_time_area_gate/predictions_frozen.json --drives
  results/20261007_time_area_gate/labels/drives.csv --manifest
  results/20261007_time_area_gate/runs/20261007_022104_seed4/manifest.jsonl --out
  results/20261007_time_area_gate/stall_scores.json` — FAIL, Brier difference +0.256 (95% CI +0.138 to +0.352).
- Time: `trajectory_test.py run --test-layout-seed 4 --time-completed-only` with the frozen reference/costmaps and
  `labels/{segments,drives}.csv` wrote `time_scores/` (`time_scores.log` has the full command output). FAIL on 28
  complete drives; image MAE 3.109 s vs speed-only 2.450 s. Every post-drive prediction equals its frozen value.
- Area: `geometry_validate_command.json` is the exact `.venv-terrain/bin/python
  scripts/geometric_predictors.py validate` invocation with nine survey frames, ten named captures and `--every 1`.
  It wrote `geometry_measured/` and `geometry_validate.log`; `python3 score_area.py --manifest
  runs/20261007_022104_seed4/manifest.jsonl` wrote `area_scores.json`. Raw area errors pass 10/10; strict area
  FAILS due three failed capture gates. d_min passes 5/10.
- `AUDIT.json` rechecked all 11 `FREEZE.json` SHA-256 hashes, names, captures, LiDAR scan counts and label variance.
  No hashes changed; 150 scored prediction rows match frozen predictions exactly. Full interpretation: `RESULTS.md`.
- Four generated CSVs were normalized from CRLF to LF before committing; CSV parsing before and after produced
  identical logical rows and values. The raw captures and frozen pre-drive files were not altered.
- Restarted the simulated drone follower (PID 670773, log `log/drone_follow_20261006_230943.log`) and cleared the
  capture-only `GPU_HOLD`. No physical robot commands were sent. Other untracked captures and the pre-existing
  modified weekly record were left untouched.
