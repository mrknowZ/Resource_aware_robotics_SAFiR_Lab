# Repository clean-up plan — 2026-10-11 (user rule: nothing is deleted)

Built from Graphify (`graphify-out/`, fresh build, 294 sources) plus a reference count of every tracked script
(who imports it, which docs and results name it). Baseline: `REPO_AUDIT_2026-10-10.md`.

## What was found
- **Code is not dead, it is undocumented.** 22 scripts have no reference anywhere. All of them are current field
  scripts from 9–11 Oct. `scripts/README.md` listed only 4 of the 74 field scripts.
- **The old simulation scripts are already labelled** in `scripts/README.md` (§7 Legacy, §8 One-off), with hazard
  notes. Only `run_cesium_cold_test.py` and `test_husky_physics.py` were missing.
- **Moving tracked scripts would break recorded commands** in hundreds of WORKLOG/RESULTS/PROTOCOL files, so paths
  stay as they are (same conclusion as the 10 Oct audit).
- Root leftovers: `scratch/` (8 KB, untracked), `tmp_eval/` (12 KB, untracked), `tmp_train/` (472 KB, untracked),
  `features/` (2 tracked files), `tmp_fixture/` (cited by AGENTS.md).
- The `.git` folder holds leftover temporary pack files from interrupted operations (`git count-objects` warnings).

## Done (documentation only, 2026-10-11)
- [x] `scripts/README.md`: new field section 6.1–6.7. All 72 field scripts are grouped by job, with each script's own
  description, status (current / superseded / diagnostic / did-not-work) and the date added.
- [x] The 2 missing legacy scripts were added to §7.

## Needs the user's yes (no deletions)
| # | Action | Effect | Reversible |
|---|---|---|---|
| C1 | Move the untracked `scratch/`, `tmp_eval/` and `tmp_train/` into a new `archive/` folder | Tidier top level; nothing lost | Yes (move back) |
| C2 | Add `datasets/INDEX.md`: every dataset marked current / superseded / invalid, with the result folders that use it | People can find the right dataset | Yes |
| C3 | Regenerate `results/INDEX.md` and `experiments/INDEX.md` (`rae index`) | Indexes include the 2026-10-11 folders | Yes |
| C4 | Add a `README.md` to each new `results/20261011_*` folder (what it is, which script, main file) | Every folder self-explaining (project rule) | Yes |
| C5 | `git gc` | Removes only git's own temporary files; history and files unchanged | n/a (garbage only) |

## Parked (deletion candidates from the 10 Oct audit; the user said no deletion)
D1 per-fold checkpoints (16.5 GB), D3 old ROS logs, D5/D6 simulation dataset variants, D7 simulation captures,
the 14 screen-recording videos.
Disk is at 99 % (≈ 33 GB free). Revisit only if a job needs space.
