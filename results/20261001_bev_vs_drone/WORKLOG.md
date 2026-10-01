# Work log — drone-tool fix, then the BEV (ground camera) branch (simulation)

Step-by-step record (user request 2026-09-30: record every step). Times UTC. Newest at the bottom.

**Goal:** (1) make `rae drone up` and `Rig.place` work on RuralAustralia_Example_01 without manual workarounds;
(2) build the paper's ground-camera branch (BEV from the Husky front camera) and compare it with the drone view on the
same patches. **Start:** commit 1e763d4. User approved: "Ok done start working" (2026-10-01).

### Step 1 — the two drone-tool problems (from `results/20260930_costmap_drive_test/WORKLOG.md` steps 11 and 14)
- `Rig.ensure_airborne` (used by `rae drone up` and `Rig.place`) cannot lift the landed drone: after its teleport fallback
  the drone free-falls with idle motors. `tt_probe.lift` works: climb command first (not waited on), then teleport, then
  hover at once.
- `Rig.place` at heading 90° fails: the drone settles 2.71 m short of its station and `place` needs it within 1.5 m.

### Step 2 — fix in `scripts/run_route_session.py` and live test (2026-10-01; simulator `experiments/20261001_001235_sim_start/`)
- `Rig.ensure_airborne`: tries the climb-first lift (tt_probe method) before the old attempts; claims API control
  only if needed. **Test:** `rae drone up --agl 20` from the landed state → "drone airborne (20.0 m AGL): climb command,
  then teleport, then hover", READY 19.9 m above the Husky, tilt 1.4°. (Before: failed 3/3, incl. after a restart.)
- `Rig.place`: if the drone is not within 1.5 m of its station, the move is re-sent every 8 s. **Test:** re-sending at
  the same heading (90°) did not help (2.7 m short twice); re-sending with yaw 0 did. Final rule: re-send with yaw 0.
  Placements: heading 90° ok ×3 (one from 28 m away: stalled 5.1 m short, fixed by one re-send), heading 0° ok ×2
  (one stalled 2.0 m short, fixed by one re-send). So the stall is not only a yaw effect; the re-sent move fixes it.
