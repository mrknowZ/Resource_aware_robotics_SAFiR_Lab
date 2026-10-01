# Splits (fixed 2026-10-01 before any training)
`transfer_folds.json`: same design as `results/20260926_positive_control_eval/splits/transfer_folds.json` (train training-track
runs 01-12, validate 13-14, test the held-out track), with the `bev_` run ids. All 8 held-out runs are valid this time
(the 2026-09-26 set lost tth_run01 to an IMU gap), so the test set has 8 runs. Identical for the drone and front views.
