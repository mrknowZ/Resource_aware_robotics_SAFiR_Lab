# HANDOFF — 2026-10-13

## Verified / evidence
- The root fixture command now lives in the existing `scripts/tests/` folder.
  Run `python3 -m scripts.tests.run_fixture` from the repository root; a
  temporary-directory run produced a dataset marked `domain: fixture`.
- Main and script navigation now points to the active Jackal study and the
  relocated fixture command (`README.md`, `docs/CODEBASE_MAP.md`,
  `scripts/README.md`, `scripts/tests/README.md`).
- Graphify was rebuilt and `--check` reported CURRENT, 292 sources.
- No research evaluation or simulator run was performed this session.

## Changed / commits
- `d3a3f5b` initially moved the fixture runner and added new guide files.
- The follow-up commit removed those guides after the user's correction and
  placed the runner in the existing tests folder. See git history for its hash.
- Structural mistake and fix recorded in `docs/knowledge_base/tooling.md`.

## Running / open / blockers
- No simulator, recording or training started this session. Existing process
  state was not inspected. Pre-existing log symlink deletions and untracked
  experiment/result data were left untouched.
- The prior selected suite had 228 passing tests; it was not rerun here.
- Research gate remains independent registration and new-site data in
  `docs/plans/JACKAL_METHOD_REPAIR_PLAN_2026-10-12.md` (not reassessed).

## Next gate
Improve environment checks and test entry points in existing files. Move any
further code only after checking imports, cited paths and behavior.
