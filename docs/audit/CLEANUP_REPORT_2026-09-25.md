# Clean-up report, 2026-09-25

**Phase 2 of** `docs/plans/REPO_ORGANIZATION_PLAN_2026-09-25.md` · **Agent:** repo-cleaner ·
**Input:** `docs/audit/REPO_AUDIT_2026-09-25.md` (anomalies A1–A24) · **Base commit:** `45f8cc4` ·
**Nothing was deleted, committed, or connected to the simulator. No tracked file was moved or edited, apart from `.gitignore`.**

## 1. What changed

| Change | Files | Output folder |
|---|---|---|
| New ignore rules, each explained by a comment | `.gitignore` (+52 lines; one comment added to the existing `.agents/` rule) | repo root |
| 3 untracked stray logs moved out of the root | `capture.log`, `cmd_vel.log`, `rviz.log` → `log/stray_root_logs/` | `log/stray_root_logs/` |
| This report | `docs/audit/CLEANUP_REPORT_2026-09-25.md` | `docs/audit/` |

A1 (the settings template reverting the clock fix) was already fixed in `45f8cc4`. Re-checked today:
`~/Documents/AirSim/settings.json` and `simulation/hercules/uav_husky/config/pilot_leader_follower.json` are identical as JSON. It was not redone.

### 1a. `.gitignore` rules added

| Rule | What it hides | Why |
|---|---|---|
| `experiments/*/Drone1/`, `experiments/*/Husky1/` | The raw streams of 35 capture folders: 1,032 `rgb/*.png`, plus `pose_world_frame.txt` and `imu.txt`. 1,129 files, 1.1 GB. | A4. `setup/install_hercules.sh` (`git add .`) would have staged them. Record files at the capture root stay visible. |
| `!experiments/20260920_{202904,205044,210552}_autonomous_avoid_capture/{Drone1,Husky1}/` | Nothing. These rules re-include the 3 LFS captures. | Keeps those 3 captures exactly as before (513 tracked stream files). |
| `experiments/*_survey/**/*.{png,npy,npz}`, `experiments/*_session/**/*.{png,npy,npz}` | `top_scene.png` (3.5 MB), `top_depth.npy`, `plan_map.png`, and 16 copies of `plan_grid.npz` (0.5 MB each). 24 files. | Large, regenerable binaries. Their `top_meta.json`, `search.json`, `routes.json`, `session.*` stay visible. |
| `experiments/*/unreal.log`, `experiments/*/editor.log` | `20260924_ue54_first_launch/unreal.log` (356 KB) and `20260924_ue54_fab_editor/editor.log` (836 KB) | Raw UE engine output. The rule only applies at depth 1, so it does not affect the tracked `start.log` or the tracked `aerial_demo/spawn_fix/editor.log`. |
| `/tmp_eval/`, `/tmp_fixture/`, `/tmp_train/` | Fixture-only outputs from 2026-09-16 (`metrics.json` has `domain: fixture`). 46 files. | A9. Kept on disk because AGENTS.md and the quarantine README cite `tmp_fixture/`. |
| `/scratch/` | `scratch/test.png`, an 82-byte, 32×32, all-black PNG | A9 |

Already ignored before this clean-up, so no change was needed: `.pytest_cache/`, `.agents/`, and the root `*.log` files.

### 1b. Verification

| Check | Before | After |
|---|---|---|
| `git status --short \| wc -l` | **110** at session start (111 when I took my snapshot, because parallel agents were adding files) | **35** right after the edit (40 a few minutes later, as the parallel agents kept adding files) |
| `git ls-files --others --exclude-standard \| wc -l` (untracked, not ignored) | 1,217 | 33 (39 later, because of the parallel agents) |
| `git ls-files -ci --exclude-standard` (tracked but ignored) | 339 | 339, identical list. **No tracked file became ignored.** |

- My rules removed 96 status entries (1,202 files, 1.1 GB). `git check-ignore -v` ties every one of them to a new rule.
- No record file was hidden. Spot-checks with `git check-ignore -v --no-index`:
  - **Not ignored:** `metadata.json`, `check.json`, `capture_stdout.txt`, `events.txt`, `*.md`, `routes.json`, `session.log`, `top_meta.json`, `start.log`, and new files inside the 3 LFS captures.
  - **Ignored:** `Drone1/rgb/*.png`, `plan_grid.npz`, `top_scene.png`, `unreal.log`.
- What remains untracked: the parallel agents' deliverables (`tools/`, 5 new `scripts/*.py`, `experiments/{INDEX,README}.md`, `results/**/README.md`, `results/INDEX.md`), plus the modified `.gitignore`, plus one modified tracked file (**N1** below).

### 1c. Stray logs moved (untracked; no process had them open)

Before moving the files I checked three things:
- `git ls-files --error-unmatch` confirmed each one is untracked.
- `/proc/*/fd`, `fuser` and `lsof` found no open handle.
- A grep of the repo, the desktop entries and the shell scripts found only one reference: `run_final_capture.sh` writes them to its working directory and recreates them on each run.

After the move, the sha256 and mtime of each file are unchanged.

| File | Size | mtime | Content |
|---|---|---|---|
| `log/stray_root_logs/capture.log` | 281 B | 2026-09-17 18:56 | `capture_recorder.py` output of the incident-day `run_final_capture.sh` run |
| `log/stray_root_logs/cmd_vel.log` | 144 KB | 2026-09-17 18:56 | `ros2 topic pub /cmd_vel` echo (x=1.0) |
| `log/stray_root_logs/rviz.log` | 294 KB | 2026-09-17 19:14 | `start_rviz.sh` output |

They are still ignored in their new place (by `log/` and `*.log`). The audit row in §3 still describes them at the root.

## 2. Found during clean-up (not in the audit)

| # | What | Risk | Recommended action | User? |
|---|---|---|---|---|
| **N1 (urgent)** | Something overwrote the tracked record `experiments/20260924_173730_ra01_test03_asphalt_to_gravel_capture/check.json` at 2026-09-25 21:19. The writer was the new, untracked `scripts/check_capture.py` (toolkit-builder, probably its test run). That script merges its output into an existing `check.json` and writes it back. Segment Mz values changed: asphalt 0.00039 → 0.000383, gravel 0.00249 → 0.002539, plus new keys. The committed `results/20260924_ra01_test/RESULTS.md:20-21` and `README.md` cite the old values. | Evidence and results disagree. A careless commit would replace the original record. | The original is intact at `HEAD`. Main session: review `git diff` on the file. Then either restore it with `git checkout -- <file>`, or keep the new values and document why they differ. Change `check_capture.py` so that it never overwrites a tracked `check.json` by default (e.g. write only with `--write`, or write `check_<stamp>.json`). I did not revert it, because that is outside my permissions. | **Yes** |
| N2 | The pre-existing whole-folder rules (`.gitignore` lines 55–62: `*_autonomous_avoid_capture/`, `*_human_teleop_capture/`, …) hide 53 older capture folders completely. That includes their **86 record files** (49 `metadata.json`, 35 `events.txt`, 1 `PROVENANCE_NOTE.md`, 1 `capture_settings.json`; 1.1 MB). So Phase 0 ("record files of all captures") did not cover them. | The history of the 2026-09-19/21 captures exists only on this disk. | Replace lines 55–62 with the new `Drone1/`/`Husky1/` stream rules, which already cover the heavy data. Then commit the 86 small files. This changes a deliberate earlier rule, so I left it alone. | **Yes** |
| N3 | The two UE 5.4 editor logs are now ignored. As a result, `experiments/20260924_ue54_fab_editor/` has no visible files at all. `results/20260924_ue54_verification/RESULTS.md:58` cites `20260924_ue54_first_launch/`, whose tracked `start.log` still shows. | Low | To keep a raw UE log as evidence, run `git add -f <file>`. | Optional |
| N4 | AGENTS.md asks for every fix to be logged in `docs/knowledge_base/`. My role only allows me to write this report. | — | Main session: add one line to KB `tooling.md` covering the stream-ignore rules and N1. | Main session |

## 3. Decision list: audit anomalies not resolved here

"Move to legacy" always means moving a **tracked** file, which I may not do. Grep for references first, and keep the desktop entry working.

| # | What it is | Risk | Recommended action | User? |
|---|---|---|---|---|
| **A1** | Fixed in `45f8cc4`: the template now equals the live settings (verified today). But four launchers still `cp` the template over `~/Documents/AirSim/settings.json` without asking. | If the live file is tuned again and the template is not updated, the revert returns silently. | Make the launchers refuse to copy when the files differ (`cmp -s`, with a message), instead of copying blindly. `start_hercules.sh` is the `Exec=` of `~/.local/share/applications/hercules_ue5.desktop`: update that entry if the script moves. | Yes (code edit) |
| **A2** | `scripts/run_uav_husky_simulation.sh` `clean`/`restart` (lines 64–69: `pkill -9 -f "UnrealEditor"`, `"ros2 launch"`, `rviz2`, …). `scripts/clean_all_hercules.sh` sends TERM then KILL to `UnrealEditor.*Blocks\.uproject`, which matches the 5.2 **and** 5.4 projects. | Kills any running editor with SIGKILL, and unsaved level work is lost. The user's Play session may be live. | Add a confirmation guard (`read -p "Kill N Unreal processes? [y/N]"`) and list the PIDs first. Mark them DANGEROUS in `scripts/README.md`. `tools/rae` must not wrap them (checked at 21:22: `tools/` does not call them; `tools/README.md` states "No `pkill -f` / `pgrep -f` anywhere"). | Yes |
| **A3** | Root `run_final_capture.sh`: `pkill -9 rviz2`, then `ros2 topic pub /cmd_vel` x=1.0 m/s, z=0.1, in the **default ROS domain** until the capture ends. It also recreates the 3 root logs. | Can drive a physical Jackal/Husky that shares the network, which violates AGENTS.md "Physical Robot Safety". | Move it to `scripts/legacy/` and put `exit 1` + "DO NOT RUN" as its first line. If it is ever needed again, force `ROS_LOCALHOST_ONLY=1` and a private `ROS_DOMAIN_ID`. Only 3 historical handoffs mention it. Same treatment for `run_capture.sh`, which calls the superseded `capture_recorder.py`. | **Yes** |
| **A4** | `setup/install_hercules.sh` lines 6–8: `git add .`, `git commit`, `git tag gazebo_freeze_v1` (the tag already exists). | After this clean-up it would no longer stage 1.1 GB, but it would still stage **every** untracked file, including other agents' half-finished work. | Remove lines 6–8, or guard them behind `--freeze`. Mark the script historical (the Gazebo freeze was done in 2026-09). Nothing references it. | Yes |
| **A5** | `setup/build_hercules.sh` runs HERCULES `setup.sh` and `build.sh`. A rebuild can drop the GFrameCounter kinematics guard carried in `simulation/hercules/patches/0001-hercules-local-simulator-fixes.patch`. | Silent simulator regression, so captures with wrong kinematics. | After `build.sh`, add `git -C ~/hercules_ws/HERCULES apply --check --reverse <patch> \|\| { echo "PATCH MISSING"; exit 1; }`. Add a warning to `setup/README.md`. | Yes |
| **A13** | `scripts/clean_start_hercules.sh`: (a) line 9 overwrites `settings.json` and line 13 takes the "backup" **afterwards**, so the backup is only the template; (b) **line 17 `rm -f settings.before.*` deletes older backups**; (c) lines 23–24 point at `scripts/create_player_start.py` and `scripts/monitor_spawn_agent.py`, which are now in `scripts/hercules_diagnostics/`. KB `simulator.md` cites it. | Loses the user's settings and deletes backups. The printed instructions fail. | Move to `scripts/legacy/`, or fix it: back up first, no `rm`, correct paths. I recommend legacy, because `unreal_launcher.sh` / `start_cesium_sim.py` replace it. | Yes |
| **A15** | `scripts/sync_to_jackal.sh` rsyncs the whole repo to `administrator@192.168.131.1`. It excludes only `.git/lfs`, `ros2_ws/{build,install,log}`, `rosbags/`, caches and UE assets. | Would copy `experiments/` (18 GB), `results/` (3.5 GB), `.venv-terrain/`, `models/`, `.git/` **and `_QUARANTINE_FABRICATED_DATA_20260917/` (656 MB, deliberately unpublished)** onto the robot, and could fill its disk. | Switch to an allowlist (`ros2_ws/src/`, `scripts/field/`, `config/field/`), always `rsync -n` first, and exclude `_QUARANTINE_*` explicitly. Field use needs separate approval anyway. | **Yes** |
| **A16** | `scripts/test_husky_physics.py` and `scripts/run_cesium_cold_test.py` write into `docs/status/logs/`: 8 tracked files (5.1 MB) plus an ignored `husky_chaos_physics_test.log`. `run_cesium_cold_test.py` needs `/tmp/cesium_deregister.py`, which is missing. | Test output mixed into docs. One script cannot run. | Leave the existing files (they are cited). Before any rerun, change the output to `experiments/`. Mark `run_cesium_cold_test.py` broken in `scripts/README.md`. | Low; optional |
| **A11** | `log/` at the repo root is a colcon log directory (colcon was run from the root). It has three tracked entries: `COLCON_IGNORE` and the symlinks `latest` → `latest_test-result` and `latest_version-check` → `version-check_2026-08-24_14-57-14`. Both targets are ignored, so the symlinks dangle in a clone. `log/stray_root_logs/` is now here too. | Clutter; broken links in a clone. | `git rm --cached log/latest log/latest_version-check` (the files stay on disk). Keep `COLCON_IGNORE`. From now on run colcon only from `ros2_ws/`. | Yes (changes the tracked set) |
| **A12** | Root `run_uav_husky_simulation.sh` is a tracked symlink with an **absolute** target, `/home/holetown/resource_aware_exploration/scripts/run_uav_husky_simulation.sh`. It is a second entry point to an A1/A2 hazard script, and 5 docs mention it (guides, KB, archive). | Breaks in any other checkout. It makes a hazard script look like a main entry point. | Remove it from the root together with the legacy move of A2. If it is kept, make it relative (`scripts/run_uav_husky_simulation.sh`). | Yes |
| **A8** | `features/` holds only `.gitkeep` (2026-09-03). Nothing reads or writes it. | None | Keep: it is harmless and docs-writer may add a README. Alternatively, remove `.gitkeep` in a commit. | Optional |
| **A14** | `ml/requirements-terrain.txt` lists numpy 1.21.5, Pillow **9.0.1**, torch 2.10.0, torchvision 0.25.0, pytest 6.2.5. The real `.venv-terrain` (probed today) has Pillow **12.3.0** and torch 2.10.0+cu128, and **transformers 5.17.0 is missing from the file** (DINOv3 needs it). | The environment cannot be rebuilt from the file (AGENTS.md rule 9). | Update the file to the probed versions and add `transformers==5.17.0`. Add a note that numpy/scipy/matplotlib come from apt (`include-system-site-packages = true`). Do not change the venv. | Yes (small doc edit) |
| **A19** | Tracked code under `experiments/`: `wp5_evaluation/` (12 `.py`, a package with tests that Graphify indexes), `20260902T185229Z_j100_warehouse_p1b_r02/` (11), `..._r01/` (3), `20260914_field_desktop_validation`, `20260914_jackal_sensor_diagnosis`, `aerial_demo/spawn_fix`. | Code outside the code folders. `wp5_evaluation` shows up as a Graphify "god node". | Keep it in place (it is evidence, and the tests reference it). `experiments/README.md` describes it (docs-writer). Optionally add `experiments/wp5_evaluation/` to `.graphifyignore` so the code map shows current code only. | Optional |
| **A21** | Four overlapping "start here" docs: root `README.md`, `docs/README.md`, `docs/reference/REPOSITORY_MAP.md`, `docs/reference/CODEBASE_KNOWLEDGE.md`. They are stale (DINOv2/v3 "planned") and do not mention `CODEBASE_MAP.md` or `knowledge_base/`. | New readers follow stale maps. | Phase 4: rewrite the root and `docs/README.md` to point to `docs/CODEBASE_MAP.md`. Give the two `reference/` maps a "Historical, see CODEBASE_MAP.md" banner, or move them to `docs/archive/`. | Main session / user |

### Other anomalies: status only

| # | Status |
|---|---|
| A6, A7 | Documentation gaps (scripts missing from the map, interpreter column). Left to docs-writer and Phase 4. |
| A9 | Resolved: `tmp_*` and `scratch/` are ignored and kept on disk. The only open point is `scratch/test.png` (an all-black 32×32 test image). The user may delete it; I did not. |
| A10 | `.agents/` was already ignored; I added a comment. Open decision: whether to archive it next to `experiments/wp5_evaluation/`. |
| A17 | Aborted captures kept as evidence. `20260923_190044_..._landscape_test_00_east_xm15_capture` had only `Drone1/` (60 files, 47 MB, no record files), so it no longer appears in `git status`. It stays on disk and is listed in `experiments/INDEX.md`. |
| A18 | `rosbags/20260902T185229Z_j100_warehouse_p1b_r02/` has no `metadata.yaml`. Only the user can decide to run `ros2 bag reindex`. Do not hand-write the file. |
| A20 | dinov2/dinov3 tests have the same basenames. Run each folder separately; ask the user before adding `__init__.py`. |
| A22 | `_QUARANTINE_FABRICATED_DATA_20260917/` was not touched. **Never move or delete.** |
| A23 | Tracked `pilot_leader_follower.json.camera3-original-...bak`: keep it as history. |
| A24 | Leftover `.gitkeep` files in non-empty folders are harmless. Removing them is optional. |

## 4. Not verified

- The parallel agents kept writing while I measured, so the "after" counts are a snapshot. The claim that my rules hid only the 1,202 listed files was checked file by file with `git check-ignore -v`.
- I did not investigate why N1's Mz values differ (a different method or a different input). I only established that the values changed and which files cite the old ones.
- I did not open the 1,032 PNGs in the hidden streams. I checked names, paths and total size only.
