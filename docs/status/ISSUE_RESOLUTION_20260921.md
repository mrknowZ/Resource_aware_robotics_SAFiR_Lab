# Issue resolution — 2026-09-21

This is the current entry point, superseding research recommendations in earlier September 21 handoffs and weekly reports. Earlier files and experiment outputs remain preserved. No simulator capture or physical robot command was run during this remediation.

## Implemented and tested

- Cross-validation now stops on failed train/evaluate commands, preserves subprocess logs, refuses existing work/fold directories, checks exact prediction membership/targets/finiteness and verifies patch hashes. Partial folds cannot silently become a pooled result. Existing site/image leakage guards remain enforced; run holdout is not automatically site holdout.
- Every comparison includes an independently computed training-mean constant predictor, records a protocol and source/dataset hashes, and identifies random ResNet initialization. `--resnet-weights` supports an explicit local pretrained state dict and records its hash. No weights were downloaded and no new model advantage is claimed.
- Nadir homographies now include camera X/Y/Z mounting translation in the level-flight model. RGB intrinsics come from Scene ImageType 0 rather than whichever CaptureSettings entry happens to be first. Analytic projection fixtures cover heading changes and the positive-down height correction.
- Scripted imports require historical capture settings, snapshot and hash them, use the same settings for spawn offsets and camera geometry, and cannot label HERCULES data as real. Today's live settings are no longer silently applied to old data.
- Scripted imports no longer assert a shared stepped clock. Without an explicit evidence reference, `clock_mapping_verified` stays false and patch generation refuses the manifest. Raw timestamps are not shifted or manufactured. Pose provenance now describes the actual XYZ translations.
- Capture preflight reports pose continuity, longest gap-free interval and body-height variation alongside IMU checks. This provides evidence for rejecting or investigating a capture, not certification of calibration.
- Historical status/handoff/report entry points now point here and flag retracted model rankings. Statistical/causal overstatements in older synthesis documents are explicitly corrected by this notice.

## New directly checked evidence

Read-only preflight of `experiments/20260921_024528_autonomous_avoid_capture`:
920 poses spanning 183.800088 s, maximum gap 0.202063 s (no gaps over 0.3 s);
48,240 IMU samples spanning 144.729087 s at median 333.3 Hz, with missed ticks.
The streams' different durations do not establish their relative clock mapping;
identity timing cannot be certified from these files. Body Z spans 2.883798 m,
so a fixed plane also needs a measured projection-error budget. Source hashes
were checked unchanged. Full evidence: `experiments/20260921_research_integrity_fixes/`.

This supersedes any claim that previous clean-looking captures are fully synchronized or geometrically validated. Earlier result numbers are preserved but remain exploratory, with these additional unresolved assumptions.

## Open gates and how to close them

| Gate | Required evidence / next action |
| --- | --- |
| Logger timing and historical yield | Recover capture-time settings and timing evidence. Future acquisition must retain sensor timestamps, common monotonic receipt brackets/origin and camera timestamps; estimate rate/offset/uncertainty against spatial error budget. A text assertion or resetting each stream to zero is insufficient. Preserve failed runs. |
| Terrain geometry | Measure camera attitude and ground elevation at the patch, including body-to-ground distance. Validate projected landmarks across the intended terrain. Current planar importer does not model relief or tilted flight. |
| Useful imagery | Inspect robot-free, aligned patches across independently identified terrain boundaries. Validate texture/contrast and repeatable held-out prediction before scaling collection. No invented blur threshold or guarantee that this map supports the task. |
| Model evidence | Use corrected, clock-validated data, independent runs and fixed protocol below. No current robust DINO/ResNet/colour ranking; dataset counts and a successful command do not prove skill. |
| Jackal sensor readiness | Human executes secured stationary preflight and 60-second bag. Verify actual D435/VLP-16 topics, IMU model/rate/filter/bias, single-parent TF and clock relationships. A 50 Hz IMU cannot resolve the original 1–30 Hz band. |
| Field paired dataset | Supply original UAV video, calibrated pose/projection and measured synchronization. Real bag/video-to-patch adapter and field validation remain outstanding; these cannot be inferred from simulator files. |

## Fixed comparison protocol for future accepted datasets

Use run-held-out evaluation only where sites/images/physical patches remain separated; otherwise group by site instead of assigning new fake site IDs. Pick validation runs deterministically before looking at results. Evaluate all models and constant/colour controls on identical accepted samples. Record RMSE, MAE, rank correlation, fold counts, label variance, prediction spread and per-run errors. Seeds 0/1/2 measure training variability, not independent sites. Select hyperparameters using validation data only. Report paired per-run differences and uncertainty before any superiority claim; pooled rank alone is insufficient. Use an explicitly identified pretrained ResNet checkpoint for paper-faithful comparisons, or label scratch training as an adaptation. Freeze terrain, sampling band, alignment tolerance and exclusion criteria before new data collection.

A 30–50-run target is an unvalidated planning estimate. Overlapping nearby label windows do not establish an independent repeatability ceiling. Confidence intervals including zero do not prove equal models or absence of all learnable signal. Nonlinear encoders can create linear separability; earlier claims to the contrary are incorrect. Feature-probe scores do not prove a causal explanation involving DINO pretraining.

## Offline commands

```bash
# Check continuity only; does not validate cross-stream clocks.
python3 scripts/import_scripted_capture.py CAPTURE UNUSED_STAGE UNUSED_OUTPUT \
  --run-id RUN --site-id SITE --split train --max-pose-gap-s 0.3 \
  --label-band-hz 1 30 --preflight-only

# Fresh import; SETTINGS must be the capture-time settings, not today's defaults.
# CLOCK_EVIDENCE must establish the identity clock mapping actually assumed here.
# If streams need a nonidentity mapping, stop: this adapter does not implement it.
python3 scripts/import_scripted_capture.py CAPTURE NEW_STAGE NEW_IMPORT \
  --run-id RUN --site-id SITE --split train --max-pose-gap-s 0.3 \
  --label-band-hz 1 30 --capture-settings SETTINGS --clock-reference CLOCK_EVIDENCE

# Only after dataset acceptance. Fresh output path required; no training ran here.
python3 scripts/loro_cv.py ACCEPTED_DATASET/dataset.json NEW_EVALUATION \
  --metric Mz --epochs 40 --seeds 0 1 2 --ridge --resnet-weights VERIFIED_WEIGHTS
```

Field procedure: [Jackal outdoor capture](../guides/JACKAL_OUTDOOR_CAPTURE.md).
