# Paper methodology audit — 2026-10-12

Source: Fortin et al., arXiv:2409.18253v2, https://arxiv.org/abs/2409.18253v2;
local `literature/UAV-assited-paper.pdf`. Read extracted paper text, inspected rendered pages 4–5
(equations, Table I, Figures 2–4), and checked current source at HEAD `be481b9`.
This is an evidence audit, not a new training experiment. Existing metrics below were inspected in
reports and selected JSON summaries; training, capture integrity and every prediction were not rerun.
Output folder: `results/20261012_paper_methodology_audit/`.

## Finding

BEV is implemented in both simulation and real-data pipelines. A clean BEV-versus-unwarped-front-image
ablation has not been established by the evidence inspected. The paper's primary comparison is
drone patches versus **front-camera patches already projected to BEV**, not BEV versus no BEV.
There are window deviations and a newly identified endpoint inconsistency, but no evidence that one
window fix would recover the paper's reported aerial advantage.

## Read the three distances/windows separately

| Quantity | Paper meaning | Project implication |
|---|---|---|
| 1.5 × 1.5 m | Physical patch, approximately Warthog footprint | Copied to Jackal despite its much smaller footprint; a declared adaptation, not robot-equivalent geometry |
| 0.3 m | Distance between patch centres | Strong overlap; views and overlapping ground must not leak across splits |
| ≤5 m | Camera-to-patch viewing distance used for Table I | Not a 5 m patch, not a 5 s window, not exactly 5 m |
| W = [t−α,t+α] | IMU/power interval spanning patch traversal; duration 2α | Approximately length/speed at steady speed |
| Sliding image window | Overlapping patches at map inference, averaged per pixel | Different operation from the time window used to create labels |

The line under Table I restricts the **UGV** to patches no farther than 5 m to reduce projection blur.
Figure 3 deliberately uses a different experiment: train with ground views up to 10 m and report
Mz error in 1 m distance bins. Its montage shows the same physical terrain from UAV and increasingly
distant UGV views. The 1–2 m bin is an exception attributed to fewer available patches. The UAV mean
lies below all ground bins. Their roughly 6 m conclusion is specific experimental evidence, not a
universal camera cutoff. Figure 4 artificially blurs real aerial images; it is not a robot simulation.

## Methodology, checked against implementation

1. **Collect matched physical experience.** Paper: Warthog, controlled 1.5 m/s, RTK, roof marker,
   100 Hz IMU, 10 Hz battery power, drone roughly 10 m high, diverse forest terrain including high
   vegetation. Jackal: approximately 0.54 m/s, joystick, wheel odometry plus drone tracking, 50 Hz
   IMU, 1 Hz battery power, paired drone imagery on one day. See `docs/field/JACKAL_REFERENCE.md`.
2. **Project the ground view.** Paper: fixed camera extrinsics plus per-frame roll/pitch and a local
   flat-ground assumption. Simulation implements homographies in `ml/aerial_features/front_bev.py`.
   Field code `scripts/field/cut_front_camera_patches.py` projects every ground-square pixel through
   `front_camera_model.camera_pose` and uses `cv2.remap`. Directly resampling a metric patch is BEV;
   a separately saved full BEV image is unnecessary. IMU attitude is included. Field mount is estimated.
3. **Match patch identity and views.** Same physical patch should receive the same label in UAV and
   UGV branches; random view sampling is supported by `scripts/paper_protocol_cv.py`.
   `build_front_session_dataset.py` defaults to a maximum camera distance of 5 m.
4. **Generate labels.** Mz uses log1p of Welch bandpower; field uses 1–20 Hz rather than 1–30 Hz,
   necessarily because 50 Hz sampling has 25 Hz Nyquist. Simulation studies below use 1–15 Hz.
   Equation 3 visibly specifies the roll/pitch-rate norm; our temporal mean of that norm is an
   additional aggregation choice, not fully specified by that equation. Mp is integrated battery
   current × voltage (energy despite the paper's “power” terminology). Motor energy and Mp_sim are
   different targets. Gaussian smoothing exists, but its spatial/time interpretation must be recorded.
5. **Train.** ResNet18 and scalar regression head exist. Our ImageNet preprocessing differs from
   the stated min-max image normalization. Paper reports five-fold CV and a 90/10 training/validation
   division; its text does not adequately specify spatial independence. The old audit's categorical
   claim of a random patch split is stronger than the available text. Our spatial/held-location tests
   answer a stricter question; do not weaken them to match a headline percentage.
6. **Plan and demonstrate.** Metric maps and Dijkstra exist. A real Jackal execution comparison on
   unseen ground is still missing. Simulated Husky drives cannot supply that field evidence.

## Are the label windows wrong?

**Simulation deviation, confirmed in source.** `ml/aerial_features/pipeline.py:window_labels` requires
two cycles of the low band edge. At 1 Hz this requires 2 s, whereas a 1.5 m patch at 0.9 m/s takes
1.67 s. Strict builds rejected most samples, favouring slow passages. The `p15w2` variant uses
`max(patch_length/speed, 2 s)`: at 0.9 m/s the label covers about 1.8 m for a 1.5 m image patch.
That is a real mismatch, already documented in `docs/knowledge_base/data_pipeline.md` (2026-10-02).
The paper's Warthog setting implies about 1 s; it does not impose our two-cycle rule. Do not silently
extend windows or treat a two-cycle threshold as specified by the paper. Welch bin placement also
changes with sample count; longer windows do not automatically reproduce the paper's estimator.

**Field patch pipeline.** `scripts/field/build_trajectory_labels.py` interpolates odometric timestamps
at the beginning and end of each 1.5 m interval and uses their time midpoint and half-duration.
At 0.54 m/s this is about 2.78 s, not the Warthog's 1 s. This is consistent with traversing the chosen
patch, but the patch is much larger relative to the Jackal. Its image centre is the robot position
at the time midpoint; under varying speed that differs from the distance midpoint. Quantifying that
spatial discrepancy in the patch datasets remains open. Shortening to the Jackal footprint would
reduce spatial averaging but worsen low-frequency spectral estimation; it needs an explicit experiment.

**New endpoint inconsistency in raw-image extension.** `scripts/field/raw_image_dataset.py:track_points`
sets tc from the distance midpoint, ta/tb from distances ±0.75 m, then calls the label functions on
`[tc−(tb−ta)/2, tc+(tb−ta)/2]`. Unless speed is constant this is not [ta,tb], although steadiness is
checked on [ta,tb]. Read-only calculation from raw odometry and existing `points.csv`, restricted
to steady points with surface labels:

| Recording | n | Absolute shift median | p95 | maximum |
|---|---:|---:|---:|---:|
| s3r1 | 386 | 0.003751 s | 0.025359 s | 0.050458 s |
| s3r2 | 137 | 0.001879 s | 0.005932 s | 0.011813 s |

Calculation: interpolate tc,ta,tb at s,s−0.75,s+0.75 on unique cumulative odometric distance;
shift = tc−(ta+tb)/2. No signal synthesis, labels changed, or training performed. The mismatch is
small in this subset; its metric impact is unmeasured. Fix by keeping spatial image-centre time
separate from `(ta+tb)/2` for IMU evaluation, preserving old outputs and evaluating sensitivity.

## Actual results (lower RMSE is better)

Paper Table I whole-data UAV/UGV: Mz 0.0539/0.0728, Mω 0.0458/0.0592, Mp 0.0316/0.0374.
These normalized paper numbers are not directly comparable to our native-scale errors or another robot.
The paper reports 21.37% average improvement and 37.35% in vegetation. It supplies real-world evidence,
not a simulated Husky study.

| Our experiment | UAV | UGV BEV | Interpretation |
|---|---:|---:|---|
| Sim rearranged track, ResNet18 Mz, 328 patches | 0.3612 | 0.3942 | 8.4% aerial improvement; CI on difference includes zero |
| Sim strict held-location A/C/D, ResNet18 Mz, 1443 patches | 0.490 | 0.489 | No reliable view difference |
| Same strict sim, DINOv2 Mz | 0.463 | 0.490 | 5.4%; CI includes zero |
| Same strict sim, DINOv3 Mz | 0.450 | 0.477 | 5.8%; CI includes zero |
| Real s3, ResNet18 Mz, 885 paired patches | 0.1700 | 0.1728 | 1.6%; CI −16.2% to +13.3% |
| Real s3, ResNet18 Mω | 0.0308 | 0.0287 | No reliable view difference |
| Real s3, ResNet18 motor energy | 28.3 J | 26.6 J | Front better; this is NOT battery Mp |

Sources: `results/20261001_bev_vs_drone/compare_transfer/view_comparison.json`,
`results/20261002_paper_completion/e1_strict/ACD_r7_tiltreg_lolo/table1/TABLE1.md`,
`results/20261010_s3_front_camera/table1.json` and `TABLE1.md`.
The Oct 1 sim uses 2.5 m patches; later sim uses 1.5 m with the 2 s deviation. They are separate protocols.
An Oct 1 post-hoc registration ≤1 m subset improved the aerial comparison; it is sensitivity evidence,
not the primary result or proof that all registration error was removed.

The sim Fig. 5 study reports 12/12 drives passing capture gates and lower vibration on planned routes,
but highly idealized terrain and shadow errors limit interpretation; its extraordinarily small Mz route
ratios need their original analysis context, not a claim of general field success. Source:
`results/20261002_paper_completion/e4_fig5/RESULTS.md`. No electrical-energy result is validated there.
Real battery-target training now exists (`results/20261012_battery_mp_training/RESULTS.md`):
within-s3 ResNet18 RMSE 49.6 J versus constant 55.7 J, surface oracle 48.8 J; improvements inconclusive.
Thus the Oct 11 statement that battery-target training was absent is now stale; calibration remains open.

## Without BEV versus with BEV

The raw-image extension processes a whole perspective front frame with DINO, then selects and averages
tokens at projected ground locations over multiple frames. It does not warp the front RGB into a BEV
patch first. It still uses camera geometry. Its UAV branch **does rectify a large aerial image** using
GPU grid sampling. Calling the entire extension “no BEV” is inaccurate.

Within s3, front raw-frame-token Mz RMSE is 0.162 (517 points), versus 0.173 in the earlier ResNet18
BEV-patch test (885 patches). These numbers differ in backbone, samples, labels/steadiness, context,
view aggregation and protocol: **they do not measure the causal effect of BEV**. No matched simulation
BEV-on/off result was located. Source: `scripts/field/raw_image_dataset.py`,
`results/20261012_raw_image_dataset/results.json`.

Raw-frame extension R1→R2: Mz drone 0.274, near-front 0.211, constant 0.179 (both image models fail).
Mω drone 0.035 versus front 0.061 and surface 0.071 is encouraging, with paired CI favouring UAV.
R2 is a nearby held-out field on the same day, not broad independent-site validation. Interpret this
alongside the newly found window inconsistency; its sensitivity has not yet been rerun.

## Figure 3 in our project

Real ResNet18 front RMSE by range: 2–3 m 0.171; 3–4 0.174; 4–5 0.179; 5–6 0.184;
6–7 0.186; 7–8 0.185; 8–9 0.222; 9–10 0.289. UAV reference 0.170.
Only 83 and 34 views populate the final two bins; other bins have 636–1679 views. One seed,
repeated views, different patch composition across bins: supportive trend, not an isolated blur effect.
Protocol inspected: `results/20261010_s3_front_camera/fig3_front_all_Mz/protocol.json`.
This used the older estimated mount, not a retroactively updated calibration.

Simulation Region A ResNet18 does NOT reproduce a monotonic distance curve: 0.304 at 1–2 m,
0.266 at 4–5 m, 0.318 at 9–10 m. DINO errors grow more consistently with range.
`results/20261002_paper_completion/e2_distance/regionA_p15/front_Mz/report/DISTANCE_REPORT.md`.
Known simulation flat-plane error can displace patches by metres at long range (knowledge base,
Oct 2). Consequently some degradation is wrong-ground association, not simply image blur.
The paper shares the flat-ground assumption, but that does not prove it suffered our measured error.

## Why the hypotheses are not uniformly supported

* **Fewer occlusions from overhead:** plausible paper mechanism; our campus data lacks the tall
  vegetation/hidden-obstacle distribution needed to test it strongly. BEV cannot reveal hidden ground.
* **More consistent overhead resolution:** supported qualitatively and by field distance trend.
  Our low-resolution upward-tilted D435 and aerial resolution differ from their cameras. The session
  readings document says no UAV advantage is expected at 2–5 m; this is too categorical. Its own
  estimates are front 1.5 cm/row at 2 m but 9.4 cm at 5 m, versus aerial 1.3 cm/pixel. Near range can
  reduce a resolution advantage; it cannot explain away the hypothesis or occlusion effects.
* **Appearance predicts physical response:** visible terrain matters, but speed changes, direction,
  position drift, soil conditions and small bumps confound labels. Existing repeatability analysis
  found close-in-time revisits correlate well; “labels inherently do not repeat” is too strong.
* **Generalization and route benefit:** same-area splits and whole-image context can reward location
  recognition. Sky-control results expose this. Actual unseen-site Jackal route execution is absent.
* **Better backbone fixes the problem:** neither the paper nor our evidence guarantees DINO superiority.
  Registration, targets and held-out evaluation precede architecture ranking.

Not reproducing a hypothesis is a legitimate result. Calibration/window defects need fixing, but a
positive 21.37% result must never become a target used to select favourable preprocessing or splits.

## Next gate

Freeze matched patch IDs, labels, folds, frame identities, distances ≤5 m, backbone and preprocessing;
compare front perspective crops versus front BEV crops and UAV patches on that common set. Treat full
image context as a separate arm. Correct the raw-image time-centre mismatch in a new version and measure
sensitivity. Audit each patch's projected footprint and actual label distance; run a separate fixed-ID
distance ablation, with counts and clustered uncertainty. Choose and document the Jackal patch/window
scale and spectral estimator before training. No simulator, robot motion or training launched here.
