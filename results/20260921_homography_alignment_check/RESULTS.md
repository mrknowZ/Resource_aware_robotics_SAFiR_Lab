# Aerial patch homography is misregistered by 3 m — root cause found

**Date:** 2026-09-21 · **Status:** CONFIRMED against the running simulator ·
**Harness:** `scripts/check_homography_alignment.py`

## Summary

The aerial patch handed to every model is **not** an image of the ground the IMU
label was measured on. It is an image of ground a median of **3.11 m away**, with
**zero overlap** with the labelled 2 m square, in **167 of 167 samples** of the
published dataset. The patch also covers **2.22 m of ground, not 2.0 m**.

The cause is not the homography maths, which is correct. It is that the two
vehicles' logged poses are in **different coordinate origins**, and nothing in the
capture or import path reconciles them.

## Root cause

`simGetVehiclePose` is per-vehicle-origin: `PawnSimApi::getPose()` calls
`toLocalNed` (`PawnSimApi.cpp:469-476`), which subtracts `local_ned_offset_` —
the vehicle's own spawn point (`NedTransform.cpp:15-19`). With
`Husky1` at spawn `(X=0, Y=0, Z=0)` and `Drone1` at `(X=3, Y=0, Z=-1.0)`, the
drone's logged pose is **3.0 m short in NED x and 1.0 m short in z** relative to
the Husky's frame.

Verified live against the global frame:

| vehicle | `simGetVehiclePose` | `simGetObjectPose` (global) | offset |
|---|---|---|---|
| Husky1 | z = −4.1218 | z = −4.1218 | 0 |
| Drone1 | x = 260.96, z = −13.1198 | x = 263.96, z = −14.1198 | **x +3.0, z −1.0** |

Where it is lost:

1. `scripts/autonomous_avoid_capture.py` **knows** about the z offset and applies
   it when choosing the hover target (`drone_ground = ground + (spawn_h - spawn_d)`),
   but then writes `dp.position.x_val/.y_val/.z_val` **raw** into
   `Drone1/pose_world_frame.txt`.
2. `scripts/import_scripted_capture.py`'s `rebase_pose_file` subtracts a single
   `ground_ned_z` from **both** vehicles' `pz` and never touches x/y — so it
   removes neither the 3.0 m x offset nor the 1.0 m inter-vehicle z offset.
3. `ml/aerial_features/hercules_import.py` then builds the nadir homography from
   the drone's logged x/y and a height of `ground_ned_z − z_drone`.

So the homography is built with the drone **3 m south of where it really is** and
**1 m lower than it really is**.

## Live fiducial evidence

The Husky is an ideal fiducial: its mesh resolves ~2196× sharper than the Cesium
ground beside it (`results/20260921_aerial_imagery_has_no_signal`). The harness
projects the Husky's known world position under both conventions and compares
with where it actually appears.

| geometry | AGL | pipeline error | corrected error |
|---|---|---|---|
| lead 0 | 10 m | **3.395 m** | 0.420 m |
| lead 2 | 10 m | **3.171 m** | 0.430 m |
| lead 4 | 10 m | **2.976 m** | 0.436 m |
| lead 0 | 6 m | **3.431 m** | 0.427 m |
| lead 2 | 6 m | **3.012 m** | 0.453 m |
| | | mean **3.197 ± 0.189 m** | mean **0.433 ± 0.011 m** |

`annotated_nadir.png` shows it directly: the corrected mark sits on the Husky's
body, the pipeline mark on empty pavement 3.4 m away.

**The 0.433 m residual is the fiducial, not the projection.** It is constant in
*metres* across AGL 6 and 10 (0.420 vs 0.427 at lead 0) and points purely along
image +y — directly behind the Husky, whose heading the drone tracks. It is the
fixed distance from the Husky's pose origin to the centroid of its sharpest
features (the rear bumper) that the blob detector locks onto. A projection error
would scale with lead and altitude; this does not. So the corrected convention is
accurate to better than the resolution of the fiducial used to test it.

### Negative control

At the follower's normal station the Husky is **not in frame at all**
(`annotated_baseline.png` — pure blurred terrain). The pipeline convention
predicted it at pixel (633, 1104), comfortably inside the 1280 px frame; it was
not there. The detector still returned a "1086× margin" peak from a texture edge,
which is why an absolute check matters: with the Husky genuinely present the
margin is 5674–12244× and the blob is vehicle-sized. That row is excluded from
the statistics above.

## Impact on the published 167-sample dataset

Misregistration per sample is `Δ + (s−1)·r`, where `Δ` = 3.0 m in ENU-north,
`s = h_true/h_used`, and `r` is the distance from the assumed nadir to the patch.

| quantity | value |
|---|---|
| median misregistration | **3.108 m** (155 % of the 2 m patch) |
| range | 2.639 – 3.263 m |
| samples displaced > 1 full patch width | **167 / 167** |
| overlap of image patch with labelled ground square | **0 % in every sample** |
| footprint scale error | **×1.111** — a "2.0 m" patch covers **2.222 m** |

A further operational consequence: `scripts/drone_follow.py` computes its station
point in the same mixed frame, so `--lead 4.0` actually places the drone **7 m**
ahead in truth. At 10 m AGL the nadir footprint is only 11.55 m across (±5.77 m),
so **the Husky sits outside the drone's field of view during normal following** —
confirmed by the negative control above.

## What this changes

- **§6.3 "the imagery contains no terrain information" —** the *measurement*
  stands: the Cesium tiles really are blurred to a median Laplacian variance of
  1.9e-05, and the in-frame Husky-vs-pavement control is unaffected by
  registration. But the *inference* that blur is why the models fail is now
  confounded: the models were also being shown the wrong ground entirely.
- **§6.4 the colour ridge (ρ = +0.347) —** it was earned through a 3 m
  misregistration. Colour is spatially smooth over metres, which is plausibly why
  it survived where fine texture could not. Corrected, it is a floor, not a ceiling.
- **§7 vegetation reading "backwards" —** no longer needs a physical explanation.
  A patch labelled on one surface was showing a surface 3 m to the north.
- **§7.1 the `image_context_m` change —** would have widened a window centred in
  the wrong place. Fix registration first.

## Recommended fix

Reconcile the frames at import, where it is one change affecting every consumer:
add the per-vehicle spawn offset from `settings.json` to the drone's x/y/z in
`scripts/import_scripted_capture.py`'s `rebase_pose_file`, so both vehicles land
in the shared global frame. Keep the existing `ground_ned_z` rebase for the
ground plane. Then rebuild the dataset and re-run the 3 × 3 comparison; the
current numbers in `results/20260921_wp5_expanded_dataset/` should be treated as
measured through the misregistration until then.

Two smaller items found and **not** fixed here:

- The ground plane is pinned to the Husky's *body origin* at t=0, not the actual
  ground, and terrain drops up to 3.9 m within a run (median 1.5 m).
- The camera's `Z = +0.1` mount offset is left out of `height_m` (~1 % scale).

## Files

| file | what it is |
|---|---|
| `scripts/check_homography_alignment.py` | the harness (`--once` is read-only) |
| `measurement_*.json` | full record per geometry |
| `annotated_nadir.png` | **the key figure** — red = pipeline, blue = corrected, green = detected |
| `annotated_baseline.png` | negative control, Husky absent |

## Reproduce

```
kill -INT <drone_follow pid>
/home/holetown/hercules_ws/herculesvenv/bin/python scripts/check_homography_alignment.py \
    --goto-lead 0 --agl 10 --tag nadir
/home/holetown/hercules_ws/herculesvenv/bin/python scripts/drone_follow.py --agl 10.0 &
```

The Husky was never moved; it remained at `(257.20, 81.96, −4.12)` throughout.
The follower was restarted afterwards (rule §2.8).
