# Plan — fixing the problems found by the data audit (2026-10-11)

Source: `results/20261011_data_audit/AUDIT.md`. Deadline: 23 Oct 2026. The user confirmed that s1, s2 and s3 were
driven in the same campus area, and that s3 added extra ground.

## What the existing data allows (measured 2026-10-11)
- **s3 ground more than 30 m from any s1/s2 patch:**
  - asphalt 91 patches, grass 26 (R1);
  - packed gravel 130 and loose gravel 57 (gravel was driven only in s3);
  - transition 49, concrete 23.
- **R2 grass field:** shared with s2 (0 patches more than 50 m away).
- **Connected areas** (30 m single-link): asphalt, concrete and gravel each form one connected area; grass has 3
  (255 + 17 + 9).
- **Therefore:**
  - a true **new-site** test per surface is NOT possible with existing data;
  - a **distance-held-out** test (same campus, buffered zones) IS possible;
  - so are a **cross-day** test (done, C1) and a **label-repeatability** study.

## Problem 1 — no independent sites

**Path A: existing data (start now)**
- [ ] A1. Claims reworded: C1 = cross-day, same site — **done** 2026-10-11 (RESULTS.md note, final report, master plan, KB).
- [ ] A2. Preregister **Addendum I** in `PROTOCOL.md` before any run:
  - pool s1 + s2 + s3;
  - define zones along the routes;
  - leave-one-zone-out with a **30 m buffer** (training patches within 30 m of the test zone are dropped);
  - always report constant and surface-oracle baselines.
- [ ] A3. **Error vs distance to training curve** (front camera, all sessions): RMSE for test patches binned by distance
  to the nearest training patch (0–5, 5–15, 15–30, 30–60, > 60 m), ResNet18 / DINOv2 / DINOv3 / oracle.
  - This turns "same area" into a measured generalization curve.
  - GPU, about 3 h.
- [ ] A4. Repeat A3 for the drone (s3 only, R1 + R2), next to the existing R1 → R2 test.
- [ ] A5. Write the result as "spatial extrapolation within one campus", never as "new sites".

**Path B: a genuinely new site (needs a field day; your decision)**
- [ ] B1. Choose sites **≥ 200 m** from the s1–s3 area, on a different street or park: at least 1 per surface
  (asphalt, grass, packed gravel), 2 if possible.
- [ ] B2. Use the existing `docs/plans/FIELD_SESSION4_PROTOCOL_2026-10-14.md`, plus at each site:
  - 3 passes in each direction on the same lane;
  - drone over the lane before the robot drives it.
- [ ] B3. Battery %/voltage at start and end, for the energy validation (C4).
- [ ] B4. Decision deadline about **15 Oct**, to leave 4–5 days for processing (≈ 1 day with existing scripts) and
  write-up.

## Problem 2 — labels repeat poorly at the same spot (Mz r 0.08–0.30)

- [ ] R1. **Register the sessions to each other precisely.** GNSS is ±5–13 m, so align s1 and s2 to the s3 odometry
  frame by LiDAR scan matching (VLP-16, ICP on the GPU). Fallback: front-image place matching.
  - Goal: < 0.3 m between sessions.
  - Check: landmark residuals and the matched-scan error.
- [ ] R2. **Repeatability table:** same-spot label correlation and median |Δ| for:
  - (a) same day, same direction;
  - (b) same day, opposite direction;
  - (c) different days.
  - For Mz, Mz_1_15, Mω and motor energy.
  - Gives a **noise ceiling**: the best R² any location-based predictor can reach.
- [ ] R3. **Is a more repeatable label possible?** On s3 only, without looking at any model result, compare label
  repeatability for:
  - window 1.5 m vs 3 m;
  - bands 1–20 vs 1–10 Hz;
  - multi-pass average per location;
  - direction-split labels.
  - Pick the most repeatable definition by a rule preregistered in Addendum I.
- [ ] R4. Rerun the main comparison (constant / oracle / ResNet18 / DINOv2 / DINOv3) on the chosen label, and report
  every score **relative to the noise ceiling**.
- [ ] R5. Paper message: "the robot's vibration on a surface is mostly pass-to-pass variation; surface type explains
  the repeatable part". Support it with the R2 table.

## Problem 3 — smaller issues

- [ ] S1. Drone sensitivity: drop the 71 after-traversal patches (canonical image after the robot passed), then rerun
  folds and Table I (GPU, < 1 h).
- [ ] S2. s1 paving stones: review all 801 s1 front patches on contact sheets, mark paving and paint, and rerun C1
  without them (< 1 h after review).
- [ ] S3. Bootstrap with clusters merged when patches from different clusters lie within 1.5 m (honest CIs); recompute
  the main CIs.
- [ ] S4. Note the timing offsets (camera 34–45 ms early, odometry velocity 100 ms late) in the methods; no rerun needed
  (≤ 5 cm).
- [ ] S5. Note s1 LiDAR coverage (minute 19 onward) in the C3 limits.

## Deliverables affected
- [ ] D1. Final report: add the audit section, the repeatability result (R2/R4) and the distance curve (A3).
- [ ] D2. Paper draft: reframe the contribution around repeatability + surface type + distance curve.
- [ ] D3. Slides: one audit slide (what we found, how, what changed).
- [ ] D4. Knowledge base: update after each step.

## Schedule (proposal)

| Day | Work | Owner |
|---|---|---|
| 11–12 Oct | A2 preregistration; R1 session registration; S1, S3 | Claude |
| 12 Oct | S2 contact-sheet review | Claude (you spot-check) |
| 13 Oct | Weekly presentation (audit findings) | you |
| 13–14 Oct | A3/A4 distance curve; R2 repeatability; R3 label choice | Claude (GPU) |
| by 15 Oct | **Decision on field session 4 (Path B)** | you |
| 15–16 Oct | R4 rerun; or process session 4 | Claude |
| 17–20 Oct | Report, paper, slides | Claude drafts, you review |
| 21–23 Oct | Handover, commits, push on approval | both |

## Done when
- No result is called "cross-site" unless its test patches are ≥ 200 m from the training patches.
- Every main score is shown next to the constant, the surface oracle and the noise ceiling.
- Each item above is ticked with its evidence path, or marked BLOCKED with the reason.
