# docs/audit/ — repository audits and clean-up reports

Read-only inventories of the repository and the decisions that follow from them. They record what each
script and folder is, which interpreter it needs, what it writes, and anything odd, with evidence.

| File | What it is | Date |
|---|---|---|
| [`REPO_AUDIT_2026-09-25.md`](REPO_AUDIT_2026-09-25.md) | Full audit at commit `7a892d0`: every script and module (purpose, status, interpreter, outputs, callers), every top-level folder, anomalies **A1–A24** with evidence, stale documentation references, and what was not verified | 2026-09-25 |
| [`CLEANUP_REPORT_2026-09-25.md`](CLEANUP_REPORT_2026-09-25.md) | What the repo-cleaner changed (ignore rules; untracked clutter moved, e.g. root logs → `log/stray_root_logs/`) and a decision list for the user, including N1 (a tracked `check.json` overwritten by the new `check_capture.py`, since changed to write `check_<stamp>.json`) | 2026-09-25 |
| [`COMMIT_REWRITE_2026-10-01.md`](COMMIT_REWRITE_2026-10-01.md) | Why and how AI-attribution trailers were removed from two 2026-09-28 commits (main and the outdoor field branch), the verification, the local backups, and the old → new commit-ID table for reading older documents | 2026-10-01 |

Known corrections to the audit (found while writing READMEs on 2026-09-25):
- The terminal's `python3` is `~/ros2_env/bin/python3` (activated by `~/.bashrc`). It has numpy 2.2.6,
  torch and `transformers`; the 2026-09-24 evaluations ran under it (their `config.json` records numpy 2.2.6).
  The audit's statement that only `.venv-terrain` has `transformers` holds for `/usr/bin/python3` only.
- `scripts/hercules_diagnostics/add_player_start.py` **does** save `/Game/CityMapCalibrated` and quits the
  editor (the audit says it does not save).

These documents are dated snapshots: re-check anything that may have changed since.

Related: [`../../scripts/README.md`](../../scripts/README.md) (the script index built from the audit) ·
[`../plans/REPO_ORGANIZATION_PLAN_2026-09-25.md`](../plans/REPO_ORGANIZATION_PLAN_2026-09-25.md) · [`../README.md`](../README.md)

- [2026-10-16 repository/status audit](REPOSITORY_STATUS_2026-10-16.md): organization, preserved paths, current implementation and open gates.
- [Complete source index](SOURCE_INDEX.md): generated folder/file/symbol/import inventory (`rae structure --write`).
