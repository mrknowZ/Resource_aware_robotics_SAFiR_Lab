# Progress — POSITIVE_CONTROL_PROGRAM_2026-09-26

Status: RUNNING

(RUNNING = the auto-resume job continues the first unfinished workstream step; PAUSED / WAITING_FOR_USER / DONE =
it does nothing.)

## Workstreams
- [x] S1 H1 PASS — spawned SM_Rock_S_01 felt (acc-z std 4.5-4.7x, roll 12.8x); scatter meshes have no collision; rocks must sit on the landscape COLLISION surface (5-9 cm above rendered ground)
- [x] S2 H2+H3 PASS — track seed 0: S1 fine gravel N15-23, S2 smooth N25-33, S3 coarse rock N35-43 (E2-14, 2112 objects); median Mz smooth 0.015 / fine 0.73 / coarse 1.85; strips visually separable at 20 m (Cohen d 2.65-3.24)
- [x] S3 14 valid runs (tt_run01-14, 31 m, 7 N + 7 S, 20 m AGL, all gates pass); per-strip Mz independently re-verified by main session
- [x] P1 pipeline script + dry run — `scripts/positive_control_pipeline.py`, 16 new tests; dry run reproduced the documented round-2 oracle null (d RMSE +0.00146, CI [-0.017,+0.040]); DINOv3 needs a network fetch (untested offline)
- [x] R1 real-data readiness checklist — `docs/plans/REAL_DATA_READINESS_CHECKLIST.md` (3c52eb1; reviewed, 3 errors corrected)
- [ ] S4 held-out track: seed 1, permuted strip order (coarse N15-23, fine N25-33, smooth N35-43), >= 8 runs
- [ ] E1 dataset + surface labels
- [ ] E2 oracle (H4)
- [ ] E3 models + bootstrap (H5) → RESULTS.md
- [ ] E4 transfer: train seed-0 track, test held-out seed-1 track (H6)
- [ ] main: knowledge base, commits, summary for the user

## Agents running (updated by main)
- S sim-engineer (Opus 5.5) — DONE (2nd agent, 06:30-07:50)
- S4 held-out track (Sonnet 5, sim-operator) — started ~08:00; status: results/20260926_test_track_heldout/STATUS.md
- E evaluator (Opus 5.5) — started ~08:00; status: results/20260926_positive_control_eval/STATUS.md; rule: no GPU training while S4 captures (IMU rate depends on sim frame rate)
- P pipeline-builder (Sonnet 5) — DONE
- R real-data checklist (Haiku 4.5) — DONE

## Log
- 2026-09-26: programme written; previous plan superseded (premise failed). Simulator running: UE 5.4 standalone,
  RA01 with the new PlayerStart; Husky resting at the origin on the asphalt.
- 2026-09-26 ~06:10: usage limit stopped agent S after its site survey (experiments/20260926_tt_survey/: Region A clean
  block ~16 x 33 m at E -4..12, N 11..44). It had found that standalone UE 5.4 also crashes in Vulkan ray tracing
  after ~20 min and relaunched with -noraytracing (stable 3 h 46 min); rae sim start now adds it (a869a68).
- 2026-09-26 06:30: auto-resume -> S re-spawned (Opus 5.5) with a time-boxed site choice, then H1 spawn test.
