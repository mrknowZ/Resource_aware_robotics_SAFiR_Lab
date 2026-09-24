# Testing plan — round 2

**Created:** 2026-09-24 · **Follows:** `results/20260924_cesium10_eval/RESULTS.md`
(null, exploratory: 57 samples, 3–8 per run, no model beat a constant).

## Goal

Run a test whose answer can be trusted either way. The last test could not tell
"imagery has no signal" from "too few samples to see one". This round removes
the sample-size excuse first, then tests, and only then runs the paper's
path-planning evaluation — and only if a model has shown real skill.

## What went wrong last round, and the fix for each

| Weakness | Evidence | Fix in this round |
|---|---|---|
| Too few samples | 3–8 per run (bar: ≥ 10) | Routes 35–40 m instead of 13–23 m; run-up before the labelled section |
| Speed wandered | 29 of 96 windows rejected for > ±20% speed change | Tighter speed control (integral term); run-up so acceleration is off the line |
| Mostly gravel | Road run failed IMU gate at its location; grass sits by trees | Survey neighbouring areas for road/grass lines away from trees |
| Pooled ρ distorted by run means | Constant alone scored ρ = −0.50 | Headline on RMSE/MAE vs constant + bootstrap CI; add site holdout |
| Circling between runs | User observed | Place the Husky at each start (simulation only); drive only straight lines |

## Stage 0 — Code changes (no simulator, ~30 min)

1. **Run-up:** start each capture 6 m before the planned line, same heading, so
   the Husky is at speed when the labelled section begins.
2. **Speed control:** add an integral term to the throttle loop; target speed
   held within ±5% in steady state (check on the first run).
3. **Placement mode** in the session runner: teleport to the run-up point with
   the route heading; no driven transfers.
4. **Bootstrap CIs and site-holdout** reporting in the evaluation.

## Stage 1 — Survey more ground (~20 min)

* Two or three more 60 m top-down captures (photo + depth), centred on the
  areas beyond the current map (road to the south-west, grass to the east).
* Re-run `scripts/plan_routes_from_topview.py` on each; keep lines ≥ 30 m with
  ≥ 2.5 m obstacle clearance and a clear drone corridor.
* Aim for surface mix: at least 3 routes that are not gravel yard.

Already validated on the current map (37–40 m, clearance ≥ 2.3 m, ≥ 9 m from
the berm): **L1, L2, L3, L5, L6.**

## Stage 2 — Capture (~60–75 min)

| Setting | Value |
|---|---|
| Runs | **12** straight routes, ≥ 35 m each |
| Mix | 5 gravel (L-routes), ≥ 3 road/grass (Stage 1), ≥ 2 strip crossings, rest edges |
| Speed | 0.9 m/s, run-up 6 m |
| Drone | 10 m AGL, 4 m lead, glide mode, 1 Hz images |
| Placement | teleport to run-up point (simulation only) |

**Per-run gates (unchanged):** Husky in frame ≥ 90%, drone tilt p95 ≤ 10°,
logged vs reported speed within 10%, genuine IMU updates ≥ 33/s, not stuck.
A failing run is kept, marked, retried once; a location that fails twice for
the IMU gate is dropped, as R12 was.

**Target:** ≥ 15 samples per run, ≥ 180 samples total.

## Stage 3 — Dataset and test (~60 min)

* Build with `scripts/build_route_dataset.py` (5 m patches, 1–15 Hz band,
  5.0 m robot clearance, IMU from genuine updates).
* **Acceptance before training:** ≥ 10 samples per run, label variance > 0,
  |ρ(Mz, speed)| < 0.3, all patches robot-free (automatic scan + contact sheet).
* **Test:** leave-one-run-out and leave-one-area-out; constant, colour ridge,
  ResNet18 (ImageNet), DINOv2, DINOv3; 3 seeds.
* **Report:** RMSE/MAE vs constant with bootstrap 95% CI (headline), pooled ρ
  with CI, per-surface breakdown.

**Pass criterion for "the model learned something":** RMSE CI entirely below
the constant's AND pooled ρ CI excludes zero AND it beats the colour ridge.

## Stage 4 — Path-planning test (the paper's evaluation) — GATED

Runs **only if Stage 3 passes.** Otherwise it is skipped and that is reported.

1. Predict a roughness map over the surveyed area from the top-down images
   (sliding 5 m window).
2. Pick 4 start/goal pairs; plan a **shortest** path and a **least-roughness**
   path for each.
3. Drive both paths (placement at start, straight segments), measure the real
   vibration along each.
4. Compare: does the least-roughness path actually cost less vibration, and
   by how much, against its extra length?

## In parallel — real data (recommended)

The simulator caps what this test can show: Cesium imagery carries colour, not
surface texture, and the simulated IMU carries only ~1–15 Hz. Real field data
has neither limit. Prepare the orthomosaic + UGV IMU route from the user's
drone footage alongside this round.

## Time

~3–4 hours end to end, Stage 4 excluded.
