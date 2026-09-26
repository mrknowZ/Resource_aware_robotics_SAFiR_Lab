# Progress — SIM_VALIDATION_PLAN_2026-09-26

Status: WAITING_FOR_USER

(Status values: RUNNING = auto-resume continues from the first unchecked step; PAUSED / WAITING_FOR_USER / DONE =
auto-resume does nothing.)

## Steps
- [x] A0 simulator launched (standalone, RuralAustralia_Example_01), vehicles resting — after adding a PlayerStart (see log)
- [ ] A1 reverse run
- [ ] A2 forward repeat
- [ ] A3 reverse repeat
- [ ] A4 forward repeat
- [ ] A5 repeatability analysis → Gate A decision
- [ ] B1 surveys + red-dirt routes
- [ ] B2 extra-surface runs → Gate B table
- [ ] C1 dataset
- [ ] C2 surface-type oracle
- [ ] C3 model evaluation + bootstrap → RESULTS.md

## Log
- 2026-09-26: plan written; auto-resume job scheduled (hourly, session-only).
- 2026-09-26 02:06: first standalone launch failed — no PlayerStart, so the vehicles spawned at the world origin,
  ~3.5 m INSIDE the terrain, and fell forever (the user saw the UGV "driving at the bottom").
- 2026-09-26 02:17: PlayerStart added at world NED (-133.96, -118.16), 1.5 m above the asphalt, 7.5-8 m SE of the
  road's colour boundary, facing -47.9 deg (same layout as the original RA01 run); relaunch OK, Husky resting.
- 2026-09-26: **premise problem found — plan paused (WAITING_FOR_USER).** From the drone's 20 m capture height both
  road sections look like dark asphalt; the "pale gravel" look exists only from >= ~50 m (far-distance rendering).
  The 3.8x vibration difference is real, but the images barely differ, so this is not the clear visual+physical
  positive control the plan assumed. User decision needed (options in the chat / knowledge base).
