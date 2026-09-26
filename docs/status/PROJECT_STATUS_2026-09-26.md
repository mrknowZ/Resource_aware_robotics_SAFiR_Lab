# Project status — 2026-09-26

Supersedes the results summary in `PROJECT_STATUS_2026-09-24.md` (setup and history there remain valid).

## Headline
**The pipeline learns when a real signal exists.** On a simulated test track where roughness is both physically
felt and visible from the drone's 20 m capture height, every image model predicts vibration far better than a
constant. The models also transfer to a re-arranged track, which rules out shortcuts via soil colour or position.
The earlier null results (Cesium, Rural Australia road) came from simulated terrain whose roughness is not visible
in the images. They were not caused by a broken pipeline.

This is a **simulation positive control**: spawned rock props on a game map, not real terrain. It shows the
method works; it says nothing yet about real robots or about which backbone is better on real ground.

## Evidence (`results/20260926_positive_control_eval/RESULTS.md`)
Track: three strips on Rural Australia — fine gravel, smooth control, coarse rock
(`scripts/build_test_track.py`, `results/20260926_test_track/`). Median Mz: 0.73, 0.015 and 1.85.
Cutoff by usage limits twice; all agents resumed from status files.

| Test | Constant RMSE | ResNet18 | DINOv2 | DINOv3 | Colour only | Surface oracle |
|---|---|---|---|---|---|---|
| leave-one-run-out, track seed 0 (237 samples, 14 runs) | 0.580 | −0.355 [−0.429, −0.290] | −0.339 [−0.408, −0.274] | −0.314 [−0.379, −0.251] | −0.123 [−0.166, −0.080] | −0.253 [−0.324, −0.191] |
| train seed 0 → test permuted held-out track (135 samples, 7 runs) | 0.533 | −0.161 [−0.239, −0.059] | −0.187 [−0.269, −0.079] | −0.199 [−0.278, −0.102] | +0.057 [−0.071, +0.182] | −0.206 [−0.331, −0.087] |

Values are RMSE minus the constant's RMSE (negative = better), with 95 % cluster-bootstrap CIs by run. A
position-only baseline beats the constant within one track but fails on the permuted track (+0.431), so the
held-out track is the test that matters.

**Backbone comparison: no robust ranking.** ResNet18 ≥ DINOv2 > DINOv3 within the track, but the order reverses in the
transfer. DINOv3 is under-trained by the fixed protocol: its features are about 6× smaller in scale, and a
standardised linear probe makes all three equal.

## What was fixed on the way (knowledge base has details)
- The Rural Australia map had no spawn point: robots spawned inside the terrain. A PlayerStart was added.
- UE 5.4 crashed in Vulkan ray tracing. `-noraytracing` is now the default in `rae sim start`.
- The RA01 "gravel road" was a far-distance rendering effect. That claim was withdrawn.
- Spawned rocks were buried under the landscape collision surface. They are now placed on the traced surface.
- Dataset gates rejected rock-induced wobble. A label-blind gate override was added.
- The Husky was visible inside some patches. Those samples were excluded, label-blind.
- An idle simulator takes most of the GPU. Stop it before training.

## Next steps
1. **Real data** (the actual research claim): paper authors' dataset (`docs/outreach/`), the colleague's data, a
   human-driven Jackal session — `docs/plans/REAL_DATA_READINESS_CHECKLIST.md`.
2. **Before any backbone claim:** a fair training protocol. Standardise frozen features or tune the head per
   backbone; DINOv3 is under-trained now.
3. **Test-track refinements, if more simulation is needed:** start routes ≥ 5 m before the first strip (it is
   under-sampled now); graded roughness levels; more realisations.
