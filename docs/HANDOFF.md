# Handoff — 2026-10-06 (02:25 UTC) — session may stop (credit limit, resets ≈ 17 min)

Previous handoff: `docs/handoffs/HANDOFF_2026-10-04.md`. Branch for simulation work: **main** (local main has 6
commits not pushed). Field/report work lives on `field/jackal-s1-s2-labels-20261004`; it is pushed, contains all of
main up to baf0862, and holds the Week-8 decks v1 to v3.

## Verified (with evidence)
- **Blur investigation H8(d) finished.** The runs ended 2026-10-04 08:35 UTC; the report was regenerated today.
  With run-grouped folds the blur effect is −0.010 / +0.003 / +0.017 (G1 / G2 / G3). So E3's "blur helps" came from
  the protocol-P same-run neighbour leak. Without the leak the drone ResNet18 only matches a surface oracle
  (within-surface ρ ≈ 0). Evidence: `results/20261003_blur_investigation/WORKLOG.md` Steps 9 to 10,
  `gpu/H8d_REPORT.md`; commit 3c55194; knowledge base `evaluation.md`.
- **Caution for decks:** v2 slide 16 ("same site: ResNet18 lowest error") uses protocol-P numbers, which this leak
  inflates. The v3 deck uses map / drive results instead.

## Running now
- Simulator ON (RA01). Drone follower ON. No capture running. GPU_HOLD present (remove it before GPU training).
- **Power validation, first pass: all 3 sessions driven (29 + 20 + 6 captures, videos in
  `experiments/20261006_power_validation_videos/`), but every capture fails the pre-registered data gate (power log
  16.5/s < 20/s, gaps 0.3 s > 0.25 s), so all tests are INCONCLUSIVE.** Details:
  `results/20261003_power_model/WORKLOG.md` (08:20 UTC entry), `validation_results/prelim_s1_s2/`.
- Fix in progress: log the energy counters at a steady >= 20 Hz independent of the control loop, then re-run all
  sessions (session1_bare.sh, session2_track.sh D, session2_T7 is now inside session2_track.sh, C, session_slopeB.sh)
  with `tools/record_sim_screen.sh`. Do not lower the gate.

## Next steps (in order, user asked: finish simulation work: power, planner, training)
1. **Power validation** (`results/20261003_power_model/VALIDATION_PLAN.md`, ≈ 2 h, pre-registered; plugin a1c0b145
   deployed). First the T7 frame-rate test (counter ≈ 582 W vs sampled ≈ 145 W on pv_governor02). Then session 1 bare
   (`validation/session1_bare.sh`, dry run first, `--go` to drive; needs GPU_HOLD) and session 2 (`session2_track.sh D`,
   then C). Analysis: `validation/run_analysis.sh`. Project rule: the drives place the Husky by script at the
   pre-chosen sites; confirm with the user before driving; restart the drone follower after each session.
2. If validated: wheel energy becomes the simulated Mp; build datasets and train the power model (DINO / ResNet18).
3. **Planner:** drive the ResNet18 and DINOv3 planned paths
   (`results/20261005_week08_presentation/plans/*_s0/drive_plan.json`; only DINOv2's was driven on 09-30); then
   prototype Nav2 in simulation (drone cost map as a costmap layer).
4. E5 htrack variant (datasets `*_ACD_htrack` exist, not trained); write E5 into FINAL_REPORT / briefing / outline.

## Open blockers
- None technical. Real-data training waits for drone video (field session 3).
