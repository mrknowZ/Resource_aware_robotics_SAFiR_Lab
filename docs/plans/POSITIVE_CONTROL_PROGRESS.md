# Progress — POSITIVE_CONTROL_PROGRAM_2026-09-26

Status: DONE

(RUNNING = the auto-resume job continues the first unfinished workstream step; PAUSED / WAITING_FOR_USER / DONE =
it does nothing.)

## Workstreams
- [x] S1 H1 PASS — spawned SM_Rock_S_01 felt (acc-z std 4.5-4.7x, roll 12.8x); scatter meshes have no collision; rocks must sit on the landscape COLLISION surface (5-9 cm above rendered ground)
- [x] S2 H2+H3 PASS — track seed 0: S1 fine gravel N15-23, S2 smooth N25-33, S3 coarse rock N35-43 (E2-14, 2112 objects); median Mz smooth 0.015 / fine 0.73 / coarse 1.85; strips visually separable at 20 m (Cohen d 2.65-3.24)
- [x] S3 14 valid runs (tt_run01-14, 31 m, 7 N + 7 S, 20 m AGL, all gates pass); per-strip Mz independently re-verified by main session
- [x] P1 pipeline script + dry run — `scripts/positive_control_pipeline.py`, 16 new tests; dry run reproduced the documented round-2 oracle null (d RMSE +0.00146, CI [-0.017,+0.040]); DINOv3 needs a network fetch (untested offline)
- [x] R1 real-data readiness checklist — `docs/plans/REAL_DATA_READINESS_CHECKLIST.md` (3c52eb1; reviewed, 3 errors corrected)
- [x] S4 held-out track (seed 1, permuted: coarse N15-23, fine N25-33, smooth N35-43): 8 valid runs + 1 INVALID (stuck in coarse); per-strip Mz fine 0.39-1.04, smooth 0.003-0.008, coarse 1.14-2.22 (seed-0 track NOT restored; example frames not done — not needed for evaluation)
- [x] E1 datasets: primary B_clean (237 samples, 14 runs; label-blind widened gates; Husky-in-patch samples removed); registration median 0.37 m
- [x] E2 H4 PASS — oracle d_RMSE -0.253 [-0.324,-0.191] (all variants pass; held-out track -0.205)
- [x] E3 H5 PASS — LORO d_RMSE: ResNet18 -0.355 [-0.429,-0.290], DINOv2 -0.339 [-0.408,-0.274], DINOv3 -0.314 [-0.379,-0.251], colour ridge -0.123 (constant RMSE 0.580); no robust backbone ranking (DINOv3 under-trained by the fixed protocol; linear probe equalises)
- [x] E4 H6 PASS for image models — transfer d_RMSE: ResNet18 -0.161 [-0.239,-0.059], DINOv2 -0.187 [-0.269,-0.079], DINOv3 -0.199 [-0.278,-0.102]; colour ridge +0.057 (fails); position-only +0.431 (fails as designed)
- [x] main: knowledge base, commits, status doc (docs/status/PROJECT_STATUS_2026-09-26.md), summary for the user

## Agents running (updated by main)
- S sim-engineer (Opus 5.5) — DONE (2nd agent, 06:30-07:50)
- S4 held-out track (Sonnet 5) — captures DONE; cut off by the usage limit (~10:10) before its write-up
- E evaluator (Opus 5.5) — DONE (results/20260926_positive_control_eval/RESULTS.md; numbers re-checked against bootstrap files by main)
- P pipeline-builder (Sonnet 5) — DONE
- R real-data checklist (Haiku 4.5) — DONE

## Log
- 2026-09-26: programme written; previous plan superseded (premise failed). Simulator running: UE 5.4 standalone,
  RA01 with the new PlayerStart; Husky resting at the origin on the asphalt.
- 2026-09-26 ~06:10: usage limit stopped agent S after its site survey (experiments/20260926_tt_survey/: Region A clean
  block ~16 x 33 m at E -4..12, N 11..44). It had found that standalone UE 5.4 also crashes in Vulkan ray tracing
  after ~20 min and relaunched with -noraytracing (stable 3 h 46 min); rae sim start now adds it (a869a68).
- 2026-09-26 06:30: auto-resume -> S re-spawned (Opus 5.5) with a time-boxed site choice, then H1 spawn test.
- 2026-09-26 ~10:10: usage limit stopped S4 (after 8 valid held-out runs) and E (after E1).
  E1 findings: default dataset gates reject rock-induced wobble (only 6 coarse samples) -> label-blind widened
  gates (dataset B, 249 samples); registration error follows drone tilt (median 0.37 m, p95 2.42 m); 12 samples
  had the Husky inside the patch edge, all on rough strips (shortcut) -> removed label-blind; northbound routes
  start 1.5 m before strip S1 (route-design issue).
- 2026-09-26 11:25: E resumed (Opus 5.5) for E2-E4; GPU free (captures finished).
- 2026-09-26 ~11:40: user asked for GPU training. Training was already on the GPU (cuda), but the idle simulator took 80-95 % of it; simulator stopped (`rae sim stop`) — no step left needs it (tracks are rebuildable: `scripts/build_test_track.py --seed 0` / `--seed 1 --order coarse_rock,fine_gravel,smooth`).
- 2026-09-26 ~13:00: programme DONE; auto-resume job cancelled.
