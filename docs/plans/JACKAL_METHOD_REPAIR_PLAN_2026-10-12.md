# Jackal methodology repair plan — 2026-10-12

Status: first offline implementation, training and held-out evaluation completed; full plan remains open.
Endpoint/image-centre repair and GPU paired 0.5/1/1.5 m study:
`results/20261012_jackal_patch_repair_v1/ASSESSMENT.md`. 214 common points; 162 initial fits plus
108 validation-guided DINO-head fits. No general BEV benefit, optimal footprint scale or transferable
terrain capability established. Registration and new-data gates remain open.
Basis: `results/20261012_paper_methodology_audit/RESULTS.md`, `docs/field/JACKAL_REFERENCE.md`,
Fortin v2 and the existing closing workplan.

## Patch size and spacing

0.3 m is distance **along the driven path between consecutive patch centres**. It is not camera
distance or a margin around a centre. For straight driving with aligned 1.5 m patches, centres
0.3 m apart give 1.2 m longitudinal overlap (80%). Centres at 2.00, 2.30, 2.60 m correspond to
spans 1.25–2.75, 1.55–3.05, 1.85–3.35 m. Overlapping samples are not independent terrain.

The Jackal reference's 0.42 m length is the chassis box, not the measured full external footprint.
Its listed wheelbase/radius imply approximately 0.458 m longitudinal wheel extent; track/wheel
width imply 0.416 m transverse extent. Bumpers/payload still need checking. Approximately
0.5 × 0.5 m is a reasonable **candidate**, not a proven optimum. Visual context can exceed
robot size. Wheels extend around the robot centre and dynamics persist in time, so even a
footprint-sized crop does not perfectly bound all ground influencing a vibration measurement.

Test 0.5, 1.0 and 1.5 m squares at identical centre positions, initially spaced 0.3 m. Keep common
spatial holdouts; report target variance, repeatability and improvement over each target's own
baseline, not absolute RMSE rankings across changed targets. For a later 0.5 m dense variant,
0.1 m spacing preserves 80% overlap, but adds no independent terrain and needs accurate positioning.

At 0.54 m/s the three lengths take approximately 0.93, 1.85 and 2.78 s. A 0.5 m crossing contains
less than one 1 Hz cycle. Do not silently give it a 2 s label. Keep existing 1.5 m / 1–20 Hz as a
historical control. Short-window Mz is an exploratory sensitivity test. If it is not repeatable,
use longer matched ground segments for Mz and evaluate local angular-rate statistics separately.
A different band or time-domain statistic is a new metric, not paper-equivalent Mz. Higher sample
rate cannot create additional low-frequency cycles in a short interval. Specify Welch segment
length, overlap, detrending and band integration explicitly.
Reference: https://docs.scipy.org/doc/scipy/reference/generated/scipy.signal.welch.html.

## Ordered solutions and evidence required

| Order / problem | Solution | Gate before claiming success |
|---|---|---|
| 1. Endpoint inconsistency | Interpolate endpoint times ta/tb from distance. Keep spatial centre pose separate; use (ta+tb)/2 for IMU computation. Motion checks and labels use exactly [ta,tb]. | Variable-speed/gap checks against direct interval extraction; new version and sensitivity on common IDs. |
| 1. Sim label longer than crop | Keep historical p15w2 results labelled. Either use exact traversal intervals with disclosed spectral limits, or enlarge crop and labelled interval together. | Actual travelled distance, image support, sample counts, PSD settings and terrain/speed-specific rejection counts; do not weaken gates to force acceptance. |
| 1. Jackal scale | Test the three scales above. Separately vary visual context while holding labels fixed if asking about context benefit. | Repeatability and validation-baseline gains; untouched final holdout. Measure full robot footprint before declaring footprint equivalence. |
| 1. Position uncertainty | Start with reliable local s3 pairs; exclude cross-day ~1 m alignment from small-patch claims. New collection needs independently checked markers or validated RTK and start/end clock sync. | Ground checkpoints at every tested range. Proposed pre-score criterion: p95 centre error ≤20% of patch length (10 cm for 0.5 m). This is a proposed project threshold, not a paper rule. |
| 2. Calibration | Measure camera mount using Jackal upright-board protocol and tape; check image/IMU timing. Keep historical calibration versions. | Independent ground-point projections at 2–5 m across attitudes, not only board reprojection fit. Protocol: `docs/field/CHESSBOARD_CAMERA_MOUNT_PROTOCOL.md`. |
| 2. Flat-plane failure | Preserve flat BEV reproduction arm; add separately identified local-plane/depth projection where depth is valid. Flag uncertain ground and canopy. | Same terrain selected across view distances; independent footprint checks; common paired set and coverage reported. |
| 2. Unknown BEV benefit | Perspective front crops versus BEV front crops from the same frames/ground polygon; UAV arm with identical physical labels. Fix model, folds, seeds, resizing, calibration and view counts. Full-frame context is a separate arm. | Paired errors and clustered CIs; disclose/mask extra context in perspective bounding boxes. |
| 2. Figure 3 confounds | Common all-distance model, matched physical patches per distance bin, corresponding UAV baseline, equal-composition sensitivity. | Unique-patch and view counts, multiple seeds, clustered uncertainty and registration error by range. Sparse far bins remain inconclusive. |
| 2. Blur attribution | Separate controlled blur of fixed aerial images from distance/registration studies. | Fixed labels/splits and uncertainty; no tuning to force a monotonic curve. |
| 3. Driving confounds | Steady-window analysis, nearby repeat visits in the same direction. New marked straight lanes; start/stop outside scoring area; record speed. Keep speed conditions separate or declare a speed-conditioned extension. | Within-location repeatability. Keep stop/turn/failure records for trajectory outcomes rather than deleting them. |
| 3. Leakage / location shortcuts | Group all views and revisits of the same ground. Buffer splits for maximum image/label/smoothing/context support. Train-only normalization. | No shared terrain or future test information; constant, surface, position and sky controls. Along-track blocks alone do not handle loops. |
| 3. Battery energy | Use battery V×I, independently validate sensors and clocks, report motor energy separately. Existing 1 Hz data: prioritize longer segments/routes and uncertainty. | Sufficient independent samples and repeatable energy; interpolation is not new information. BMS differences alone are not calibration truth. |
| 3. Frequency band | Keep declared Jackal 1–20 Hz adaptation; use a common band for domain comparisons when meaningful. Higher-rate future recording needs native-rate/anti-alias/timestamp checks. | No claim that resampling 50 Hz recovers 25–30 Hz. Higher rate does not solve short duration. |
| 4. Missing terrain diversity | Paired new-site imagery, varied safe terrain and occlusion examples, matched speeds/directions and repeated traversals. | Verified held-out site and sufficient independent runs; no guaranteed 21.37% gain. |
| 4. Missing real route test | Freeze model and pre-drive survey; prepare baseline and planned routes, independently inspect feasibility; human executes repeated trials. | Measured time, battery energy, Mz/Mω, distance and completion with uncertainty. Sim Husky evidence stays separate. |
| 4. Backbone/protocol attribution | Establish sound ResNet18 comparison, then DINOv2/v3 using the same manifests. Record preprocessing and frozen/fine-tuned choices; separate paper-preprocessing sensitivity. | Paired multiseed results; report ties rather than force a winner. |

## Offline work versus new measurements

Existing recordings support endpoint sensitivity, scale/window audits, matched comparisons, leakage
checks, distance analysis and longer-segment energy. Small-patch claims may remain blocked by geometry.
New measured calibration, trustworthy external positioning, genuinely independent terrain,
higher-rate battery data and physical route execution need new measurements. No automatic robot motion.

Next gate: independently measure ground registration and collect balanced repeated terrain at a new
site. The completed offline study is exploratory; do not select a scale or relax gates from its test scores.
GPU first for projection/extraction/training, verify support and inspect fallback logs.

Output locations: this plan under `docs/plans/`; future versioned data under `datasets/`, evaluations
and RESULTS.md under `results/`, weights under `models/`, recordings under `experiments/`.
