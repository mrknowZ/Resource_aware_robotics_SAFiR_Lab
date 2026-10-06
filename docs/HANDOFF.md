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
- Simulator ON with the **new plugin** (HERCULES54 `substep-energy` ce52a62e, deployed 16:15 UTC; per-physics-substep
  wheel energy `energy_ss_*`; live-checked: 169 substeps/s, integrated time = wall time, parked 0 J). Rollback to the
  previous build: `results/20261006_substep_energy/rollback_to_c1.sh` (backup `~/hercules_ws/backup_plugin_20261006_c1`).
- **Validation re-run with the new signals in progress:** `validation/run_all_sessions_ss.sh` → log `validation/ss_all.log`,
  per-session `<name>_ss.log`, videos `experiments/20261006_power_validation_videos/ss_*.webm`, manifests `validation/runs/`.
  Then: make-up drives for any missing ones (the `session_makeup.sh` pattern), restart the follower, and run
  `analyze_power_validation.py --signal P_shaft_ss` (primary) and `--signal P_trac_ss` (secondary) on all new manifests
  (plan amendment 2026-10-06 12:30 UTC; expectations to score unedited). GPU_HOLD present.
- Done today: blur H8(d) analysed (3c55194); first power validation = NOT validated (bf88127); planner drives ResNet18 /
  DINOv3 −95 % (aab7ea6); trajectory-model figure (a8525c2).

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
