# Progress — POSITIVE_CONTROL_PROGRAM_2026-09-26

Status: RUNNING

(RUNNING = the auto-resume job continues the first unfinished workstream step; PAUSED / WAITING_FOR_USER / DONE =
it does nothing.)

## Workstreams
- [ ] S1 spawn feasibility (H1): assets listed, one object spawned, visible at 20 m, drive-over response
- [ ] S2 track built + calibrated (H2, H3): `scripts/build_test_track.py`, layout.json, per-strip vibration and images
- [ ] S3 captures: ≥ 12 valid runs across the strips
- [x] P1 pipeline script + dry run — `scripts/positive_control_pipeline.py`, 16 new tests; dry run reproduced the documented round-2 oracle null (d RMSE +0.00146, CI [-0.017,+0.040]); DINOv3 needs a network fetch (untested offline)
- [x] R1 real-data readiness checklist — `docs/plans/REAL_DATA_READINESS_CHECKLIST.md` (3c52eb1; reviewed, 3 errors corrected)
- [ ] E1 dataset + surface labels
- [ ] E2 oracle (H4)
- [ ] E3 models + bootstrap (H5) → RESULTS.md
- [ ] main: knowledge base, commits, summary for the user

## Agents running (updated by main)
- S sim-engineer (Opus 5.5) — 1st agent cut off by the usage limit (~06:10) after the site survey; **resumed 06:30** (2nd agent); status file: results/20260926_test_track/STATUS.md
- P pipeline-builder (Sonnet 5) — DONE
- R real-data checklist (Haiku 4.5) — DONE

## Log
- 2026-09-26: programme written; previous plan superseded (premise failed). Simulator running: UE 5.4 standalone,
  RA01 with the new PlayerStart; Husky resting at the origin on the asphalt.
- 2026-09-26 ~06:10: usage limit stopped agent S after its site survey (experiments/20260926_tt_survey/: Region A clean
  block ~16 x 33 m at E -4..12, N 11..44). It had found that standalone UE 5.4 also crashes in Vulkan ray tracing
  after ~20 min and relaunched with -noraytracing (stable 3 h 46 min); rae sim start now adds it (a869a68).
- 2026-09-26 06:30: auto-resume -> S re-spawned (Opus 5.5) with a time-boxed site choice, then H1 spawn test.
