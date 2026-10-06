# WORKLOG — area definition (2026-10-06, offline; no simulator, no GPU)
- Reproduced score_primary with the unmodified script (HEAD copy) and the guessed command: identical.
- Added `--area-label/--area-known-json`, `reach-plans`, `--allow-post-drive-geometry`, `geometry_scores()` to
  scripts/trajectory_test.py; re-ran score_primary, score_primary_excl_lane01 (no --geometry) and score_secondary
  (labels_existing segments) into scratch: all byte-identical to the committed files.
- score_known_refpath/ (validate every1): 8/10 within ±10 %. reach_plans/ -> geometry_reach_seed1/ (.venv-terrain plans,
  same frames as geometry_seed1) -> score_known_reach_DIAGNOSTIC/: 7/10. Guard checks: reach plans refused without
  --allow-post-drive-geometry; every2 validate refused.
- Tests: scripts/tests/test_trajectory_test_area.py 5 pass; with test_trajectory_outcomes + test_multiobjective 45 pass.
