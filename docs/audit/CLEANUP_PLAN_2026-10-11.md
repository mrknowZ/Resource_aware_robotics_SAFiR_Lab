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

## Approved by the user ("yes to all", 2026-10-11) and done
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

## Outcome (2026-10-11)
- [x] C1 `scratch/`, `tmp_eval/`, `tmp_train/` moved to `archive/` (README tracked, contents ignored).
- [x] C2 `datasets/INDEX.md`: 193 datasets (96 in use, 17 superseded, 6 INVALID, 73 not cited, 1 raw). Generated
  by `scripts/index_records.py` (`rae index`), now extended with a datasets index.
- [x] C3 `experiments/INDEX.md` (642) and `results/INDEX.md` (107) regenerated.
- [x] C4 README in the 13 `results/20261011_*` folders that had none.
- [x] C5 `git gc`: 8 544 loose objects packed (loose size 3.58 GiB → 2 MiB), `git fsck` clean, about 1 GB freed.
  NOT removed: 1.61 GiB of temporary files from interrupted git operations (`.git/objects/**/tmp_*`); `git gc` does
  not touch them, and deleting them by hand needs the user's yes.
