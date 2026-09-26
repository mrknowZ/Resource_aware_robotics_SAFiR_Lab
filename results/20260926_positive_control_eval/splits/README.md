# Split definitions (fixed 2026-09-26 before any model was trained; label-blind)

- `lane_block_folds.json` -- strict spatial split. Blocks from each run's measured mean sample
  east position in `datasets/20260926_positive_control_wingates_clean` (lanes drift up to 1.2 m
  from nominal): West (E < 7.5 m) runs 02 05 07 11 12 14; East (E > 9.5 m) runs 03 04 06 08 09;
  buffer (7.5-9.5 m) runs 01 10 13 never used. Closest train/test lateral gap >= 2.2 m (run02
  E max 7.48 vs run06 E min 9.70). Validation = the training-block run farthest from the test
  block (09 or 14). Median max patch overlap of a test patch with any training patch: 0.42
  (LORO: 0.87).
- `direction_folds.json` -- train on one driving direction, test on the other (validation = the
  last sorted run of the training direction). Full spatial overlap; isolates direction-linked
  differences (speed on the smooth strip, IMU update rate 66 vs 60 /s, patch orientation).
- `transfer_folds.json` -- H6 transfer (fixed 2026-09-26 15:29 UTC by the resumed E session, before any
  model saw a held-out sample; label-blind). Dataset `datasets/20260926_positive_control_transfer_wingates_clean`
  = primary seed-0 `..._wingates_clean` + held-out `..._heldout_wingates_clean` (same builder config, verified
  identical; same husky_in_patch exclusion rule). Train = tt_run01-12 (12 runs, the same number of training
  runs as a LORO fold), val = tt_run13 (north) + tt_run14 (south) for early stopping (one per direction, the
  last two sorted runs, as in `direction_folds.json`), test = all 7 held-out runs. tth_run01 is absent: the
  builder's preflight blocked it (one 56 ms gap in genuine IMU updates > the 50 ms bridge limit).
