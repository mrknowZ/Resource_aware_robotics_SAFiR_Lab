# Shadow analysis — WORKLOG (Shadow-analyst, 2026-10-03)

Offline, CPU only. Simulator and GPU NOT touched. No shared code or other result files edited.
Git HEAD at start: bea70fa76e57071152426582a624d497d3fa5d6a. Interpreter: `.venv-terrain/bin/python` (numpy, scipy 1.8, matplotlib 3.5).

## Step 0 — inputs read (no changes)
- `../RESULTS.md` (E4), `scripts/build_costmap.py` (load_frames, surface_map, run), `ml/costmap/costmap.py`
  (nadir_world_to_pixel, ground_footprint, fuse_footprints, dijkstra), `scripts/plan_drive_paths.py` (planner settings,
  blocked mask = obstacles | no-go | unknown, cost = (pred - train min)/(train max - train min)).
- Map: 140 x 236 cells of 0.25 m, x0 = E -7, y0 = N -295. Surfaces: smooth 7621, gravel 1504, rock 1501 cells.
  A cell's value = mean of every 1.5 m patch whose centre is within +-0.75 m (box) -> a cell "sees" a 3 m box of image.
- patches.json: 19642 centres, 89840 patch views (frame x heading north/south), patch 1.5 m -> 64 px (aligned_patch).
- Training: `models/20261002_paper_final/resnet18_*` trained on ALL views (`--views-field views`) of
  `datasets/20261002_paper_pair_drone_ACD_r7` (1380 samples, 8356 view PNGs, 64x64 RGB; Mp_sim dataset `_mpsim` has
  1379 of the same patch ids).
- Frames viewed (downscaled): deep dappled tree shadow over the north-east of field E; canopy itself is at N > ~-267
  (outside the blob field box, N -285.8..-269.4).
- Drives: baseline (straight, N -273) crosses B5 (sunlit rock), the shadowed bare ground, and B4 (shadowed rock); its
  3 m windows carry measured Mz/Momega/Mp_sim -> real measured check of "shadowed ground is flat".

## Step 1 — threshold choice (scratch exploration, then folded into the script)
- Luminance Y = Rec.601 luma of the sRGB frames. Bare-ground pixels of field E (outside blobs, field box): mode ~192,
  long flat dark tail 10-120, no clean valley; Otsu 131. West frames (E6, no tree shadow) as a sunlit reference: 0.10 %,
  0.47 %, 1.2 %, 2.1 % of bare pixels below 70 / 100 / 126 / 140, vs 4.5 / 7.1 / 10.0 / 12.6 % over the whole field.
  -> primary T = 100 (sunlit false-dark rate ~0.5 %), sensitivity 70 / 126 / 140.

## Step 2 — script `shadow_analysis.py` (first run, ~15 s CPU)
- Projected every pixel of the 8 frames to the 0.25 m grid (same homography as build_costmap.py); exposure S = dark
  fraction through the fused-cell kernel (two 1.5 m boxes). Inter-frame agreement median r 0.93.
- Own 64 px patch sampler (identical maths to aligned_patch, avoids re-converting the image per patch): verified
  max |diff| = 0 vs `ml.aerial_features.pipeline.aligned_patch` on a patch.
- First results: bare ground (field box) shadow vs sun, Mz +0.378, Momega +0.096, Mp_sim +0.324 (T100).
- Found: only 238 bare shadowed cells (9 blocks) inside the built field; most of the deep shadow lies north of the
  field box (N > -269.4, label 'outside') and much of it inside the planner's depth-obstacle mask (tree, +2.5 m).
- Found: B4 (shadowed rock) predicted LOWER than sunlit rock for Mz/Momega; Mp_sim higher. Shadow values sit near each
  metric's training mean label (Mz 0.64, Momega 0.17, Mp_sim 0.69) -> observation, not a tested mechanism.
- Found: no drive window on deep-shadow bare ground; baseline windows in partial shadow (S 0.21-0.37) measured flat
  (Mz <= 0.010) and were not predicted high.
- Counterfactual re-plans (shadowed non-blob cells -> sunlit bare median): identical to the stored plans for all
  metrics and variants; stored plan reproduced exactly first (integral match < 1e-6).

## Step 3 — additions (re-runs of the same script)
- Welch t interval on block means as a cross-check (few shadow blocks).
- Secondary region north of the field (excl. 1.5 m around depth obstacles): 348 shadow cells, same sign/size.
- Forced-north alternative: first version (south corridor closed only) ran THROUGH B5/B4 along N -274 -> redefined to
  also close the blob interiors, so it is the genuine detour north of B5/B4. Cost ratio to chosen route: Mz 1.32 ->
  1.016 without shadow, Momega 1.27 -> 1.06, Mp_sim 1.32 -> 1.08-1.09.
- Ground geometry from `field_E/ground_grid_collision.npz` (pre-spawn): 2.5 m roughness 1.1 mm (shadow) vs 0.8 mm (sun).
- 58 % of shadow-box cells with Mz > 1 are inside the depth-obstacle mask; 89 % are north of N -269.4 (one-off check
  printed in the session, not in the JSON).
- Patch montage figure. Training: 0 of 8356 views >= 50 % dark pixels; darkest views are spinifex bushes.

## Step 4 — RESULTS.md written. No commit (instructed). Knowledge-base entry NOT written (shared docs; left to caller).
