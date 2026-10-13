# HANDOFF — 2026-10-13

## Verified / evidence
- Directory roles and safe restructuring recorded in `docs/PROJECT_STRUCTURE.md` and
  `docs/audit/STRUCTURAL_REVIEW_2026-10-13.md`. The root fixture command moved to
  `scripts/fixtures/run_fixture.py`; ran via `python3 -m scripts.fixtures.run_fixture`
  in a temporary directory and output `domain: fixture`.
- Graphify rebuilt after the script move; final `--check` reported CURRENT, 292 sources.
- `git diff --check` passed. No research evaluation or simulator run was performed.
- Prior cleanup evidence remains in `docs/audit/CLEANUP_2026-10-13.md`:
  228 selected tests passed; the removed drone-lane failure was not fixed.

## Changed / commits
- Updated root/script/codebase navigation and fixture references; added a folder guide,
  fixture README, structural audit and knowledge-base entry. Refreshed Graphify.
- A local commit for this coherent structure change will be recorded in git history.

## Running / open / blockers
- No simulator, recording or training started this session. Existing process state was
  not inspected. Existing log symlink deletions and untracked data were left untouched.
- `df -h .` showed 22G available, 99% used; see the structural audit for priorities.
- Research gate remains independent registration and new-site data in
  `docs/plans/JACKAL_METHOD_REPAIR_PLAN_2026-10-12.md` (not reassessed here).

## Next gate
Add a read-only `rae doctor` and an offline test aggregator; extract shared helpers
from field experiment scripts one at a time with behavior checks.
