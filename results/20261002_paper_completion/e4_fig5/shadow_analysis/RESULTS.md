# E4 field E: the tree-shadow false positive, quantified (2026-10-03)

**Simulation only** (HERCULES / Cosys-AirSim RA01). Offline re-analysis of existing E4 outputs: no simulator, no GPU, no
new drives, no model re-run. Script `shadow_analysis.py` (`.venv-terrain/bin/python`, about 15 s on the CPU) →
`shadow_results.json`, four figures. Git HEAD at analysis: bea70fa. Steps: `WORKLOG.md`.

## Answer
1. **The shadow raises the predicted cost on flat bare ground for all three metrics.** Comparison: shadowed vs sunlit
   bare ground, using the ResNet18 maps from the final models, which were trained on A/C/D only. Intervals are 95 %
   block-bootstrap with 2.5 m blocks. A Welch interval on block means is given as a cross-check.

   | Metric | sunlit bare | shadowed bare | shadow − sun | (Welch, blocks) | × | in normalised planner cost | share of the (sunlit rock − sunlit bare) gap |
   |---|---|---|---|---|---|---|---|
   | Mz | 0.182 | 0.560 | **+0.378 [0.162, 0.558]** | [0.081, 0.569] | 3.1 | +0.128 [0.049, 0.187] | 0.35 |
   | Momega | 0.117 | 0.212 | **+0.096 [0.046, 0.140]** | [0.032, 0.145] | 1.8 | +0.126 [0.057, 0.184] | 0.47 |
   | Mp_sim | 0.414 | 0.738 | **+0.324 [0.304, 0.343]** | [0.313, 0.357] | 1.8 | +0.226 [0.213, 0.240] | 3.8 (shadowed bare > sunlit rock) |

   Ground truth says this bare ground is flat: the collision ground grid (sampled before the blobs were spawned) has
   2.5 m roughness of 1.1 mm in shadow and 0.8 mm in sun. On the baseline drives, the bare-ground windows in partial
   shadow (S = 0.21–0.37, E 19.6/22.6/31.6) measured Mz 0.0003–0.010, the same as sunlit bare ground (mean 0.001).
   No driven window lies on deep-shadow bare ground, so deep shadow has no direct measurement on bare ground.
2. **The shadow does not simply add roughness. It pulls predictions toward about the training mean.** On rock B4 (in
   shadow) Mz and Momega are predicted LOWER than on the sunlit rocks B5/B6: Mz 0.63 vs 1.25 (−0.63 [−0.76, −0.42]),
   Momega 0.22 vs 0.32 (−0.10 [−0.14, −0.05]). Yet the baseline drives measured B4 as rough: Mz 1.48 vs 1.93 on B5,
   6 windows each. For Mz, shadowed bare ground (0.56) and shadowed rock (0.63) both come out near the training mean
   label (0.64). For Mp_sim, both come out at 0.74–0.75, close to its training mean (0.69). Momega is similar (0.21–0.22
   vs 0.17). This fits uninformative predictions on out-of-distribution inputs. It is an observation, not a tested
   mechanism. So under shadow the maps make a false positive on bare ground AND an under-prediction on rock.
3. **The training data contained no cast shadow.** Patches are 64 px, taken as the model sees them, with Y = Rec. 601
   luma:
   - Of the 8356 training views (all views were used in training), 0 have ≥ 50 % dark pixels (Y < 100). The maximum is
     39 %, and only 5 have ≥ 30 %.
   - Mean luminance of the training views: 5th percentile 163, minimum 117. The 8 darkest views are spinifex bushes and
     their own small shadows (`fig_patch_examples.png`).
   - Field-E shadowed bare-ground patches: median luminance 70 and median dark fraction 0.78. 495 of 498 are darker
     than the darkest training view.
   - Sunlit field-E patches match the training distribution (median 188 vs 183), so exposure is comparable. The
     difference is the shadow.
   - Caveat: the training *frames* may have shadows away from the driven tracks. The model only ever saw track patches.
4. **Consequence for the paths: none on the routes chosen.** Each metric was re-planned on a counterfactual map where
   shadowed cells take the median sunlit bare-ground cost (3 variants: non-blob S ≥ 0.25, non-blob S ≥ 0.1, bare-only
   S ≥ 0.25). Everything else was identical: blocked mask from `plan_<m>/obstacles.npz`, distance weight 0.1, and a
   check that the stored plan is reproduced exactly. The re-planned path was **identical** to the stored plan in all
   9 cases (Hausdorff 0 m). The stored paths cross ≤ 0.5 m of shadowed cells (S ≥ 0.25), and the straight baseline
   crosses 10 m. The shadow mattered only for the rejected alternative, the detour north of B5/B4 through the shadow.
   For that route, cost relative to the chosen route, original → shadow removed:
   - Mz: 1.32 → 1.016
   - Momega: 1.27 → 1.06
   - Mp_sim: 1.32 → 1.08–1.09

   The southern corridor still wins without the shadow, but for Mz only by about 1.6 %. A slightly different field
   could have flipped it. Also, 58 % of the cells predicted Mz > 1 in the shadow box (N −275…−262, E 18–33) lie inside
   the planner's depth-obstacle mask (the tree, inflated 2.5 m), and 89 % lie north of the built field (N > −269.4).
   Most of the striking "rough shadow" area was never drivable in the plan.

## Method
- **Threshold.** Bare-ground pixels in field E peak at luminance Y ≈ 192, with a long flat dark tail and no clean
  valley (Otsu 131). Primary threshold T = 100. In the two western frames (E6), which have no tree shadow, only 0.5 % of
  bare pixels fall below 100 (2.1 % below 140), against 7.1 % over the whole field. Sensitivity checked for T = 70,
  126 and 140.
- **Shadow exposure S.** Dark-pixel fraction, from all 8 frames projected to the 0.25 m grid with the
  `build_costmap.py` homography. It is convolved with the kernel through which a fused cell sees the image (two 1.5 m
  box filters = triangular 3 m). Groups: shadow S ≥ 0.5, sun S ≤ 0.05, also cut-offs 0.3/0.1 and 0.7/0.02. Frame-to-frame
  agreement of the per-cell dark fraction: median r = 0.93; the lowest values, 0.54–0.73, are pairs with the
  near-shadowless E6 frames.
- **Bare ground.** Surface 'smooth' and ≥ 1.5 m (Chebyshev) from every blob, so no patch feeding the cell touches a blob:
  4064 cells, of which 238 shadowed (9 blocks of 2.5 m) and 3415 sunlit (75 blocks). Secondary region: also 'outside'
  up to N −262, excluding cells within 1.5 m of the depth obstacles (348 shadowed cells, 14 blocks). Secondary results:
  Mz +0.272 [0.105, 0.387], Momega +0.068 [0.030, 0.096], Mp_sim +0.326 [0.306, 0.346].
- **Robustness of the bare-ground effect.** Range across thresholds 70–140 and cut-offs:
  - Mz: +0.16 to +0.78. Positive in every setting; the T140, 0.3/0.1 interval just touches 0.
  - Momega: +0.05 to +0.19. All intervals exclude 0.
  - Mp_sim: +0.31 to +0.37. All intervals exclude 0.

  Block sizes 1.5/2.5/5 m give Mz [0.19, 0.55], [0.16, 0.56] and [0.12, 0.50].
- **Dose-response** (`fig_shadow_effect.png`). Mz and Momega stay at the sunlit level, or slightly below it, up to
  S ≈ 0.4 and rise only in deep shadow: Mz at S ≥ 0.7 is 0.75 [0.54, 0.87]. Mp_sim rises from the faintest shadow on
  (S 0.02–0.05: 0.50) and saturates at about 0.74.

## Uncertainty and limits (read before citing)
- **There is one shadow from one tree, at one sun angle.** The intervals cover spatial variability within this field,
  not variation across shadows, sites or times of day. Only 7–14 independent blocks are shadowed, so the percentile
  bootstrap may be too narrow. The Welch cross-check is wider for Mz (lower bound 0.08).
- **Shadow is confounded with location.** The shadowed area is the north-east of the field next to the tree, where
  there may be leaf litter or sticks that the collision grid (0.5 m) cannot resolve. The Mz/Momega dose-response, which
  is flat at partial shadow in the same neighbourhood, argues against a location effect for those two. For Mp_sim the
  early rise cannot separate shadow from location.
- **Deep-shadow bare ground was never driven.** The "flat" ground truth there rests on the field spec (nothing placed),
  the pre-spawn collision grid, and partial-shadow windows measured flat.
- **Blobs are n = 1 vs 2.** B4 vs B5/B6 is one shadowed rock blob. The measured B4 roughness (Mz 1.48) is lower than
  B5's (1.93), so part of B4's lower prediction may be real. Even so, the predicted ratio of 0.56 is below the measured
  0.77, and B4 Mz (0.63) is predicted below sunlit gravel (0.84).
- **Mp_sim is a commanded-energy proxy**, not measured power.

## Files
`shadow_analysis.py`; `shadow_results.json` (all numbers, sensitivity grid, per-window table, path variants with
waypoints); `fig_shadow_map.png` (luminance and shadow contours, three maps, stored / shadow-removed / forced-north
paths); `fig_shadow_effect.png` (dose-response vs rock/gravel levels); `fig_training_luminance.png` (training vs
field-E patch luminance and dark fraction); `fig_patch_examples.png`; `WORKLOG.md`.
