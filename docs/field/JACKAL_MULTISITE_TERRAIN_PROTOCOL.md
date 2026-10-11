# Jackal independent-site terrain test — preregistration template

Prepared 2026-10-10 EDT from `docs/field/PAPER_INPUTS_OUTPUTS.md`, `docs/plans/JACKAL_OUTDOOR_SESSION2_PROTOCOL_2026-10-01.md`, and the failed R1→R2 Mz transfer in `results/20261008_jackal_s3_drone_patches/v3_r1_to_r2_Mz/GATE_REPORT.md` (`main` at `7f69231`). **Protocol only: no new data have been collected or evaluated.** A human operator owns site choice, driving, UAV flight and safety decisions. Do not treat this document as authorization for robot motion.

## Question and frozen decisions

Can surface appearance/type predict `Mz = ln(1 + P_1–20Hz(a_z))` on a spatially independent Jackal route at matched speed? A secondary question is whether imagery predicts anything beyond training-fold surface averages. The 50 Hz raw IMU does not support the paper's 1–30 Hz upper band. Primary evaluation is at approximately 0.54 m/s, matching existing sessions. Other speeds are separate strata; do not pool them without a registered speed-dependent model.

Before visiting a new site, record the chosen regions, surfaces, expected run IDs, primary test region(s), exclusion rules, minimum independent groups and bootstrap unit in a dated copy of this protocol. Save it with Git SHA before reading new outcome labels. Keep old S1/S2/S3 results as development evidence; a truly fresh site must be untouched by model, threshold and feature tuning. If a site is unsuitable or unavailable, mark the gate INCONCLUSIVE, not PASS.

## Design and metadata

- Aim for **at least 2–3 spatially independent regions** where practical, with each target surface represented in more than one region. Avoid an arrangement in which one surface occurs only at one site. Use separate days if feasible, but record day and weather so their effects can be analyzed. Revisit a repeated surface in a second region.
- On each accessible strip, aim for at least three full passes **each direction** over a taped 20–50 m lane at approximately 0.54 m/s. Randomize or alternate surface order; record any unavoidable order constraint. Begin/end each pass at marked cones and mark 5 m intervals. Keep turns and stops in the raw bag; flag them separately for the terrain-only straight-pass analysis.
- Record two minutes parked with motors on at start and end, with camera and LiDAR running. Record payload, tyres, battery, camera mount config/version, IMU and LiDAR configuration, operator, UTC and weather. Do not change the robot or sensor mounting between comparison runs without a new `configuration_id`.
- Assign unique `session_id`, `site_id`, `region_id`, `lane_id`, `run_id`, `direction`, `surface`, `speed_target_m_s`, `t_start_utc`, `t_end_utc`, taped lane length and notes **before analysis**. The blank record is `config/field/multisite_passes_TEMPLATE.csv`. Operator surface labels and transitions must be documented; uncertain boundaries become `transition` and are excluded from the primary surface gate under a rule fixed before outcomes are read.
- Record both drone and front imagery when safe and available. If a UAV cannot fly, the run may contribute to the **surface→Mz** test but not an aerial-image claim. Keep the domain and missing modality explicit.

## Stationary preflight and recording, executed by the human operator

Review `docs/field/PAPER_INPUTS_OUTPUTS.md` and the project safety rules with the operator. Confirm clear test area, physical e-stop function, charged controller and spare cable, safe bystanders/obstacles, and available storage. Use existing robot drivers; do not modify motor safety settings. Use the session-3 topic list in `experiments/20261007_jackal_outdoor_s3/robot_scripts/record_s3.sh` as the recorder reference, with its best-effort `/j100_0751/tf` QoS override. A new bag name must identify the new session and site; do not overwrite a bag. A short stationary test bag must show actual messages, not merely listed topics.

Required streams and target checks: raw and orientation IMU approximately 50 Hz without >0.1 s gaps; compressed D435 colour approximately 30 Hz and `camera_info`; VLP-16 packets approximately 10 Hz (or verified converted points); `platform/odom` approximately 50 Hz; command/joystick, motor feedback approximately 50 Hz; MCU power/BMS approximately 1 Hz; GNSS fix/time reference; dynamic `/j100_0751/tf` and `tf_static`; diagnostics and e-stop state. Record robot/laptop/GPS clock offsets at start **and end**, and a visible UAV/robot UTC sync event if a UAV is used. Record camera mount measurement config hash. Missing required streams or unresolved clock/TF issues make the affected modality invalid; preserve the bag and report why.

The AI prepares commands and validates offline artifacts; it must never publish `cmd_vel`, send Nav2 goals, release e-stop, or initiate robot/UAV motion.

## Data and label quality gates

1. Preserve original MCAP and UAV files. Store captures in `experiments/`, imported tables/media under `datasets/field/`, evaluations in `results/`. SHA-256 original files before and after transfer; record bag metadata, message counts, rates and gaps.
2. Extract all motion segments without silently deleting slow, turning or stopped outcomes. For the **terrain-only primary gate**, select predeclared straight, steady-speed traversals: report every excluded unit and reason (stop, large acceleration, turning, missing IMU, transition, failed registration). Retain excluded raw data for trajectory-outcome research.
3. Compute each Mz over the robot's actual 1.5 m traversal window using raw vertical acceleration, Welch PSD, 1–20 Hz integration and `log1p`. Verify nonzero label variance and the measured IMU rate. Keep raw, band-power and log-Mz columns separate. Do not infer higher frequencies by resampling.
4. If UAV imagery is used, independently check robot/patch alignment, people/robot exclusion, motion blur, time sync and camera geometry before training. The UAV and front patch must refer to the same 1.5 m ground location and label.
5. Compare matched-speed distributions, direction, slope/pitch, day, temperature and battery voltage by site and surface. If surfaces are confounded with these factors, say so; do not call a contrast causal.

## Frozen evaluation design

Primary unit is a **whole independent site/region**, not a patch or overlapping 1.5 m window. Freeze at least one site/region as the final test before fitting/tuning. Use grouped training/validation folds by site, then by whole run/spatial block within training sites. All views and overlapping windows from a run remain together; no source frame crosses a split. Fit normalization, imputers, surface means, thresholds and models only on training groups. Save `split.csv` with `session_id,site_id,region_id,run_id,block_id,patch_id,split`, and verify no IDs or geographic footprints overlap across train/test. If only two sites exist or a surface appears only in the test site, report that limit explicitly.

Evaluate on identical test patches/labels: training-fold constant; training-fold surface mean (oracle, falling back to the constant for unseen/transition surfaces); colour baseline; ResNet18; frozen DINOv2 ViT-S/14 and DINOv3 ViT-S/16 heads. Report RMSE, MAE, sample/run/site counts, label SD, per-surface and per-site errors, three-seed variability, and paired 95% bootstrap CIs **resampling independent sites when enough exist**. If too few independent sites make a site-level CI unstable, give descriptive per-site results and call the gate INCONCLUSIVE; a patch bootstrap is not a substitute. Separately report model-minus-constant and model-minus-oracle differences. Keep the held-out test frozen after inspecting results; any revision needs another untouched site.

**Gate:** PASS for observed terrain-associated Mz only if independent sites show a repeatable, predeclared direction of effect at matched speed and a site-grouped interval excludes zero. Model G1 PASS only if its RMSE improvement over the training-fold constant has a group-level 95% CI below zero. Model G2 PASS only if it also beats the surface oracle. Otherwise report FAIL or INCONCLUSIVE with the actual group count and cause. No requirement to force success.

## Human-run progression and stop conditions

Stationary bag → operator-confirmed short low-speed movement → one safe strip → repeated matched passes → optional UAV. Stop immediately for e-stop fault, lost control link, bystander entry, low battery, unexpected pitch/roll or sensor dropout. The human operator decides whether and when motion resumes. At the end, save session notes, pass log, preflight, bag metadata, hashes and exceptions; no AI agent may silently repair a failed capture with synthetic data.

## Expected outputs

`experiments/<session>/` raw bags, operator pass log and preflight; `datasets/field/<session>/` checksummed extraction and aligned patches; `results/<date>_multisite_mz/` protocol copy, `README.md`, `config.json`, `split.csv`, `predictions.csv`, `metrics.json`, `bootstrap.json`, `plots/`, `logs/`, `failures.md`. Record date, Git SHA, dataset/calibration versions, sensor rates, exclusions and units. These are future destinations, not files already produced.
