# Fresh-layout time, stall and area test — 2026-10-07

**Verdict: no registered gate passed.** These are HERCULES Husky simulation results, not Jackal field results. The
pre-drive DINOv2 image time head lost to the image-free speed head; the rough × slow stall-risk table lost to the
constant baseline. Survey-known area had small numeric errors (10/10 within ±10%), but its strict gate failed because
three of those ten captures failed the registered capture checks. Secondary minimum-clearance accuracy was 5/10.

## Protocol and evidence

- Registered design: [`PREREGISTRATION.md`](PREREGISTRATION.md), commits `a98643d` and `dcc22d0`. Predictions, cost
  map, survey check and route references were committed at `baf7660` before the first drive. [`FREEZE.json`](FREEZE.json)
  records eleven SHA-256 hashes; [`AUDIT.json`](AUDIT.json) confirms none changed after driving.
- New seed-4 layout: coarse rock → fine gravel → smooth. Thirty 31 m southbound straight references, six lanes at
  each speed 0.5–0.9 m/s, one capture each. All captures used 10 Hz LiDAR, PI speed control, brake gain zero and a
  0.02 minimum throttle. Simulator capture process finished normally. Manifest:
  [`runs/20261007_022104_seed4/manifest.jsonl`](runs/20261007_022104_seed4/manifest.jsonl).
- Nine nonduplicate 20 m AGL drone RGB/depth survey frames are under `experiments/20261007_seed4_survey/frames/`.
  Raw drive recordings are under `experiments/20261006_*_ta_s4_*_capture/` (capture names reflect local time).
  Labels are in [`labels/`](labels/); 30 drives and 385 measured segments, with nonconstant Mz (0.00085–2.74) and
  Momega (0.02195–0.796). The 150 post-drive prediction rows match the frozen pre-drive values exactly.
- Every planned name appears once, all manifest domains are `sim`, and every capture has 237–360 LiDAR scans. There
  were 28 completed drives and two real simulated stalls (`ta_s4_l06_v05_01`, `ta_s4_l06_v07_01`). Twenty-two
  captures passed their quality gates; eight failed, including both stalls. See [`AUDIT.json`](AUDIT.json) for each
  failure. CPU, GPU, RAM and temperature were not logged per drive. Wheel energy was logged, but its model remains
  unvalidated and no energy metric is used here.

## Frozen prediction scores

| Registered output | Test result | Decision |
|---|---|---|
| Noncompletion probability, all 30 | Brier M2 **0.321** vs training-drive constant **0.066**; difference **+0.256**, 95% drive-bootstrap CI **+0.138 to +0.352**. Two observed events; neither was omitted. | **FAIL**; the risk model is substantially worse. Capture failures independently prevent PASS. |
| Full-route time, 28 completed | Image-head MAE **3.109 s** vs image-free speed-head **2.450 s** and nominal **3.256 s**. Image minus speed-only **+0.658 s** (95% CI **+0.450 to +0.875**); image minus nominal **−0.147 s** (CI **−1.068 to +0.631**). | **FAIL**; image head beats neither baseline with the registered confidence rule. Stalled drives were scored for risk, not full-route time. |
| Discovered area, 10 named primary drives | Frozen full-reference prediction vs measured LiDAR returns in the **same survey-known 0.5 m cells**, every scan: **10/10** within ±10%; signed errors **−6.6% to +7.2%**. Three captures fail quality gates (one speed-only, two stall plus speed). | **Strict FAIL** despite the promising raw errors. The older all-cell 2/10 FAIL remains unchanged. |
| Secondary minimum clearance, same 10 | **5/10** within ±0.75 m; one edge lane has repeated predicted-minus-measured error around **−1.02 m**. | **FAIL**; investigate geometry and sensor assumptions. |

The risk table predicted roughly 0.64–0.67 noncompletion probability for all 24 drives at 0.5–0.8 m/s, but only two
failed; it predicted about 0.08 for the six 0.9 m/s drives, with no failures. This coarse speed split is poorly
calibrated on seed 4. The time image head appears to add error relative to the reference-speed head on this layout.
The Mz and Momega image heads have lower descriptive MAE than their baselines in [`time_scores/scores.json`](time_scores/scores.json),
but capture-gate failures and the separate scope of this test prevent a broader terrain-prediction claim.

## Area details

| Primary drive | Area error | d_min error (m) | Capture gate |
|---|---:|---:|---|
| l01 v05 | −2.8% | −1.02 | speed |
| l06 v05 | +1.2% | −0.14 | stall, speed |
| l01 v06 | −5.0% | −1.02 | pass |
| l06 v06 | −4.9% | +0.06 | pass |
| l01 v07 | −5.6% | −1.02 | pass |
| l06 v07 | +7.2% | −0.34 | stall, speed |
| l01 v08 | −3.3% | −1.03 | pass |
| l06 v08 | −6.6% | +0.09 | pass |
| l01 v09 | −4.1% | −1.02 | pass |
| l06 v09 | −5.1% | −0.06 | pass |

The two stalled routes stayed in the test against their **full** pre-drive reference paths. Measured-pose geometry
in [`geometry_measured/validation.json`](geometry_measured/validation.json) is a diagnostic only; the area decisions
above use [`geometry_pre_drive/plans.json`](geometry_pre_drive/plans.json). The complete area table, including exact
signed errors and gate messages, is in [`area_scores.json`](area_scores.json).

## Cause and next gate

The eight quality failures are concentrated in slow stop-and-go drives. The legacy gate compares whole-route ground
speed with the median of instantaneous reported speeds after dropping low-speed samples; the latter overstates speed
on rough terrain. This explains a diagnostic mismatch, but it does **not** retroactively clear the registered gate.
The two stalls are real outcomes (0.02 m and 0.00 m progress in 5 s at throttle 0.85), not bad-data substitutes.
See [`docs/knowledge_base/capture.md`](../../docs/knowledge_base/capture.md).

Next, inspect the risk false positives and time residuals, and investigate the repeated near-side clearance offset.
Define a time-aligned capture-speed consistency check before any new driving, keep the old failures visible, and
register revised models and gates on another untouched layout. The current run cannot be reused as a fresh held-out
test after inspecting its results. Energy remains excluded until its separate physics validation passes. No robot
motion or field claim follows from this simulation test.
