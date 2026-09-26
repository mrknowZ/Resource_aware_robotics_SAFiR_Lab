# log/ — stray colcon log folder (not project output)

This is **not** a folder for project results. It is the log directory that `colcon` creates in whatever
folder it is run from; `colcon` was run from the repository root instead of `ros2_ws/` (audit A11). Build
and test logs of the ROS 2 workspace belong in `ros2_ws/log/`.

## Contents

| Path | What it is | In git? |
|---|---|---|
| `version-check_2026-08-24_*` (3) | `colcon version-check` runs, 2026-08-24 | ignored |
| `test-result_2026-09-21_*` (4) | `colcon test-result` runs, 2026-09-21 | ignored |
| `latest`, `latest_version-check` | Symlinks to the newest run (`latest` → `latest_test-result` → `test-result_2026-09-21_15-16-14`) | **tracked**, but their targets are ignored, so they **dangle in a fresh clone** (A11) |
| `latest_test-result` | Symlink | ignored |
| `COLCON_IGNORE` | Stops colcon from treating this folder as a package | tracked |
| `stray_root_logs/` | `capture.log`, `cmd_vel.log`, `rviz.log`: output of the legacy `run_final_capture.sh` run on 2026-09-17 18:44–19:14 (the fabrication-incident day). `cmd_vel.log` shows `/cmd_vel` Twists at x = 1.0 being published (audit A3). Moved here from the repository root by the repo-cleaner on 2026-09-25. Kept as evidence. | ignored |

The whole folder is ignored by `.gitignore` (`log/`), except the three files committed earlier. This README
is therefore ignored too unless it is added with `git add -f`.

`scripts/hercules_diagnostics/monitor_spawn_agent.py` would write `log/hercules_spawn_monitor.json`; that file
does not exist.

## What to do

- Run colcon only from `ros2_ws/`.
- Untracking the two dangling symlinks (`git rm --cached log/latest log/latest_version-check`, files stay on
  disk) is proposed in `docs/audit/CLEANUP_REPORT_2026-09-25.md`; it is the user's decision.
- Do not delete `stray_root_logs/`: it is evidence of the 2026-09-17 run (see `AGENTS.md`, "Research Integrity").

## Related

[`ros2_ws/README.md`](../ros2_ws/README.md) · [`docs/audit/REPO_AUDIT_2026-09-25.md`](../docs/audit/REPO_AUDIT_2026-09-25.md) (A3, A11)
