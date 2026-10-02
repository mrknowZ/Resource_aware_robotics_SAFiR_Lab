# Handoff — 2026-10-02 (≈ 06:00 UTC)

Current state for the next session. **Overwrite this file at the end of every session, don't append** (rule in
`AGENTS.md`); git keeps the history, and older dated handoffs are in `docs/handoffs/`.

## Verified (with evidence)
- **Second-location replication** (`results/20261002_second_location/RESULTS.md`, user request "test at different
  locations"): Location C ≈ 140 m SE of Region A, 3° tilt, bumpier. **R1** map ranking 9/9 and beats the constant 9/9
  (weaker than Region A: ranking transfers, calibration does not). **R2** planned path −92 % measured vibration vs
  straight (Region A −95 %), 3 + 3 drives, all gates PASS. **R3** Region A's "top speed ≈ 0.88 m/s, throttle hardly
  matters" does NOT replicate (slope-dependent; 0.02 from rest does not move) — knowledge base corrected.
- **Start script for Rural Australia:** `scripts/run_australia_simulation.sh` (`all`, `drivecheck`, `check`, `stop`, …),
  verified live (commit 0e060c5). Never changes `settings.json`. `rae sim australia`, `rae rviz` (f65693a, 4d67ac3).
- **Fixed today (each verified live):** survey stopped short of far points; `Rig.place` failed 140 m away; drone
  settled 1 m off station so captures refused to start; lane ends hard-coded; planner fence rule; low-speed speed gate;
  RViz stop left orphans; hung simulator after closing its window (knowledge base `simulator.md`, `capture.md`, `tooling.md`).
- Live check before the last commit: drone follows, `drivecheck` Husky drove 3.17 m; tests `scripts/tests` 49,
  `ml/costmap` + `ml/aerial_features/tests` 45 pass. Graphify current.

## Changed (commits today, not pushed)
- f65693a, 4d67ac3 (rae sim australia / rviz, gate fix, calibration), 0e060c5 (run_australia_simulation.sh),
  cafdad4 (second location + 4 fixes), and this handoff's commit.

## Running or left open
- Simulator RA01 running (`experiments/20261002_005123_sim_start/`), Track C spawned (TT_* objects); drone follower
  running (`log/drone_follow_20261002_015149.log`). Stop all: `scripts/run_australia_simulation.sh stop`.
- Captures `experiments/20261002_*` and datasets `datasets/20261002_second_location_trackC_wingates{,_clean}` not in git.

## Open blockers / decisions for the user
1. **Step 3 speed design** (unanswered): fixed-throttle levels instead of PI targets (recommended), now also knowing
   that speed depends on slope and that very low throttle cannot start from rest.
2. Release tag `field-outdoor-s1-20260926` attachments; real-energy check (`gh auth login`); session-2 Jackal items.
3. Disk ≈ 120 GB free.

## Next gate
- A third location (in progress if this handoff is the latest commit), then the session report to the user:
  results, problems, solutions.
