# Active issues — documentation review, 2026-09-21

> **Superseded status/recommendations:** see [current issue resolution](ISSUE_RESOLUTION_20260921.md). Earlier model rankings were retracted; old Git state and instructions are historical. The user now requires scoped commits and Graphify refreshes. Original text below is preserved as evidence.

Scope: reviewed documentation, result reports, relevant source selection logic and refreshed Graphify. No live simulator/robot checks, training or independent recomputation of research metrics. Reported research numbers below remain document evidence.

## Priority issues

1. **No established model advantage.** The latest `results/20260921_SYNTHESIS.md` retracts the colour-ridge +0.347/+0.417 headlines. Leave-one-run-out evaluation on 167 samples across nine runs reports pooled colour correlation +0.012 and fold confidence intervals spanning zero for all four models. The present evidence does not establish a reliable model ranking. Freeze run-level evaluation, constant and colour controls, metrics and seeds before further comparison. More independent, varied runs are needed; the suggested 30–50 runs is a planning estimate, not a demonstrated power calculation.
2. **Weak image detail in CityMap.** Resolution/altitude experiments and feature probes report blurred ground texture and weak predictive performance. Before collecting heavily, inspect representative, geometrically aligned, robot-free patches at intended ground scale and test repeatable terrain contrast. If staying in this map, deliberately sample distinct terrain boundaries and treat usable visual signal as an open acceptance question. These experiments do not prove that every vision architecture must fail.
3. **Capture yield and reproducibility.** Historical pose gaps of about 0.38 s invalidate roughly 2.3 s label windows. Later runs report clean 5 Hz pose streams, but the logger transition around September 20 at 20:12 is not explained in the handoff. Verify the current logger, preserve exact configuration/source and check continuity before long captures. Occasional IMU gaps remain a capture acceptance issue; never fill them with invented measurements.
4. **Residual geometric uncertainty.** The approximately 3 m per-vehicle frame error and robot-occluded frame selection are documented as fixed; the synthesis reports a corrected 167-sample rebuild. Do not reuse old misregistered results. The homography investigation still flags a fixed ground plane tied to the body origin, terrain height variation and an omitted 0.1 m camera mount offset. Quantify registration error over sloped/varied ground before assuming the flat-plane projection is accurate everywhere.
5. **Outdoor Jackal pipeline is software-prepared, not field-validated.** The September 21 bag contains only two static-TF messages. Earlier field evidence has a 50 Hz IMU, conflicting IMU TF parents, stationary gyro offset and clock questions. A 50 Hz stream cannot support the original 1–30 Hz label band. Installed IMU model/filter/rate, D435/VLP-16 actual streams, pose/calibration, UAV video clock alignment and a bag/video-to-patch adapter remain open. Operator next step: secured stationary preflight and a 60-second recording using `docs/guides/JACKAL_OUTDOOR_CAPTURE.md`, followed by audit.
6. **Baseline fidelity.** Reported ResNet18 comparisons use random initialization; the handoff reports pretrained weights absent. Choose and document the paper-faithful baseline before claiming reproduction or DINO superiority.

## Documentation itself needs reconciliation

- `docs/status/CURRENT_STATUS.md` contains old statements that DINO is unimplemented and simulator physics unresolved, despite newer implementation/result records. Its top outdoor section is newer than much of its body.
- September 21 handoffs and weekly reports retain the retracted colour-baseline recommendation and obsolete Git state. Use the later synthesis/retraction notices for current conclusions.
- `image_context_m` and earlier-frame selection are already implemented; old instructions to add them are historical.
- The synthesis overstates some interpretations: confidence intervals spanning zero do not prove equal performance or absence of learnable signal. Nearby overlapping label windows are not independent repeated traversals, so the reported correlation ceiling is not established validation. A nonlinear encoder can create linear separability; the feature-probe statement denying this is incorrect. Keep observed probe scores separate from causal claims about DINO pretraining.

## Recommended order

1. Freeze the evaluation protocol and make the latest retractions visible in presentation material.
2. Validate imagery, registration and logger continuity on a short, user-positioned simulator capture before scaling collection.
3. Independently clear the Jackal stationary recording/sensor gates, then complete calibrated aerial pairing before moving field trials.
4. Collect varied independent runs and compare models only after those data gates pass.

Sources: `results/20260921_SYNTHESIS.md`; `results/20260921_feature_probe/RESULTS.md`; `results/20260921_homography_alignment_check/RESULTS.md`; `results/20260921_corrected_geometry_capture/RESULTS.md`; `docs/handoffs/AI_HANDOFF_2026-09-21_FULL_CONTEXT.md`; `docs/plans/JACKAL_SENSOR_FIX_PLAN.md`; `docs/status/CURRENT_STATUS.md`.

Graphify refreshed after detecting the new, untracked manual-capture recorder. Its inclusion in the graph is indexing, not validation or adoption of that script; the script itself is left uncommitted by this review.
