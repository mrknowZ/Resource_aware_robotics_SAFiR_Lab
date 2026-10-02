# Handoff — 2026-10-02 (≈ 06:40 UTC)

Current state for the next session. **Overwrite this file at the end of every session, don't append** (rule in
`AGENTS.md`); git keeps the history, and older dated handoffs are in `docs/handoffs/`.

## Verified (with evidence)
- **Results replicated at two new locations** (user: "test on different locations"), simulation only:

  | | Region A | Location C | Location D |
  |---|---|---|---|
  | ground tilt / bumps | 0.9° / 0.15 m | 3.0° / 0.35 m | 0.6° / 0.01 m |
  | R1 map order / beats constant (9 checkpoints) | 9/9, 9/9 | 9/9, 9/9 | 9/9, 9/9 |
  | R2 planned vs straight Mz × m | −95 % | −92 % | −87 % (one drone-tilt gate 10.03° > 10.0°) |

  `results/20261002_second_location/RESULTS.md`, `results/20261002_third_location/RESULTS.md`. Ranking transfers,
  calibration does not (rock under-predicted at new sites); no backbone consistently best.
- **Did NOT replicate:** Region A's "top speed ≈ 0.88 m/s, throttle hardly matters" (slope-dependent; throttle 0.02
  from rest does not move). Knowledge base and Step 3 WORKLOG corrected.
- **Start script:** `scripts/run_australia_simulation.sh` (all / check / drivecheck / stop), verified live.
- **Fixed and verified today:** survey short of far points; `Rig.place` 140–210 m; drone-station settle (0 retries in
  14 captures after vs 5/14 before); lane ends + E/W lanes; planner no-go lines; low-speed gate; RViz stop orphans;
  hung simulator after window close. Knowledge base `simulator.md`, `capture.md`, `tooling.md`.
- Last live check (06:36 UTC): drone follows, `drivecheck` Husky 3.17 m, PASS. Tests 49 + 45 pass. Graphify current.

## Changed (commits today, not pushed)
f65693a, 4d67ac3, 0e060c5, cafdad4, 91fc658, and this commit (third location + handoff).

## Running or left open
- Simulator RA01 running (`experiments/20261002_005123_sim_start/`), Track D spawned; drone follower PID 3743004
  (`log/drone_follow_20261002_023544.log`). Stop all: `scripts/run_australia_simulation.sh stop`.
- Not in git (large data): captures `experiments/20261002_*`, datasets `datasets/20261002_*_track{C,D}_wingates*`.

## Open blockers / decisions for the user
1. **Step 3 speed design** (still unanswered): fixed-throttle levels (recommended), knowing speed depends on slope and
   very low throttle cannot start from rest.
2. Push to GitHub when the user asks (6 local commits).
3. Release-tag attachments; real-energy check (`gh auth login`); session-2 Jackal items; disk ≈ 120 GB free.

## Next gate
- User decision on (1); then the remaining Step 3 outcome drives — at more than one location (user rule).
