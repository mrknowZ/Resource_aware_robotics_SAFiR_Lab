# features/ — empty placeholder

This folder holds only a `.gitkeep`, committed on 2026-09-03 ("Track empty project directories"). Nothing
in `scripts/`, `ml/`, `ros2_ws/` or `simulation/` reads or writes it (audit A8, grepped).

Feature outputs actually live elsewhere:
- per-fold model outputs of the evaluations: `results/<name>/fold_*`;
- DINO token dumps of the demos: `experiments/aerial_demo/features/`, `experiments/dinov3_uav_demo/results_live/`.

Whether to keep or remove the folder is the user's decision (audit A8; `docs/audit/CLEANUP_REPORT_2026-09-25.md`).
Do not put research outputs here: captures go to `experiments/`, datasets to `datasets/`, evaluations to
`results/`, weights to `models/`.
