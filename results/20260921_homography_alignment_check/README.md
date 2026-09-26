# 20260921_homography_alignment_check — the 3 m registration error and its cause

**Date:** 2026-09-21 · **Status: verification, CONFIRMED against the running simulator.** This is a geometry
finding, not a model result. It shows that the published 2026-09-20/21 datasets were misregistered. Full
write-up: [RESULTS.md](RESULTS.md).

## What was found

- The aerial patch given to every model was **not** an image of the ground where its IMU label was measured:
  median misregistration **3.108 m** (range 2.639–3.263 m), **0 % overlap** with the labelled 2 m square in
  **167 / 167** samples of the published dataset; the "2.0 m" patch really covered **2.222 m**.
- **Cause:** `simGetVehiclePose` returns each vehicle's pose relative to its own spawn point. The drone spawns at
  (X=3, Z=−1) relative to the Husky, and nothing in capture or import reconciled the two frames.
- **How found:** the Husky used as a fiducial (it renders ~2196× sharper than the Cesium ground), projected with
  both conventions and detected in the image by `scripts/check_homography_alignment.py`.

## Headline numbers (copied from RESULTS.md)

| Geometry | AGL | Old pipeline error | Corrected error |
|---|---|---|---|
| lead 0 | 10 m | 3.395 m | 0.420 m |
| lead 2 | 10 m | 3.171 m | 0.430 m |
| lead 4 | 10 m | 2.976 m | 0.436 m |
| lead 0 | 6 m | 3.431 m | 0.427 m |
| lead 2 | 6 m | 3.012 m | 0.453 m |
| mean | | 3.197 ± 0.189 m | 0.433 ± 0.011 m |

The 0.433 m residual is the distance from the Husky's pose origin to the part of its mesh the detector locks
onto, not a projection error (confirmed again on UE 5.4: `../20260924_ue54_verification/`). A negative-control
frame (`*_baseline*`) has no Husky in view and is excluded.

The fix (spawn offsets applied at import and in the followers) was verified in
`../20260921_corrected_geometry_capture/` and `../20260922_forest_env_check/`; see also
`docs/status/PROBLEM_SOLUTION_LOG.md` (A1).

## Contents

For each tag (`baseline`, `experiment_start`, `following_fixed`, `lead2`, `lead2_agl6`, `lead4`, `nadir`,
`nadir_agl6`): `frame_<tag>.png` (raw nadir frame), `annotated_<tag>.png` (predicted and detected Husky
positions), `measurement_<tag>.json` (poses, predictions, detection, errors). Plus `RESULTS.md`. All tracked in
git.
