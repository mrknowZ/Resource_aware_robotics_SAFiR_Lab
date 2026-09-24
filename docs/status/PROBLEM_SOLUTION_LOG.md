# Problem & solution log — UAV-assisted terrain awareness reimplementation

Complete record of every defect found and every fix applied, from the first
pilot through 2026-09-23. Written to be used directly as presentation material:
each entry states the problem, why it mattered, the evidence, the fix, and the
proof the fix worked.

Reproducing Fortin et al., *UAV-Assisted Self-Supervised Terrain Awareness for
Off-Road Navigation*, ICRA 2025 ([arXiv 2409.18253](https://arxiv.org/abs/2409.18253)),
in HERCULES (UE 5.2.1 + Cosys-AirSim), extended with a frozen-feature comparison
(DINOv2 / DINOv3) against a ResNet18 baseline.

**The method in one line.** A drone photographs the ground the robot is about to
cross; the robot's IMU measures how rough it actually was; the photograph becomes
the input and the vibration becomes the label, with no human annotation.

---

## A. Geometry and registration

### A1. Every patch was sampled 3 m from the ground it was labelled on

**Problem.** The aerial patch handed to every model was not a picture of the
ground the IMU label came from. It was a picture of ground a median of **3.11 m
away**, with **zero overlap** with the labelled 2 m square, in **167 of 167**
samples.

**Why it mattered.** This invalidates every model result computed before it. The
models were being asked to predict the roughness of one piece of ground from a
photograph of a different piece of ground.

**Root cause.** Not the homography maths, which was correct. `simGetVehiclePose`
is *per-vehicle-origin*: `PawnSimApi::getPose()` calls `toLocalNed`
(`PawnSimApi.cpp:469-476`), which subtracts `local_ned_offset_` — that vehicle's
own spawn point (`NedTransform.cpp:15-19`). With `Husky1` spawned at (0, 0, 0)
and `Drone1` at (3, 0, −1), the two vehicles' logged poses live in **different
coordinate frames**, and nothing in the capture or import path reconciled them.

**Solution.** Read the spawn offsets from `settings.json` and rebase every pose
into one common origin. Applied at **5 independent code sites**:
`scripts/import_scripted_capture.py` (`read_spawn_offsets()` + `rebase_pose_file`),
`scripts/drone_follow.py`, `scripts/autonomous_avoid_capture.py` (two separate
blocks), `scripts/record_human_drive.py`, `scripts/resource_dashboard.py`.

**Proof.** Verified live against the running simulator using the Husky itself as
a fiducial (it resolves far sharper than the ground, so it can be detected
automatically by Laplacian energy). Measured error, `results/20260922_forest_env_check/`:

| | predicted vs detected |
|---|---|
| old pipeline convention | **2.957 m** (365.9 px) |
| corrected convention | **0.271 m** (30.1 px) |

The patch also covered **2.22 m of ground, not the 2.0 m** it claimed.

### A2. Fixing A1 turned every patch into a photograph of the robot

**Problem.** With registration corrected, the patch was now centred exactly where
the robot was — so the robot was **in the patch**, in 15 of 15 samples checked.
The model could have learned to read the robot, not the terrain.

**Solution.** Select the aerial frame by **lead time**, not nearest-in-time:
only frames captured *before* the label window, with the robot clear of the
patch, ranked by how close to nadir the patch sits. Added config keys
`image_context_m`, `min_image_lead_s`, `max_image_lead_s`,
`min_robot_clearance_m` in `ml/aerial_features/pipeline.py`.

**Proof.** Robot-in-patch count went **15/15 → 0/15**.

### A3. The robot clearance was too small — twice

**Problem.** Geometry predicted a 2.0 m clearance would suffice. It clipped the
robot. 2.5 m still clipped corners.

**Why.** The robot is *tall*. Its image footprint is larger than its ground
footprint, because the camera sees its sides as well as its top.

**Solution.** Determined empirically, not analytically: **3.5 m**.

**Lesson for the deck.** A geometric argument about a ground footprint does not
bound the image footprint of a three-dimensional object.

### A4. Coordinate swap in view ranking

**Problem.** I committed `[pose[1], pose[0], 1.0]` instead of
`[pose[0], pose[1], 1.0]` in the view-ranking projection (commit `9f2cf40`).
Patches were still correct — `aligned_patch` used a different path — but the
*ranking* of candidate frames scored mirrored positions.

**Solution.** Corrected, with a regression test
`test_view_ranking_projects_xy_not_yx` so it cannot silently recur.

### A5. Small residual error sources, quantified and accepted

Measured from the logged quaternions at the 167 samples' actual image times, so
these are real measurements, not estimates:

| source | median error | p95 | status |
|---|---|---|---|
| unmodelled drone roll/pitch | 0.036 m (1.8% of patch) | 0.227 m | accepted |
| flat ground-plane assumption | 0.123 m (6% of patch) | 0.563 m | accepted |
| camera mount `Z=+0.1` ignored in `height_m` | ~0.02 m (1% scale) | — | accepted |

Together ≈ **0.15 m median** on a 2 m patch. Eliminated as candidate explanations
for the null result — which is what led to finding A1, the real cause.

---

## B. Clocks and synchronisation

### B1. Three clocks, never reconciled

**Problem.** Images, vehicle state and IMU were each stamped from a different
clock source. Any drift between them silently shifts which patch pairs with which
label — a registration error that no amount of geometry checking would catch.

**Solution.** Every stream put on the **simulator clock**:
`ImageResponse.time_stamp`, `getMultirotorState().timestamp`,
`getCarState().timestamp`, `getImuData().time_stamp`. One `t0_ns` origin written
per capture, plus a `clock_reference.txt` recording it.

**Proof.** Verified live: `kinematics_estimated` vs `simGetVehiclePose` agreed to
**0.000000000 m**; car-state and IMU timestamps were **byte-identical**.

### B2. The IMU logger could not detect its own desynchronisation

**Solution.** Added a startup self-check to `scripts/imu_logger.py` comparing
`getCarState().kinematics_estimated` against `simGetVehiclePose`, aborting the
capture on mismatch. This check later proved its worth — see E3.

---

## C. Statistical validity

> This section is the most important one for the presentation. Four separate
> times, a result looked real and was not.

### C1. The headline result was a single lucky fold

**Problem.** A reported ρ = **+0.347** was measured on **one held-out run**.

**Reality under leave-one-run-out CV** over all 9 runs (`scripts/loro_cv.py`):

| quantity | value |
|---|---|
| pooled out-of-fold ρ | **+0.012** |
| per-fold ρ range | **−0.456 to +0.444** |
| per-fold sd | **0.34** — larger than any effect claimed |
| the +0.347 figure | reproducible as **fold 2 alone** |

No model's 95% confidence interval excluded zero. Three independent computations
agreed on the pooled value (+0.012, +0.012, +0.015).

**Solution.** LORO cross-validation with **pooled** out-of-fold scoring became
the only accepted protocol. The affected document was **retracted in place** with
a banner, not deleted.

### C2. Two cross-validation jobs ran over one output tree

**Problem.** I restarted LORO while the previous job was still alive. Two
processes interleaved over the same output directory; folds 3 and 4 were deleted
mid-write, and the deep models completed only ~2.5 of 9 folds.

**The dangerous part.** The result was **plausible** — ρ = +0.148 — and I nearly
reported it.

**Solution.** Re-ran cleanly from scratch. Process rule: never start a job whose
output tree an existing process may still hold.

### C3. Two "independent runs" were the same drive

**Problem.** The recorder was launched twice by accident. Two concurrent
recorders captured **the same physical drive** and were treated as independent
runs.

**Detection.** Median position difference **0.000 m** at a 42 s offset.

**Solution.** Duplicate-capture detection by position cross-correlation before a
capture is admitted to a dataset.

### C4. A 3426-way search found a "perfect" ordering that was pure chance

**Problem (2026-09-23).** Scanning band width × phase for the alignment that best
recovered the ground-truth surface ordering returned **ρ = +1.000**.

**Why it is nothing.** With 4 surfaces there are only 24 orderings, so a perfect
ordering arises by chance with probability **1/24 = 4.2%** per alignment. Across
3426 alignments, finding one is certain.

**Verification.** 17 of 3426 alignments (**0.5%**) gave a perfect ordering — at
or *below* the chance rate. An earlier fixed alignment had given ρ = **−0.800**.
Neither number is evidence.

**Reported conclusion.** The surface bands are **not recoverable** from Mz.

---

## D. Environment and imagery

### D1. The aerial imagery contains no terrain information at patch scale

**Problem.** The Cesium-tile nadir patches are featureless colour gradients. The
smoothest patch in the dataset (Mz = 0.0000) and the roughest (Mz = 1.3355) are
**visually indistinguishable**.

**Decisive evidence — the resolution ablation.** Patches were box-filtered down
to a single pixel (so 1×1 *is* the whole-patch mean colour) and the same 7-feature
colour ridge was refit:

| patch resolution | pooled LORO ρ |
|---|---|
| 64×64 (native) | +0.012 |
| **1×1 (mean colour only)** | **+0.033** |

**A single average colour predicts at least as well as the entire patch.** There
is no spatial information in these images. Median Laplacian variance: **1.9e-05**.

**Consequence.** This finding *superseded* an earlier recommendation to collect
~19 more minutes of driving. More data cannot help when the input carries no
signal.

### D2. No model beat a constant predictor

| model | RMSE | vs constant |
|---|---|---|
| **constant predictor** | **0.07650** | — |
| DINOv2 (frozen ViT-S/14) | 0.07698 | −0.6% |
| DINOv3 (frozen ViT-S/16) | 0.07766 | −1.5% |
| ResNet18 (random init) | 0.10732 | **−40%** |

What *is* informative: frozen DINO features are ~28% better than a from-scratch
ResNet18 on this sample size — the transfer-learning claim survives even though
the task does not.

### D3. Frozen DINO features are worse than raw pixels at the easiest possible task

**Problem.** A diagnostic probe asked whether DINO features can linearly separate
a *greenness* class — a task colour alone nearly solves.

| feature set | dim | pooled accuracy | pooled AUC |
|---|---|---|---|
| dino3_mean | 384 | 0.587 | **0.644** |
| raw_pixels192 (control) | 192 | 0.826 | **0.872** |
| colour7 (sanity check) | 7 | 0.83 | 0.95 |

**Interpretation.** On this imagery the frozen backbone *destroys* information
that raw pixels retain. Pretrained features are not free.

### D4. The labels themselves are sound — verified, so they could be ruled out

| quantity | value | meaning |
|---|---|---|
| ICC(1) on Mz | **0.087** | 88% of variance is *within* run, not between |
| correlation with speed | ~0.01 | not a speed artefact |
| reproducibility | 2% of sd | measurement is stable |
| attenuation ceiling | **ρ ≥ 0.96** | label noise does not cap prediction |

This mattered: it let the null result be attributed to the imagery rather than
the labels.

### D5. Excitation constraint — terrain that physically cannot produce the label

**Discovery.** A landscape's quad size hard-limits the frequencies it can excite:

> **max excitable frequency = speed / (2 × quad size)**

With the default 1 m quads: 0.87 / 2 = **0.44 Hz** — entirely *below* the 1–30 Hz
band the Mz label integrates. The terrain literally could not produce the signal
being measured.

**Solution.** Rebuilt the landscape at **0.05 m quads** → 8.7 Hz excitable, inside
the band.

### D6. The hand-built validation track ejected the robot

**Problem.** Spawning 1095 individual collision bumps across 12 bands
(`build_validation_track.py`) half-buried them in the band slab. The solver
applied enormous depenetration impulses; speeds reached **±177 m/s** from
t = 12.6 s.

**Note.** The driver itself was perfect for the first 11.6 s — the failure was
the track, not the controller.

**Solution.** Abandoned prop-spawning entirely in favour of a **baked Landscape
heightmap** (`make_landscape_heightmap.py`) generated from CC0 photoscan
displacement maps. Geometry in the terrain surface cannot interpenetrate itself.

### D7. The robot fell through the world — and the cause was not spawn height

**Problem (2026-09-23).** On `/Game/CityMapCalibrated` the Husky fell
continuously — 3294 m below origin at first read, accelerating, then SIGSEGV.

**Apparent cause.** Spawn height. **Actual cause**, measured over RPC:

```
Landscape_0 pose (global NED) = (−73.89, +306.08, +32.90)
```

The landscape is **315 m away horizontally and 33 m above** the Husky's spawn.
The Husky spawns at `PlayerStart`, over the **Cesium tileset, which has no
collision**. No spawn height would have helped — there is nothing underneath at
any altitude.

**Solution.** Teleport both vehicles over the landscape centre (its pivot is its
*corner*, so centre = pivot + extent/2).

**Proof.** The Husky settled in 1 s and held **z = 32.660 unchanged for 14 s**,
speed 0.000.

### D8. The landscape produces a real label signal — but not the intended one

**The good news.** Two independent traverses of the same 32 m line:

| measurement | result |
|---|---|
| **Mz(y) repeatability, run A vs B** | **ρ = +0.993** |
| Mz range | 0.003 → 1.25 (**390×**) |
| Mz vs speed, within run | +0.057 / −0.017 |
| Mz A vs B, speed partialled out | **+0.993** |
| IMU rate | 333.3 Hz, a_z sd 0.85 m/s² |

The label is strongly position-locked and **not** a speed artefact. The Cesium
environment never achieved this. **This was the core blocker, and it is solved.**

**The bad news.** The signal is **not** the surface bands.

| what Mz tracks | ρ |
|---|---|
| **terrain curvature \|d²z/dy²\|** | **+0.856** |
| \|slope dz/dy\| | +0.629 |
| local height roughness | +0.422 |
| terrain height z | −0.120 |

Dominant wavelengths: **25.6 / 12.8 / 5.1 m** — the coarse relief, not the 4 m
surface bands.

**Why the surface texture is invisible.** In *height*, relief is **18.6×** the
detail. A *rigid wheel* would see the opposite (3.55 vs 0.004 m/s²), because
acceleration weights high frequencies. But the Husky's ≈0.33 m tyre **bridges**
the 0.05–0.6 m micro-texture completely. Only relief-scale wavelengths reach the
IMU.

### D9. Unreal halved the landscape resolution on import

**Problem.** The heightmap was baked at 2017² with 0.05 m quads (100.85 m
extent). Unreal imported a **1009-vertex** landscape spanning **50.4 m** — the
pattern compressed 2×, so the intended 8 m surface bands became 4 m and the
finest detail was resampled away.

**Related earlier error.** Landscape size validation used `% 127`; the correct
rule is `% 63 or % 127` (1009 = 16×63 + 1).

### D10. The landscape has no material

**Problem.** The nadir frame shows the **default `WorldGridMaterial` checker**.
All four surface types have identical albedo, so the aerial side carries almost
no appearance signal — the same failure mode as D1, from a different cause.

---

## E. Simulator stability

### E1. LiDAR segfaults on dense foliage

**Problem.** `UnrealLidarSensor::shootLaser` null-dereferences inside its parallel
ray loop (`UnrealLidarSensor.cpp:309`), killing a forest session.

**Solution — deliberately *not* fixed.** Fixing it requires a plugin rebuild, and
a rebuild is exactly what can silently delete the `GFrameCounter` kinematics
guard (E2) — after which captures look healthy and are worthless. Instead:
`scripts/drive_straight_capture.py`, a **LiDAR-free** driver. On a track you laid
out yourself there is nothing to avoid.

### E2. The gyro read exactly zero — the GFrameCounter guard

**Problem.** `updateKinematics` can be reached **twice in one rendered frame**:
once from the pawn's own tick and once from `ASimModeWorldBase::Tick`. The second
call differences the pose *against itself*, so `toAngularVelocity()` sees two
identical orientations and returns exactly **(0,0,0)**. Pose and linear twist
survive because they are absolute reads — which is why the symptom was an
identically-zero gyro on an otherwise healthy IMU.

**Solution.** Run at most once per frame (`PawnSimApi.cpp:558-560`):

```cpp
if (last_kinematics_frame_ == GFrameCounter)
    return;
last_kinematics_frame_ = GFrameCounter;
```

**Standing risk.** This guard lives in the **HERCULES tree, not the research
repo** — it is carried as `simulation/hercules/patches/0001-hercules-local-simulator-fixes.patch`
(46.5 KB, 18 files) and **must be re-verified after any plugin rebuild**.

### E3. Corrupted kinematics, caught by the guard from B2

**Problem (2026-09-23).** Mid-traverse, `getCarState().kinematics_estimated`
froze at position **(0, 0, 0)** with speed **6.28e14 m/s**, while
`simGetVehiclePose` continued to read correctly.

| API | reading |
|---|---|
| `simGetVehiclePose` | (−48.694, 331.280, 33.899) — sane, stationary |
| `getCarState().kinematics_estimated` | (0, 0, 0), speed 6.28e14 |
| disagreement | **336.55 m**, persistent |

**Solution.** A divergence guard in the traverse harness comparing the two APIs
every 0.5 s and aborting the run above 1 m. Both subsequent runs completed with
*"kinematics agreed with pose throughout"*.

**Lesson.** Two independent readings of the same physical quantity are worth the
RPC cost. A single stream cannot detect its own corruption.

---

## F. Process and tooling defects

Small, but each one cost real time — and several recurred.

| # | problem | fix |
|---|---|---|
| F1 | `pgrep -f <pattern>` **matches its own command line** and killed my own shell (exit 144), repeatedly | use explicit PIDs, or `ps -eo … \| grep "[p]attern"` |
| F2 | `ps -eo … -p PID` — **`-e` overrides `-p`**, dumping every process (3 occurrences) | `ps -o … -p PID` (no `-e`) |
| F3 | `&` backgrounds an entire `&&` chain, so later commands lost their variables | literal paths; no shell variables across backgrounded chains |
| F4 | `nohup setsid` loses the working directory → `Blocks.uproject` not found | absolute paths everywhere |
| F5 | `imu_proc.wait(timeout=30)` while the logger ran 604 s → `TimeoutExpired` inside `finally` → **`metadata.json` never written**, capture unusable | write provenance *before* waiting on any child |
| F6 | Shell quoting broke on a commit message containing quotes | `git commit -F <file>` |
| F7 | Read metric keys at the wrong nesting level (they are under `overall.<model>`) | verify JSON structure before indexing |
| F8 | Launched a 150 s capture with no short test; physics blew up and the run was wasted | **always run a 30 s test first** |
| F9 | Started captures before the user had positioned the Husky (**3 occurrences**) | standing rule: no capture until the user says it is placed |
| F10 | Heading-hold sign error (`−kp·err` instead of `+kp·err`) — the robot drove a 17 m arc and the resulting "periodic" Mz was a driving artefact | compare against the already-tested driver before writing a new one |

---

## What holds and what was withdrawn

**Holds.** The geometric corrections and their live verification; the clock
unification; the label-quality analysis; the descriptive observations about what
the patches look like; the imagery-has-no-signal finding; the new landscape's
repeatable Mz signal.

**Withdrawn.** Every ranking of models; the claim that a colour baseline beats
deep features; ρ = +0.347; ρ = +0.148; the ρ = +1.000 band alignment; the
ρ = −0.800 "inverted ordering".

**Standing policy.** No fabricated or fixture data is ever presented as a real
result. The quarantine at `_QUARANTINE_FABRICATED_DATA_20260917/` is retained,
not deleted, and the `zero_variance` / `fixture` / `quarantine` guards remain
active.

---

## Next steps

**Recommended: switch to real data.** The user has drone footage of a real area.
That setup is *easier* than the paper's — they hovered a drone live; the footage
already exists.

1. **Build an orthomosaic** from the footage (WebODM, open source) → one
   georeferenced aerial image.
2. **Drive the UGV over that same ground**, recording IMU + GPS. Manual driving
   is sufficient; no autonomy needed.
3. **Reuse the existing pipeline unchanged** — it already does labels,
   registration, patch extraction, LORO CV. Only the image source changes from
   live nadir frames to a static orthomosaic.
4. **Move from patches to dense prediction.** Feed the whole image to a
   fully-convolutional model that outputs a roughness *map*, with loss applied
   only at pixels the robot actually traversed. Sparse supervision, dense output
   — which is what is operationally wanted: a traversability map for a whole area
   from one photograph.
5. **Online fine-tuning, not RL.** The method is already continual
   self-supervision; the robot generates its own labels forever. RL optimises a
   *policy*; here the policy is fixed and the *perception model* is what should
   improve. Periodic retraining on accumulated traverses is the right mechanism.

**If the simulator path is continued instead**, three fixes are required:
re-import the heightmap at 2017² (D9); move the surface differences to 0.3–2 m
wavelengths the tyre can actually transmit (D8); assign a real material (D10).

**Dataset availability.** No public code or data release exists for Fortin et al.
`fomo.norlab.ulaval.ca` / `norlab-ulaval/fomo-sdk` is NorLab's **multi-season
localization** dataset, a different project — verified, not assumed. The
realistic route is contacting the authors directly.
