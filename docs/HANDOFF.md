# HANDOFF — 2026-10-13 (project direction change)

## Verified / evidence
- The active project is resource-aware off-road exploration again. User request in conversation; recorded as
  decision D-017 in `docs/status/DECISIONS.md`.
- Scope: `docs/plans/RESEARCH_SCOPE.md`. Work packages R0–R7 and the staged baselines B0–B4:
  `docs/plans/PROJECT_PLAN.md`. Status per milestone: `docs/plans/PHASES.md`.
- The supervisor's input/output list (`docs/field/PAPER_INPUTS_OUTPUTS.md`) is the per-frontier predictor in the
  utility U(f). The paper/DINO work is the aerial-prior component (R0), with its limits stated.
- Frontier detection, the resource monitor and degraded modes have no code yet. Checked with
  `grep -ril frontier ml scripts ros2_ws tools` and a search for `psutil` (no hits).
- The earlier handoff of today is kept at `docs/handoffs/HANDOFF_2026-10-13_cleanup.md`.

## Changed
- Rewritten: `README.md`, `AGENTS.md` (title, Project, Active Goal, Current Priority, ROS packages),
  `docs/plans/RESEARCH_SCOPE.md`, `PROJECT_PLAN.md`, `PHASES.md`.
- Pointers added: `docs/README.md`, `docs/plans/README.md`, `docs/status/CURRENT_STATUS.md`,
  `docs/CODEBASE_MAP.md`, `docs/SAFIR_MASTER_EXECUTION_PLAN.md` (§1, §18), `docs/reference/ARCHITECTURE.md`,
  `docs/PROJECT_BRIEF.md`, `docs/PROJECT_BRIEFING.md` and the week-9 record.
- Previous paper-scope versions: git commit `c4a692e0`. Dated plans and results were not edited (historical).

- UE 5.2 engine and installer zip deleted (user's choice); free disk 17 GB → 93 GB. `~/hercules_ws/HERCULES` kept
  (HERCULES54 is its worktree; its ros2/PythonClient are used). `rae`, `unreal_launcher.sh` and
  `start_cesium_sim.py` now use only UE 5.4. Record: `docs/knowledge_base/tooling.md`.

## Running / open / blockers
- Nothing running. No simulator, recording or training was started.
- **End date unclear:** `docs/plans/CLOSING_WORKPLAN_2026-10-11.md` says 23 Oct, and D-013 says 2 Nov. The user
  must confirm, because it decides how far R6/R7 can go.
- Still open from R0: D435 mount measurement (human), absolute battery energy (PARTIAL), and independent-site data.

## Next gate
R1 (resource monitor: CPU/GPU/RAM/temperature/battery log, ROS-free core) and R2 (map and one discovered-area
definition in HERCULES). Then R3 (frontier detection and the B1 explorer).
