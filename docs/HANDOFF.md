# HANDOFF — 2026-10-13

## Verified / evidence
- All pending work committed and pushed to `origin/main`: mission profiles (rescue/explore) and the 40° tip
  default (`fc97908`, `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python3 -m pytest -q ml/costmap` → 73 passed), and the
  12–13 Oct records and knowledge-base entries on dV_wheel and skid slip (`378c355`).
- Code clean-up (`736a55a`): 43 legacy, broken or one-off tracked files removed. Recovery tag
  `pre-cleanup-20261013` (pushed). Record and the list of kept files: `docs/audit/CLEANUP_2026-10-13.md`.
- Tests after clean-up: 245 passed, 1 failed (`scripts/field/tests/test_drone_lane.py::
  test_sync_recovers_offset_within_one_frame`, 0.0388 s vs 1/30 s). That code was not touched; the failure was
  already there and is still open.
- Second pass (see record): 12 more superseded/dormant scripts removed, including the drone-lane pipeline and its
  failing test (removed, not fixed). Tests after: 228 passed. Graphify `--check` → CURRENT (292 sources).

## Left untracked on purpose (>1 MB data)
- `results/20261013_dji0012_unseen_filled/*.jpg`, `results/20261012_whole_frame_*/features.npz`,
  `experiments/20261013_dji0012_unseen/telemetry.csv`, `results/20261012_software_safety_hardening/starting.patch`.

## Running / blockers / next gate
- No simulator, recording or training started this session.
- User approved the data deletions, but the permission classifier blocked them; still to run by the user in `docs/audit/CLEANUP_2026-10-13.md` (D1 16.5 GB fold
  checkpoints, log/, superseded datasets, 1.1 GB git tmp packs). Nothing in that list was deleted. Disk at 100 % (2.2 GB free).
- Research gate unchanged: `docs/plans/JACKAL_METHOD_REPAIR_PLAN_2026-10-12.md`.
