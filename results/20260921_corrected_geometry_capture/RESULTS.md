# First corrected-geometry capture — registration fixed, and a second flaw exposed

> **RETRACTED 2026-09-21 — the rank-correlation figures below are single-split
> artefacts.** Every Spearman number in this document was measured on one
> held-out run. Under leave-one-run-out cross-validation over all 9 runs
> (`scripts/loro_cv.py`), the colour ridge scores pooled rho = **+0.012**, not
> +0.347 or +0.417, and per-fold rho ranges from **-0.456 to +0.444** with a
> standard deviation of 0.34 — larger than any effect claimed here. No model's
> 95% confidence interval excludes zero. The +0.347 figure is reproducible as
> **fold 2 alone**. Three independent computations agree on the pooled value
> (+0.012, +0.012, +0.015).
>
> What survives: the geometric corrections, the registration verification, and
> the descriptive observations about what the patches look like. What does not:
> any ranking of models, and the claim that a colour baseline beats deep
> features. See `results/20260921_SYNTHESIS.md`.

**Date:** 2026-09-21 · **Capture:** `experiments/20260921_024528_autonomous_avoid_capture`
**Started from the user's placement** at `(33.82, 33.73, 1.23)`.

## 1. The capture is clean

| metric | value |
|---|---|
| IMU | 48240 samples, **333.3 Hz**, 3 missed ticks, Mz band fully resolved |
| pose | 920 rows / 183.8 s = **5.005 Hz**, **0 gaps** — the §6.1 "yielding" signature |
| motion | median **0.867 m/s**, **100 %** of intervals inside [0.3, 1.5] m/s |
| longest unbroken valid run | **183.6 s** (a sample needs ~2.3 s) |
| frames | 154 nadir RGB at ~1.1 s |

Blocked at preflight by 3 dropped IMU ticks; recovered with the §6.2 method —
symlinked shadow dir, `trim_to_clean_segment.py` unmodified — leaving a 60.3 s
clean segment. **Originals verified byte-identical afterwards** (md5 on all three
streams, 154 PNGs still present); only symlinks were relocated.

## 2. Registration is fixed and verified

The drone now flies where the pipeline thinks it is, and the importer now puts
both vehicles in one frame. Verified live at the experiment site before the run:

| convention | error against the Husky fiducial |
|---|---|
| old pipeline | **2.987 m** |
| corrected | **0.457 m** (the fiducial's own bumper-centroid bias) |

Frame-handling fixed in five places, all the same defect — comparing a
Husky-local pose against a Drone-local one:
`drone_follow.py`, **both** station-keeping blocks in
`autonomous_avoid_capture.py`, `record_human_drive.py`,
`import_scripted_capture.py` (the one that corrupted the dataset), and
`resource_dashboard.py`. The capture log confirms it ran live:
`station XY offset (Husky-local -> Drone-local): (-3.00, +0.00) m`.

## 3. The fix exposed a second, deeper flaw: every patch is a photo of the robot

`patches_contain_the_robot.png` — all 15 patches, unretouched. Each one is the
Husky and its shadow, not terrain.

`ml/aerial_features/pipeline.py:206` picks the image **nearest in time** to the
label:

```python
j = int(np.argmin(np.abs(corrected - t)))
```

The label time `t` is when the Husky is **standing on** the patch. So the nearest
frame is exactly the frame in which the robot occludes the ground being labelled.

| measurement | value |
|---|---|
| distance, patch centre → Husky at image time | median **0.37 m**, max 0.48 m |
| patch half-width | 1.0 m |
| samples whose patch contains the robot | **15 / 15** |

This was **hidden by the registration bug**. The old 3 m offset sampled terrain
3 m away from the robot, so the robot never appeared. Two defects were partially
cancelling: patches were of the wrong ground, but at least of ground.

It also matters for interpreting §6.4. The colour ridge (ρ = +0.347) was fitted
on patches that were 3 m off — not on robot images — so that result is unaffected
by this second flaw, but it remains measured through the misregistration.

## 4. The method requires an earlier frame, and the data supports it

Fortin et al.'s design is that the UAV images terrain the UGV is **about to**
cross; the label arrives later, when the UGV crosses it. Nearest-in-time is the
deviation here, not the fix.

For every sample, is there an earlier frame that contains the patch with the
robot clear of it? Requiring the patch fully inside the footprint and the Husky
more than 1.5 m from the patch centre:

| | |
|---|---|
| samples with an un-occluded earlier view | **15 / 15** |
| lead time needed | median **7.7 s** (range 3.9–8.0 s) |
| patch distance from nadir in that frame | 3.4–4.2 m against a 5.77 m half-width |
| Husky distance from patch centre | 3.9–6.8 m |

So this capture is salvageable without re-flying. What has to change is the
association rule, not the data.

## 5. APPLIED — lead-time view selection

`ml/aerial_features/pipeline.py` no longer takes the nearest frame in time. It now
selects, among frames that PRECEDE the label by a lead inside
`[min_image_lead_s, max_image_lead_s]` and in which the robot is at least
`min_robot_clearance_m` from the patch centre, the one whose patch sits nearest
the nadir point — where ground resolution is best and where an error in the
flat-ground assumption or in airframe tilt displaces it least. If that frame's
support does not cover the patch it falls through to the next candidate, and the
chosen `image_lead_s` and `robot_clearance_m` are recorded on every sample.

Rebuilt with `min_image_lead_s = 2.0`, `max_image_lead_s = 12.0`,
`min_robot_clearance_m = 1.5`:

| | before | after |
|---|---|---|
| samples at thr 0.20 | 15 | **15** (none lost to the new constraint) |
| samples at thr 0.25 | 29 | **29** |
| patches containing the robot | **15 / 15** | **0 / 15** |
| image lead | −0.55 … +0.52 s (i.e. contemporaneous) | median **4.39 s** (2.95–8.59) |
| robot clearance | median 0.37 m | median **3.91 m** (min 2.54) |

`patches_after_lead_fix.png` is the same 15 patches after the change: terrain,
with vegetation boundaries visible on several, and no robot.

Test suite: **23 passed**. One guard test asserts that a bad image clock is
rejected with a reason containing `image association`; the new rejection messages
keep that contract rather than the test being changed.

The imagery is still Cesium-blurred — §6.3's resolution finding is unaffected and
remains the standing limitation.

## 5b. Original recommendation (now implemented)

In `ml/aerial_features/pipeline.py`, replace nearest-in-time selection with:
choose the image at `t_img < t` that maximises lead subject to (a) the patch
projecting inside the image support — `aligned_patch` already enforces this and
raises otherwise — and (b) the Husky being at least a configurable clearance
from the patch centre at `t_img`. Surface both as config keys
(`min_image_lead_s`, `min_robot_clearance_m`) and record them in the manifest,
so the choice is explicit rather than incidental.

Sample yield for this run, once imported: 4 at 0.15, **15 at 0.20**, 29 at 0.25 —
in line with the ~21/run the published 167-sample set averaged.

## 6. Status

- Follower running, corrected: true lead 4.29 m against a 5.8 m half-width,
  `SEEN`, yaw aligned, 10.0 m AGL.
- Published `results/20260921_wp5_expanded_dataset/` untouched. It remains
  misregistered by ~3 m and should be rebuilt once the association rule is settled.
- `experiments/20260921_023144_autonomous_avoid_capture` is a complete capture
  recorded before the Husky was positioned; kept with a `PROVENANCE_NOTE.md`.
