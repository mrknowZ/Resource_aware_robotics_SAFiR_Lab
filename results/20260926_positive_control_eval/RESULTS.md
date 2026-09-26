# Positive-control evaluation: H4, H5, H6 (simulated test track)

**SIMULATION POSITIVE CONTROL.** Spawned rock/gravel props on the Rural Australia map in HERCULES. This is not
evidence about real terrain, real robots or the Jackal field data. It only tests whether the pipeline
(IMU label → aerial patch → model) can learn vibration from images when the roughness is both physically present
and visible from 20 m.

| | |
|---|---|
| Date | 2026-09-26 (E1–E2 by the first workstream-E session, E3–E4 and this write-up by the resumed session) |
| Plan | `docs/plans/POSITIVE_CONTROL_PROGRAM_2026-09-26.md` (H4, H5, H6) |
| Git | evaluation started at `66d4708`; HEAD at the end `6e1749a` (commits in between touch only captures and docs, not `scripts/` or `ml/`). The evaluation scripts are **uncommitted** working-tree changes, listed under "Code" below |
| Simulator | HERCULES, UE 5.4 standalone + Cosys-AirSim, `/Game/RuralAustralia/Maps/RuralAustralia_Example_01`, CPHusky at 0.9 m/s, drone 20 m AGL with a 4 m lead; settings of every capture byte-identical to `simulation/hercules/uav_husky/config/pilot_leader_follower.json` |
| Track | seed 0: fine gravel N15–23, smooth N25–33, coarse rock N35–43 (`results/20260926_test_track/layout.json`). Held-out seed 1, order permuted: coarse rock N15–23, fine gravel N25–33, smooth N35–43 (`results/20260926_test_track_heldout/layout.json`). Strips E2–14 m; lanes E5–11, 1 m apart |
| Hardware / software | RTX PRO 6000 Blackwell; `/home/holetown/ros2_env/bin/python3` (torch 2.10.0+cu128, transformers 5.17.0, numpy 2.2.6); figures `.venv-terrain/bin/python` |
| Weights | ResNet18 ImageNet `models/pretrained/resnet18_imagenet1k_v1.pth` (sha256 `00e583c4…`); DINOv2 ViT-S/14 `~/.cache/aerial_demo/dinov2_vits14_pretrain.pth` (sha256 `b938bf1b…`); DINOv3 ViT-S/16 `facebook/dinov3-vits16-pretrain-lvd1689m`, HF snapshot `114c1379950215c8b35dfcd4e90a5c251dde0d32`, loaded with `HF_HUB_OFFLINE=1` |
| GPU training | only after the held-out captures had finished; the simulator was idle, then stopped by the main session |

## Question

When roughness is physically present and visible at 20 m AGL, does the surface type predict vibration (H4)? Do
image models learn it, and how do ResNet18, DINOv2 and DINOv3 compare with a constant, a colour ridge and a
surface-type oracle (H5)? Do they read the roughness itself, not soil colour, position or speed (H6: train on the
seed-0 track, test on the permuted held-out track)?

## Verdict

| | Verdict | Key number (RMSE − constant, 95 % cluster-bootstrap CI by run) |
|---|---|---|
| **H4** surface type predicts Mz | **PASS** on every dataset variant and on both tracks | primary LORO oracle −0.253 [−0.324, −0.191]; held-out LORO oracle −0.196 [−0.260, −0.130] |
| **H5** image models learn it | **PASS** for ResNet18, DINOv2, DINOv3 on every split; colour ridge beats the constant within the track but by much less | primary LORO: ResNet18 −0.355 [−0.429, −0.290], DINOv2 −0.339 [−0.408, −0.274], DINOv3 −0.314 [−0.379, −0.251], colour ridge −0.123 [−0.166, −0.080] |
| **H5** backbone ranking | **No robust ranking.** Under the fixed protocol ResNet18 ≥ DINOv2 > DINOv3 within the track, but the DINOv3 gap is an optimisation artefact (a linear probe on standardised frozen features makes the three equal), and in the transfer to the held-out track the order reverses (DINOv2/DINOv3 better than ResNet18; within the held-out track ResNet18 is again best) | see "Backbones" |
| **H6** models read roughness, not colour/position | **PASS** for ResNet18, DINOv2, DINOv3; **FAIL** for the colour ridge; a position-only baseline fails as designed | transfer: ResNet18 −0.161 [−0.239, −0.059], DINOv2 −0.187 [−0.269, −0.079], DINOv3 −0.199 [−0.278, −0.102], oracle −0.206 [−0.331, −0.087], colour ridge +0.057 [−0.071, +0.182], position +0.431 [+0.295, +0.578] |

On the new track the image models remove 30–37 % of the constant's RMSE (within the seed-0 track 54–61 %), but
the held-out track is itself harder: trained and tested within it (leave-one-run-out, 5 training runs) they remove
23–40 % and the oracle 33 %. On the identical 135 held-out samples, training on the OTHER track is as good as
training on the same track for DINOv2 (RMSE difference −0.009 [−0.054, +0.030]), better for DINOv3 (−0.076, more
training samples), and worse for ResNet18 (+0.051 [+0.014, +0.095]); the colour ridge collapses (+0.239
[+0.187, +0.300]). In transfer the models no longer beat the oracle (model − oracle +0.007 to +0.045, CIs include 0);
within the seed-0 track they did, entirely through the boundary patches (squared-error gain over the oracle:
boundary −13.6 to −13.9, every other surface ≥ −0.15), which a position-only baseline predicts too. The pipeline
therefore learns vibration from images when the signal exists; this does not turn the earlier Cesium null into a
model failure (there the oracle failed too, i.e. the label was not predictable from surface type).

## Data

Captures (workstream S): seed 0 — 14 valid runs `experiments/20260926_071932_tt_run01_capture` …
`experiments/20260926_073548_tt_run14_capture` (7 north, 7 south; `results/20260926_test_track/`). Held-out —
8 valid runs `experiments/20260926_*_tth_run0{1..8}_capture` plus `…080402_tth_run05_capture_INVALID_stuck_in_coarse_strip_E11`
(excluded; `results/20260926_test_track_heldout/captures.md`).

| Dataset (`datasets/…`) | Gates | Samples | Runs (min/run) | smooth / fine / coarse / boundary | Mz mean ± sd | η² surface / run | Use |
|---|---|---|---|---|---|---|---|
| `20260926_positive_control` (A) | template (yaw 0.2 rad/s, speed var 0.2) | 155 | 14 (2) | 53 / 43 / 6 / 53 | 0.383 ± 0.432 | 0.66 / 0.11 | H4 |
| `20260926_positive_control_clean` (A_clean) | template | 148 | 14 (2) | 53 / 37 / 5 / 53 | 0.359 ± 0.425 | 0.65 / 0.12 | H4, **secondary** H5 |
| `20260926_positive_control_wingates` (B) | window (yaw 1.0, speed var 0.35) | 249 | 14 (9) | 72 / 55 / 32 / 90 | 0.548 ± 0.590 | 0.70 / 0.06 | H4 |
| `20260926_positive_control_wingates_clean` (B_clean) | window | 237 | 14 (8) | 72 / 48 / 27 / 90 | 0.517 ± 0.579 | 0.69 / 0.06 | **primary** H4/H5, H6 training |
| `20260926_positive_control_heldout_wingates` | window (identical builder config) | 142 | 7 (17) | 27 / 40 / 23 / 52 | 0.602 ± 0.529 | 0.66 / 0.13 | H4 held-out |
| `20260926_positive_control_heldout_wingates_clean` | window | 135 | 7 (15) | 22 / 40 / 21 / 52 | 0.615 ± 0.521 | 0.64 / 0.16 | **H6 test** |
| `20260926_positive_control_transfer_wingates_clean` | — | 372 | 21 | merge of the two `_clean` sets above (patches copied) | | | H6 split container |

Per-surface Mz (clean sets): seed 0 smooth 0.016, fine 0.695, coarse 1.653; held-out smooth 0.005, fine 0.719,
coarse 1.423 (`surface_labels.json` of each dataset). Acceptance (`acceptance.json`): A and B fail
`at_least_10_per_run` (A: northbound runs 2–7 samples; B: tt_run03 has 9); held-out passes all checks.
Spearman(Mz, speed) −0.07 (A), −0.21 (B), −0.11 (held-out). Figure: `figures/labels_seed0_vs_heldout.png`.

## Methods

**Dataset build.** `scripts/positive_control_pipeline.py` → `scripts/build_route_dataset.py` (5 m patches, 64 px,
label band 1–15 Hz, clearance 5 m, IMU rebuilt from genuine updates at 100 Hz, height band from each capture),
surface label = strip containing the patch centre, `boundary` within 1 m of a strip edge. Logs:
`<variant>/pipeline_log.md`, `<variant>/logs/`.

**Gate decision (E1).** The template motion gates reject per-5 Hz-step yaw-rate spikes > 0.2 rad/s and speed
variation > 20 %; on rocks the Husky wobbles without turning, so A kept only 6 coarse-rock samples. B relaxes the
two gates only as far as every accepted window still travels 5 m ± 16 % with ≤ 8.6° net heading change (chosen
from motion statistics, not label values; the decision was, however, made after seeing that A lost the rough
windows). B_clean is primary because it is the only seed-0 set with more than a handful of coarse-rock samples;
A_clean is reported as the sensitivity check and gives the same conclusions.

**Exclusion rule (label-blind, identical for both tracks).** `scripts/pc_registration_check.py` finds the Husky's
yellow bumper in every patch-source frame, maps it with the patch's own homography and flags a sample when the
seen Husky lies within the patch square + 1.2 m. Flagged samples are removed by `scripts/pc_exclude_samples.py`
(`exclusions.json` in each `_clean` dataset): seed 0 B 12 (all on rough strips), A 7; held-out 7 (5 smooth,
2 coarse) — all 7 held-out cases confirmed by eye (`figures/heldout_husky_in_patch_flagged.jpg`). Registration
error (fiducial vs pose): seed 0 median 0.37 m, p95 2.42 m, max 2.80 m; held-out median 0.37 m, p95 2.38 m, max 4.55 m
(`registration/`). The error follows drone tilt (level-flight homography); held-out max = first frame of
tth_run04, where the drone was still turning to the route heading (logged drone yaw 55° vs Husky 180°, pose
0.24 s after the frame; drone poses are logged once per frame).

**Models and settings** (identical to `results/20260924_round2_eval_by_run/`: `scripts/loro_cv.py` source sha256
`84e92583…` unchanged). ResNet18 ImageNet-initialised and fine-tuned end-to-end (per-image min–max input
scaling); DINOv2 and DINOv3 frozen, mean-pooled patch tokens at 224 px, MLP head 384-256-64-1 + sigmoid; Adam
lr 5e-5, batch 16, 40 epochs, best checkpoint on the validation run(s); seeds 0, 1, 2 (all splits, including
the strict and transfer splits); metrics on seed-mean predictions. Colour ridge `scripts/colour_ridge_baseline.py`.
Constant = mean Mz of the fold's training runs. **Oracle** = training-run mean Mz of the sample's surface
(4 classes incl. boundary; in the H4 table trained on all other runs, in the model tables on exactly the models'
training runs, i.e. without the validation run). **Position** (new) = training-run mean Mz of samples within 1 m northing, no image
and no surface label — what a model that memorised "where on the track" would score.

**Splits.** (1) LORO (`loro_cv.py`: test one run, validation next sorted run). (2) **Strict spatial split**
`splits/lane_block_folds.json` (fixed before training): west lanes (runs 02 05 07 11 12 14) vs east lanes
(03 04 06 08 09), runs 01 10 13 in the E 7.5–9.5 m buffer never used; closest train/test lane gap ≥ 2.2 m.
Justification: with 5 m patches and 1 m lanes, a LORO test patch shares a median 87 % of its ground with some
training patch; lane-block cuts this to 39 % (p90 50 %; `splits/patch_overlap.json`, `scripts/pc_patch_overlap.py`).
Zero overlap is impossible on a 9 m-wide lane set with 5 m patches. (3) Direction split (train one direction,
test the other). (4) **Transfer** `splits/transfer_folds.json` (fixed before training): train seed-0 runs 01–12,
validate 13 + 14, test all 7 held-out runs. `scripts/split_cv.py` runs the same trainers and checks as
`loro_cv.py`.

**Statistics.** `scripts/bootstrap_eval.py --dataset` and `scripts/pc_eval_report.py`: cluster bootstrap by run,
5000 resamples, percentile 95 % CIs, for model − constant and paired model − model (same resamples). Pooled ρ is
reported only in the sub-reports: under LORO the constant is not a single value (primary pooled ρ of the
constant −0.065), so ρ is biased there; RMSE/MAE against the constant is the headline.

## Results

### H4 — surface-type oracle vs constant (LORO, oracle trained on all other runs; `<variant>/oracle/`)

| Dataset | n / runs | oracle RMSE | constant RMSE | RMSE − constant [95 % CI] | MAE − constant [95 % CI] |
|---|---|---|---|---|---|
| A | 155 / 14 | 0.262 | 0.436 | −0.175 [−0.245, −0.130] | −0.209 [−0.254, −0.173] |
| A_clean | 148 / 14 | 0.262 | 0.430 | −0.168 [−0.242, −0.121] | −0.201 [−0.249, −0.163] |
| B | 249 / 14 | 0.327 | 0.592 | −0.266 [−0.323, −0.213] | −0.280 [−0.322, −0.240] |
| **B_clean (primary)** | 237 / 14 | 0.328 | 0.581 | **−0.253 [−0.324, −0.191]** | −0.269 [−0.321, −0.223] |
| held-out | 142 / 7 | 0.336 | 0.541 | −0.205 [−0.269, −0.137] | −0.189 [−0.238, −0.141] |
| held-out_clean | 135 / 7 | 0.342 | 0.537 | −0.196 [−0.260, −0.130] | −0.175 [−0.220, −0.125] |

Surface class explains 64–70 % of the Mz variance, run identity 6–16 % (table above). Contrast: on Cesium round 2
the same oracle gave +0.0015 [−0.017, +0.040].

### H5 and H6 — all predictors, all splits (RMSE − constant [95 % CI]; seed-mean predictions)

| Split (test samples) | const RMSE | oracle | position | ResNet18 | DINOv2 | DINOv3 | colour ridge |
|---|---|---|---|---|---|---|---|
| **LORO primary B_clean** (237, 14 runs) | 0.580 | −0.253 [−0.324, −0.191] | −0.380 [−0.451, −0.315] | **−0.355 [−0.429, −0.290]** | **−0.339 [−0.408, −0.274]** | **−0.314 [−0.379, −0.251]** | −0.123 [−0.166, −0.080] |
| LORO secondary A_clean (148, 14) | 0.429 | −0.168 [−0.242, −0.121] | −0.268 [−0.334, −0.214] | −0.224 [−0.281, −0.183] | −0.203 [−0.264, −0.153] | −0.133 [−0.165, −0.103] | −0.089 [−0.125, −0.065] |
| **Lane-block strict** (187, 11 runs, 2 folds) | 0.569 | −0.237 [−0.306, −0.182] | −0.304 [−0.374, −0.230] | **−0.308 [−0.372, −0.256]** | **−0.282 [−0.347, −0.228]** | **−0.134 [−0.168, −0.099]** | −0.058 [−0.083, −0.033] |
| Direction (237, 14, 2 folds) | 0.585 | −0.232 [−0.305, −0.166] | −0.229 [−0.273, −0.181] | −0.308 [−0.378, −0.245] | −0.302 [−0.367, −0.244] | −0.184 [−0.238, −0.135] | −0.058 [−0.084, −0.026] |
| **H6 transfer** seed 0 → held-out (135, 7 runs) | 0.533 | −0.206 [−0.331, −0.087] | **+0.431 [+0.295, +0.578]** | **−0.161 [−0.239, −0.059]** | **−0.187 [−0.269, −0.079]** | **−0.199 [−0.278, −0.102]** | **+0.057 [−0.071, +0.182]** |

Absolute RMSE / MAE:

| Split | oracle | position | ResNet18 | DINOv2 | DINOv3 | colour ridge | constant |
|---|---|---|---|---|---|---|---|
| LORO primary | 0.327 / 0.208 | 0.200 / 0.129 | 0.225 / 0.150 | 0.241 / 0.176 | 0.266 / 0.213 | 0.458 / 0.344 | 0.580 / 0.475 |
| Lane-block | 0.332 / 0.206 | 0.265 / 0.159 | 0.261 / 0.189 | 0.287 / 0.226 | 0.435 / 0.366 | 0.511 / 0.409 | 0.569 / 0.467 |
| Direction | 0.353 / 0.225 | 0.356 / 0.219 | 0.277 / 0.201 | 0.282 / 0.218 | 0.401 / 0.347 | 0.527 / 0.427 | 0.585 / 0.479 |
| Transfer | 0.327 / 0.237 | 0.964 / 0.828 | 0.372 / 0.272 | 0.346 / 0.261 | 0.334 / 0.262 | 0.590 / 0.485 | 0.533 / 0.409 |

MAE − constant gives the same picture (all image-model CIs below zero on every split; e.g. transfer ResNet18
−0.137 [−0.210, −0.058], DINOv2 −0.148 [−0.217, −0.080], DINOv3 −0.147 [−0.213, −0.083], colour ridge +0.075
[−0.048, +0.199]). Full tables per split: `<split>/REPORT.md`, `report.json`, `BOOTSTRAP.md`. Figure:
`figures/forest_all_splits.png`; scatter plots `figures/scatter_loro_primary.png`,
`figures/scatter_transfer_seed0_to_heldout.png`.

**Registration sensitivity** (same predictions, only samples whose source frame has fiducial error ≤ 1 m):
primary LORO 195/237 samples, ResNet18 −0.402 [−0.458, −0.344], DINOv2 −0.374, DINOv3 −0.346, oracle −0.259;
transfer 114/135, ResNet18 −0.178 [−0.257, −0.079], DINOv2 −0.204 [−0.299, −0.080], DINOv3 −0.213 [−0.292, −0.111],
colour ridge +0.034 [−0.086, +0.159]. Conclusions unchanged; errors are slightly smaller on well-registered frames.

### Per surface (mean prediction; RMSE − constant [95 % CI])

Primary LORO:

| surface | n | mean Mz | oracle | ResNet18 | DINOv2 | DINOv3 | colour ridge |
|---|---|---|---|---|---|---|---|
| smooth | 72 | 0.016 | 0.02; −0.491 | 0.09; −0.396 [−0.421, −0.369] | 0.12; −0.379 [−0.399, −0.358] | 0.19; −0.319 [−0.343, −0.294] | 0.23; −0.125 [−0.220, −0.038] |
| fine gravel | 48 | 0.695 | 0.70; −0.064 | 0.71; −0.067 [−0.136, +0.004] | 0.70; −0.011 [−0.087, +0.066] | 0.72; −0.003 [−0.060, +0.056] | 0.73; −0.038 [−0.133, +0.045] |
| coarse rock | 27 | 1.653 | 1.65; −0.875 | 1.55; −0.884 [−0.960, −0.779] | 1.54; −0.875 [−0.959, −0.781] | 1.47; −0.800 [−0.894, −0.665] | 0.91; −0.339 [−0.440, −0.272] |
| boundary | 90 | 0.481 | 0.48; −0.001 | 0.44; −0.203 [−0.259, −0.139] | 0.46; −0.199 [−0.252, −0.142] | 0.47; −0.197 [−0.245, −0.145] | 0.47; −0.035 [−0.120, +0.059] |

H6 transfer (held-out strips; the position column shows what "where on the track" would predict):

| surface (held-out location) | n | mean Mz | oracle | position | ResNet18 | DINOv2 | DINOv3 | colour ridge |
|---|---|---|---|---|---|---|---|---|
| smooth (N35–43, where seed-0 coarse was) | 22 | 0.005 | 0.02 | **1.65** | 0.08; −0.387 [−0.445, −0.338] | 0.14; −0.361 [−0.393, −0.335] | 0.21; −0.287 [−0.326, −0.261] | **−0.50**; +0.115 [−0.049, +0.282] |
| fine gravel (N25–33, where smooth was) | 40 | 0.719 | 0.68 | **0.02** | 0.93; +0.034 [−0.133, +0.198] | 0.63; +0.015 [−0.064, +0.083] | 0.67; −0.007 [−0.050, +0.048] | 1.23; +0.326 [+0.075, +0.537] |
| coarse rock (N15–23, redder soil where fine gravel was) | 21 | 1.423 | 1.65 | **0.67** | 1.08; −0.421 [−0.536, −0.229] | 1.39; −0.481 [−0.731, −0.095] | 1.30; −0.476 [−0.668, −0.124] | 0.94; −0.327 [−0.468, −0.254] |
| boundary | 52 | 0.466 | 0.48 | 0.50 | 0.56; −0.021 [−0.075, +0.034] | 0.46; −0.042 [−0.120, +0.037] | 0.50; −0.083 [−0.121, −0.037] | 0.59; +0.127 [+0.039, +0.209] |

The image models follow the new strip order (smooth low, coarse high on the redder soil), which colour or
position could not produce. Within a surface they rank samples poorly (within-surface ρ for fine gravel and
coarse rock −0.24 to +0.52, mostly near 0; `REPORT.md`): they recognise the surface type, and on boundary patches
the fraction of it, rather than grading roughness inside a strip. ResNet18 over-predicts the held-out fine gravel
(0.93 vs 0.72) and under-predicts the held-out coarse rock (1.08 vs 1.42).

### Transfer vs training on the held-out track itself (same 135 test samples)

`H_heldout_window_gates_clean/loro_models/` (LORO within the held-out track, 7 folds, 3 seeds, same protocol; 5
training runs ≈ 95 samples per fold) vs the transfer (12 seed-0 training runs, 199 samples). Paired cluster
bootstrap by run, `scripts/pc_compare_evals.py` → `T_transfer_seed0_to_heldout/transfer_vs_within_heldout.json`.

| Model | RMSE transfer | RMSE within held-out | transfer − within [95 % CI] | within held-out: RMSE − const [95 % CI] |
|---|---|---|---|---|
| ResNet18 | 0.372 | 0.321 | +0.051 [+0.014, +0.095] | −0.210 [−0.244, −0.169] |
| DINOv2 | 0.346 | 0.355 | −0.009 [−0.054, +0.030] | −0.177 [−0.227, −0.121] |
| DINOv3 | 0.334 | 0.410 | −0.076 [−0.113, −0.030] | −0.121 [−0.147, −0.089] |
| colour ridge | 0.590 | 0.351 | **+0.239 [+0.187, +0.300]** | −0.180 [−0.260, −0.083] |
| constant | 0.533 | 0.531 | +0.001 [−0.038, +0.028] | — |
| oracle | 0.327 | 0.355 | (not bootstrapped) | −0.176 [−0.246, −0.105] |
| position | 0.964 | 0.327 | (not bootstrapped) | −0.205 [−0.285, −0.093] |

Within one track the colour ridge and the position baseline are as good as the oracle; across tracks both
collapse, the image models do not. This is the clearest evidence that the image models use the visible roughness
and the colour ridge used soil colour. The training sets differ in size (5 vs 12 runs), so the DINOv3 gain from
transfer is mostly more training data for its slowly-converging head (see "Backbones").

### Spatial leakage

| Split | median max ground overlap of a test patch with a training patch | ResNet18 / DINOv2 RMSE − const | position RMSE − const |
|---|---|---|---|
| LORO | 0.87 (81 % of test patches ≥ 0.8) | −0.355 / −0.339 | −0.380 |
| Direction | 0.80 | −0.308 / −0.302 | −0.229 |
| Lane-block | 0.39 (p90 0.50; 0 % ≥ 0.8) | −0.308 / −0.282 | −0.304 |
| Transfer | 0.91 geometrically, but the ground carries a different surface | −0.161 / −0.187 | **+0.431** |

Removing most of the lateral overlap costs ResNet18/DINOv2 little (−0.355 → −0.308; different test samples and a
smaller training set of 4–5 runs), so shared pixels between neighbouring lanes are not what the models use. But
within one track a position-only predictor matches or beats the models under LORO and lane-block (it is weaker
only in the direction split, −0.229 vs −0.308; mainly on coarse rock, cause not investigated),
so no within-track split can separate "reads roughness" from "knows where it is". Only the permuted track can, and there position fails while the image models
hold. The lane-block DINOv3 drop (−0.134) is the under-training effect below (fewer training samples → fewer
optimiser steps), not leakage: its linear probe gives −0.219 [−0.281, −0.171] on the same folds.

### Backbones (paired differences, RMSE(m1) − RMSE(m2) [95 % CI], same cluster resamples)

| Split | ResNet18 − DINOv2 | ResNet18 − DINOv3 | DINOv2 − DINOv3 | ResNet18 − oracle | DINOv2 − oracle | DINOv3 − oracle |
|---|---|---|---|---|---|---|
| LORO primary | −0.016 [−0.034, +0.000] | −0.041 [−0.057, −0.029] | −0.025 [−0.038, −0.015] | −0.102 [−0.132, −0.067] | −0.086 [−0.117, −0.052] | −0.061 [−0.092, −0.024] |
| LORO secondary A_clean | −0.022 [−0.044, −0.001] | −0.091 [−0.122, −0.067] | −0.069 [−0.104, −0.044] | −0.056 [−0.076, −0.025] | −0.034 [−0.061, +0.003] | +0.035 [+0.005, +0.088] |
| Lane-block | −0.026 [−0.054, −0.003] | −0.174 [−0.227, −0.134] | −0.148 [−0.200, −0.108] | −0.071 [−0.096, −0.038] | −0.045 [−0.074, −0.010] | +0.103 [+0.059, +0.159] |
| Direction | −0.006 [−0.025, +0.012] | −0.124 [−0.148, −0.100] | −0.118 [−0.139, −0.098] | −0.076 [−0.099, −0.051] | −0.071 [−0.096, −0.041] | +0.048 [+0.016, +0.084] |
| LORO within held-out | −0.033 [−0.073, −0.006] | −0.089 [−0.119, −0.067] | −0.056 [−0.091, −0.011] | −0.034 [−0.099, +0.015] | −0.001 [−0.027, +0.022] | +0.055 [−0.011, +0.106] |
| **Transfer** | **+0.026 [+0.006, +0.050]** | **+0.038 [+0.013, +0.063]** | +0.012 [−0.019, +0.035] | +0.045 [−0.017, +0.108] | +0.019 [−0.045, +0.084] | +0.007 [−0.058, +0.069] |

**DINOv3 is under-trained by the fixed protocol.** Its head is still improving at epoch 40 (lane-block fold 0:
train MSE 0.044 vs DINOv2 0.0086, `*_tr/training.json`) because the HF DINOv3 pooled features have ~6× smaller
spread (mean per-dimension sd 0.136 vs 0.835; mean L2 norm 7.1 vs 37.4) and the head input is not standardised.
The gap grows as training sets shrink (A_clean, lane-block, direction). Diagnostic
`scripts/pc_linear_probe.py` (frozen pooled features, standardised on the training runs, closed-form ridge with the
penalty chosen on the validation run only — not the H5 protocol):

| Linear probe, RMSE − constant [95 % CI] | ResNet18 (frozen, ImageNet) | DINOv2 | DINOv3 |
|---|---|---|---|
| LORO primary (`B_window_gates_clean/linear_probe_loro/`) | −0.327 [−0.394, −0.267] | −0.320 [−0.386, −0.257] | −0.320 [−0.393, −0.252] |
| Lane-block (`…/linear_probe_lane_block/`) | −0.267 [−0.332, −0.214] | −0.274 [−0.342, −0.222] | −0.219 [−0.281, −0.171] |
| Transfer (`T_transfer_linear_probe/`) | −0.171 [−0.267, −0.047] | −0.198 [−0.282, −0.092] | −0.194 [−0.273, −0.095] |

So the within-track "ResNet18 > DINOv2 > DINOv3" order reflects fine-tuning versus frozen heads and the head's
optimisation, not feature quality; on the new track the frozen DINO models transfer slightly better than the
fine-tuned ResNet18 (+0.026 and +0.038 RMSE, CIs exclude 0), but that is one held-out realisation of one site.

### Genuine IMU update rates (check.json `imu_updates_per_s`, identical in the builder's `imu_derivation`)

| | northbound | southbound |
|---|---|---|
| seed 0 (14 runs) | 64.9–66.2 /s | 59.8–60.5 /s |
| held-out (7 runs used) | 62.7–63.5 /s (excluded tth_run01: 60.9) | 60.6–61.3 /s |

Held-out northbound runs update ~2.5 /s less often than seed-0 northbound runs; southbound is unchanged. All rates
give a Nyquist ≥ 30 Hz, above the 15 Hz label band. Direction-linked label differences exist on both tracks but
do not agree in sign (fine gravel: seed 0 N 0.83 vs S 0.66; held-out N 0.69 vs S 0.75), so the rate shift does
not explain the transfer result.

## Exclusions

- `…080402_tth_run05_capture_INVALID_stuck_in_coarse_strip_E11`: Husky stuck in coarse rock (capture gates FAIL).
- **tth_run01** (gates PASS): blocked by the dataset builder's preflight — one 56 ms gap in genuine IMU updates at
  t ≈ 16.9 s exceeds the 50 ms bridge limit, so the whole run is rejected. Same rule for all runs (no seed-0 gap
  > 38 ms); not worked around. 7 held-out runs remain (plan requires ≥ 6).
- Husky-in-patch samples: 12 (B), 7 (A), 7 (held-out), by the rule above.
- Runs 01, 10, 13 are unused in the lane-block split (buffer); runs 13 and 14 are validation-only in the transfer.

## Limitations

- Simulation, one site, spawned props, three strongly different treatments (Mz ≈ 0.01 / 0.7 / 1.5). This is an easy
  positive control; it shows the pipeline can learn when the signal exists, nothing about subtler real terrain.
- One held-out realisation (7 runs, 1 fold); the transfer CIs are wide (e.g. oracle [−0.331, −0.087]).
- Models discriminate surfaces but barely rank within one; their within-track gain over the oracle comes entirely
  from boundary patches, where a position baseline does as well.
- Route design: runs start 1.5 m before the first strip, so the first strip in each direction is under-sampled
  (seed-0 southbound coarse 6 samples, held-out northbound coarse 3).
- Gate relaxation (B) was decided after seeing that the template gates dropped rough windows; the thresholds were
  set from motion statistics, and A_clean (template gates) gives the same conclusions.
- Registration error up to ~2.4 m (p95) from drone tilt; the ≤ 1 m subset gives the same conclusions. The level-
  flight homography is not fixed.
- ResNet18 is fine-tuned, DINO backbones are frozen (paper design); the DINOv3 head is under-trained by the fixed
  protocol. No backbone-superiority claim is supported.
- Pooled ρ under LORO/2-fold splits is biased by the fold-varying constant; not used as a headline. The
  BOOTSTRAP.md footnote about the constant's ρ does not apply to the single-fold transfer (constant ρ undefined).
- The transfer constant is the seed-0 training mean (0.506) while the held-out mean is 0.615; this costs the
  constant ~0.012 RMSE (0.533 vs the held-out sd 0.521) — too small to change any verdict.

## Problems found (knowledge-base-ready; logged in `docs/knowledge_base/`)

1. Template motion gates reject rough-terrain windows (wobble ≠ turning) — `data_pipeline.md` (E1).
2. Route starts too close to the first strip; first strip under-sampled in each direction — `data_pipeline.md`.
3. Drone tilt misregisters patches by ~2–3 m at 20 m AGL; the Husky enters patches, a shortcut feature (seed 0: all
   on rough strips; held-out: mostly smooth) — `data_pipeline.md`; held-out frame with 4.55 m error while the drone
   was still yawing (this file).
4. One 56 ms IMU-update gap blocks a whole run at preflight (tth_run01) — `data_pipeline.md`.
5. Within-track splits cannot detect a position shortcut; position baseline matches the models; a permuted track
   is required; colour ridge fails to transfer and extrapolates to negative Mz — `evaluation.md`.
6. DINOv3 under-trained by the fixed head protocol (feature scale ~6× smaller) — `evaluation.md`.
7. `bootstrap_eval.py` crashed on a single-fold split (constant ρ all NaN); `pc_eval_report.py` NaN in JSON — fixed,
   `evaluation.md`.
8. `split_cv.py` per-fold print showed the constant's VALUE next to the models' ρ as if it were a ρ — print fixed.
9. Genuine IMU update rate depends on direction and differs slightly between capture sessions (northbound 65.7 vs
   63.2 /s) — `data_pipeline.md` (direction) and this file (session).

## Code (uncommitted working tree; all backward compatible)

- `scripts/build_route_dataset.py --gate-override KEY=VALUE`; `scripts/positive_control_pipeline.py
  --results-name`, `--gate-override` (E1, first session). Defaults unchanged.
- `scripts/bootstrap_eval.py --dataset` (cluster by the sample's own run for multi-run folds); `ci()` returns NaN
  instead of crashing on an empty interval.
- New: `scripts/pc_registration_check.py`, `pc_exclude_samples.py`, `pc_contact_sheet.py`, `pc_merge_datasets.py`,
  `split_cv.py`, `pc_eval_report.py` (oracle, position baseline, per-surface, registration subset, paired model
  differences), `pc_figures.py`, `pc_linear_probe.py` (diagnostic), `pc_patch_overlap.py`, `pc_compare_evals.py`
  (paired comparison of two evaluations of the same samples).

## Folder contents (`results/20260926_positive_control_eval/`)

| Path | What |
|---|---|
| `STATUS.md` | step log of both sessions |
| `A_default_gates/`, `A_default_gates_clean/`, `B_window_gates/`, `B_window_gates_clean/`, `H_heldout_window_gates/`, `H_heldout_window_gates_clean/` | per dataset: `pipeline_log.md`, `oracle/` (H4) |
| `B_window_gates_clean/loro_models/` | primary LORO (14 folds × 3 models × 3 seeds + ridge): `loro_summary.json`, `protocol.json`, `BOOTSTRAP.md`, `REPORT.md`, `report.json` |
| `A_default_gates_clean/loro_models/` | secondary LORO |
| `B_window_gates_clean/split_lane_block/`, `split_direction/` | strict and direction splits (`split_summary.json`, reports) |
| `T_transfer_seed0_to_heldout/` | H6 transfer |
| `B_window_gates_clean/linear_probe_*`, `T_transfer_linear_probe/` | linear-probe diagnostic |
| `H_heldout_window_gates_clean/loro_models/` | LORO within the held-out track (7 folds × 3 models × 3 seeds + ridge); compared with the transfer in `T_transfer_seed0_to_heldout/transfer_vs_within_heldout.json` |
| `registration/` | fiducial checks (seed 0 A, B; held-out) |
| `splits/` | fold definitions fixed before training, `README.md`, `patch_overlap.json` |
| `figures/` | all figures (< 500 KB each) |
| `*.log` next to each evaluation folder | stdout of the run |

**Git note:** the `fold_*` subfolders hold copied patches and per-seed checkpoints (`*_tr/best.pt`), 5.3 GB in total
(`B_window_gates_clean/` 2.4 GB, `A_default_gates_clean/` 1.9 GB, `H_heldout_window_gates_clean/` 0.9 GB,
`T_transfer_seed0_to_heldout/` 0.14 GB) — local only, never commit them. Commit the `*.md`, `*summary*.json`,
`report.json`, `protocol.json`, `transfer_vs_within_heldout.json`, `probe_*.json`, `splits/`, `registration/` and `figures/`.
