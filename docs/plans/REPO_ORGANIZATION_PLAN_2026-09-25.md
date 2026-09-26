# Plan — organise, document and clean the repository; give the user a toolkit

**Created:** 2026-09-25 · **Requested by:** user ("push everything; organise; scripts for Unreal and useful
things so I can use them without asking; detailed documentation; a README in every folder; clean anything
abnormal; make agents and implement").

## Principles (why the plan looks like this)
1. **Do not move working code.** 72 scripts import each other through `scripts/` and hard-coded paths. The
   knowledge base, results and git history also cite those paths. Renaming or moving them would break
   captures and the record for little gain. Organisation comes from **indexes, READMEs and one user-facing
   command** instead.
2. **Delete nothing.** Clean-up means ignoring, moving untracked clutter, or listing items for the user to
   decide (AGENTS.md: never delete evidence).
3. **Every claim is checked.** A README describes what the code actually does (read the source), not what a
   file name suggests.
4. **One commit per coherent step, pushed.** Raw data (captures, datasets, weights) never goes into git.

## Phase 0 — Backup (done 2026-09-25)
- All commits were already on GitHub.
- Committed the record files of all 71 untracked captures (`7a892d0`, 92 files, 120 KB). The raw streams
  (18 GB) stay on disk.
- HERCULES `ue54`: tracked the 5.4 editor-throttle config and ignored the Cesium cache (`62d6dbbc`).

## Phase 1 — Audit (agent: repo-auditor, read-only) → `docs/audit/REPO_AUDIT_2026-09-25.md`
For every script and module: purpose, status (current / legacy / test / unknown), interpreter
(`herculesvenv` vs `.venv-terrain` vs system), inputs, outputs, and what it calls. Also every top-level
folder: what it holds and whether it is tracked. Also a list of anomalies (clutter, duplicates, broken
references, stale docs, oddities) with evidence.

## Phase 2 — in parallel
| Agent | Writes (only these) | Deliverable |
|---|---|---|
| toolkit-builder | `tools/`, `docs/USER_GUIDE.md`, new helper scripts in `scripts/` (new files only) | `tools/rae`: one command for everyday tasks (status, open Unreal, start/stop simulator, drone up, turn Husky, survey, capture, check, dataset, evaluate, figures, index, graph, backup) plus a how-to guide |
| docs-writer (code) | `README.md` files under `scripts/`, `ml/`, `simulation/`, `ros2_ws/`, `setup/`, `config/`, `features/`, `log/`, `literature/`, `docs/` subfolders | a README in every code/doc folder |
| docs-writer (data) | `README.md` under `results/`, `experiments/`, `rosbags/`, `datasets/`, `models/`; `scripts/index_records.py`; `experiments/INDEX.md`, `results/INDEX.md` | a README per result/data folder plus generated indexes |
| repo-cleaner | `.gitignore`, moves of **untracked** clutter only, `docs/audit/CLEANUP_REPORT_2026-09-25.md` | tidy root and ignore rules; a decision list for the user |

**README scope.** Every top-level folder, every code folder, every `results/<run>/`, `experiments/` and
`rosbags/<bag>/` folder. Generated sub-folders (`fold_*`, `*_train`, `*_eval`, raw capture sub-streams) are
described by their parent's README rather than getting one each. Hundreds of copies of boilerplate would
bury the useful ones.

## Phase 3 — Review (agent: code-reviewer, read-only)
Check that README links point to files that exist, that every `tools/rae` sub-command runs `--help`,
that no existing script path changed, that the tests pass
(`PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python3 -m pytest -q ml/aerial_features/tests scripts/tests`), and that the
new helpers keep the physical-robot and simulator safety rules.

## Phase 4 — Integrate (main session)
Fix review findings. Rewrite the root `README.md` and the "Start here" section of `docs/CODEBASE_MAP.md`
and `AGENTS.md`. Refresh Graphify. Commit each coherent step and push.

## Safety for this work
- The user's Unreal Play session may be running. Agents may use **read-only** RPC calls only (poses, ports).
  Nothing that moves a vehicle, and no editor or simulator is started or stopped.
- No agent commits or pushes. The main session reviews the diff and commits.
- No physical robot is involved.

## Outcome (2026-09-26) — done
| Phase | Result | Commit |
|---|---|---|
| 0 Backup | capture records + 5.4 config tracked | `7a892d0`, HERCULES `62d6dbbc` |
| 1 Audit | `docs/audit/REPO_AUDIT_2026-09-25.md`; found launchers reverting the clock fix → fixed | `45f8cc4` |
| 2 Toolkit | `tools/rae` + 5 helpers + `docs/USER_GUIDE.md` | `063e7ad` |
| 2 Clean-up | ignore rules (raw streams only), 86 older capture records tracked, stray logs moved | `65aa031` |
| 2 Docs | README in every folder, `experiments/INDEX.md`, `results/INDEX.md`, new root/docs README | `2ea9845` |
| 3 Review | safety passed; fixed: index "real" label, backup scope/deletions/record list, JSON output, drone control, Welch setting | above |
| — | RA01 claim corrected: gravel/asphalt 3.8× (label method), not 6× | `95f415c` |

**Open decisions for the user** (details: `docs/audit/CLEANUP_REPORT_2026-09-25.md`): guard or retire the hazardous
legacy scripts (kill-all launchers, `/cmd_vel` publishers, `setup/install_hercules.sh` `git add .`,
`sync_to_jackal.sh` 22 GB incl. quarantine); dangling tracked symlinks in `log/`; stale start documents in
`docs/reference/`; requirements file vs installed versions. Known tool limits (review L3, L4, L5, L15, L16):
partial captures not auto-marked, IMU gaps interpolated in `rae check`, `--overwrite` merges old keys, spawn
offset hard-coded, no tests for the new helpers yet.
