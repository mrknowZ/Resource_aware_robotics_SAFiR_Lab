# Handoff — 2026-10-09 (UTC)

## Verified this session
- **First REAL drone-patch training (Jackal session 3, 2026-10-07 recording).** 768 drone patches matched to the
  measured robot readings, 29 spatial blocks, 5 folds, with a preregistered protocol.
  - Mz: every model beats the constant (ResNet18 −0.063 [−0.086, −0.038]) but not the surface oracle.
  - Mω: ResNet18 beats both the constant and the oracle (−0.0071 [−0.0112, −0.0026]). The result holds without
    transition patches.
  - No DINO advantage.
  - Evidence: `results/20261008_jackal_s3_drone_patches/RESULTS.md`, `train_*/GATE_REPORT.md`.
- **DJI telemetry.** Decoded per frame from the MP4. The file clock is 399 s off the robot clock. The clock was aligned
  from the robot's turns: r 0.49 at the peak vs ≤ 0.12 elsewhere, no drift (`experiments/20261007_jackal_outdoor_s3/drone/`).
- **Oblique −70° frames.** These needed rectification: the patch check error went from 0.64 m to 0.11 m. A person
  screen was added. Details in the knowledge base (`data_pipeline.md`, 2026-10-08).

## Changed (commits, not pushed)
- 04d48db: plan. 2719bfb and 8698c2d: field branches merged.
- bb9751b: pipeline and dataset build.
- This session's final commit: results and this handoff.
- `docs/reports/WEEKLY_RECORD_week09…` still has uncommitted edits from earlier plus one line from 2026-10-08.
- Untracked `scripts/field/{drone_lane,drone_fixture,process_drone_video}.py` and `tests/test_drone_lane.py` date
  from 2026-10-06. They were not written this session and are left untouched.

## Running / left open
- No training or capture is running. The drone follower (PID 670773) may still be running.
- The video is hard-linked at `experiments/…/drone/DJI_…_0016_D.MP4`; it is git-ignored. The disk has about 16 GB free.

## Open blockers and next gate
1. The surfaces were eyeballed by Claude; the operator should confirm `surfaces_r1.json`.
2. Only M1 and M2 have video. The user said more drone videos are coming; run the same scripts on them.
3. One day, one area and one speed. The next gate is a new-site or new-day test with the same frozen protocol.
