# Staged planner and hard-safety ablation — preparation only

Prepared 2026-10-10 EDT from `ml/costmap/multiobjective.py`, `results/20261006_step6_planner_drives/RESULTS.md`, `results/20261007_time_area_gate/RESULTS.md` and `docs/plans/TRAJECTORY_OUTCOME_PLAN_2026-10-01.md` (`main`/`7f69231`). **No new simulation or robot experiment was run.** This protocol does not retroactively change the saved failed gates or authorize physical motion.

## Current implementation and gap

The offline multiobjective planner already has `CostLayers`, `Safety`, per-cell search and path scoring. Its vibration/blocked masks can represent invalid terrain, but default speed ratio is 1, energy per metre is an explicitly uniform placeholder, clearance defaults to infinity and tilt defaults to zero. The current hard tilt bound defaults to infinity. Soft `lam1/lam2` penalties and path reranking are not a substitute for a fail-closed physical safety gate. Do not treat the default layers as measured safe clearance, known tip angle, validated energy or real-world map registration. The fresh seed-4 image time/risk/strict area gates failed; the old fixed-route test also failed its time hypothesis.

## Dependency and variant freeze

Before running a new ablation, choose an **untouched simulator layout**, freeze map/geometry/model hashes, robot/controller settings, safety masks, starting/goal poses, speed schedule, capture gates, outcome definitions and pass rules. Keep all variants on identical maps and scenario seeds. Validate route feasibility and layer provenance without driving first. Log a `valid(x,y)` mask; unknown/outside-survey/failed-registration cells are impassable, never cheap or safe. Hard safety screening occurs **before** objective scoring. Each candidate gets either a reasoned rejection or a score; no weight can compensate for a hard rejection.

| Variant | Enabled input | Prerequisite | Interpretation |
|---|---|---|---|
| P0 distance only | Known free space and fixed geometry safety mask; shortest feasible route | Occupancy/clearance map checked | Baseline, not a terrain predictor. |
| P1 geometry | P0 plus validated slope/clearance/step limits | Geometric map and measured/justified limits | Tests geometry's incremental effect. |
| P2 aerial vibration | P1 plus frozen aerial Mz layer and validity/uncertainty | Mz held-out evidence and registration inside the simulated map | Tests terrain-prior increment; preserve P0/P1 routes. |
| P3 energy | P2 plus **validated** energy-per-metre and idle-power model | M6 energy physics gate and valid time model | Disabled while simulated wheel energy fails; a uniform placeholder must never be counted as P3. |
| P4 uncertainty/coverage/reserve | P3 plus calibrated uncertainty, discovered-area information and resource reserve | Risk, area, battery reserve and compute-cost validation | Disabled while the seed-4 time/stall/strict-area and SoC gates fail. |

P0–P2 can be prepared or retested in HERCULES without pretending P3/P4 are active. If the hard geometry gate is itself unvalidated, label P0–P2 as **engineering tests**, not safety-certified navigation. No real Jackal execution follows merely from a simulation PASS.

## Hard gate specification

Reject a candidate route if any sampled footprint intersects an obstacle or unknown/invalid cell, lacks registered map support, violates validated minimum clearance/slope/tilt limits, crosses an unsupported prediction region, or has a predicted stall probability above a threshold that was calibrated on a held-out layout. If a required layer or threshold is unavailable, the route is `UNSUPPORTED`, not PASS. Verify the gate with fixtures: obstacle/unknown/NaN/failed-registration cells must reject even when the preference weight for that layer is zero; a path satisfying every explicit bound may proceed to scoring. Record rejection code and affected segment. Freeze robot inflation radius and uncertainty margin before testing.

## Outcomes and registered comparison

For every variant and matched drive, report path length, actual time, `Mz` integral and/or mean with the declared band, valid battery energy only when measured, minimum LiDAR clearance, newly observed area under one fixed surveyed-cell definition, peak roll/pitch, collisions, stalls, interventions, tracking error and planner latency. Save CPU/GPU/RAM/temperature where available. Keep failed drives and capture-gate failures. Group bootstrap by scenario/layout or whole drive, never by overlapping segment. State when a sample is too small for inference. Compare predictions against measured outcomes and the relevant image-free/constant/geometry baselines; rank paths only if their actual driven tracking was within the predeclared tolerance.

Prior observed failure examples to retain as controls: in `results/20261006_step6_planner_drives/RESULTS.md`, vibration fell on planned detours, but shortest was slowest and one run set had stalls/off-path travel. In `results/20261007_time_area_gate/RESULTS.md`, image time and stall-risk heads lost to simpler baselines; strict area and clearance gates failed. New thresholds cannot be selected from those test outcomes and then reported as if pre-registered.

## Output package and stop rule

Future evaluation goes in `results/<date>_planner_ablation/`: preregistration, frozen config/hashes, route candidates and rejections, manifest, per-drive predictions/measurements, `metrics.json`, group-bootstrap output, plots, logs, failure ledger and `RESULTS.md`. Captures belong in `experiments/`; trained weights in `models/`. Until the prerequisite outcomes and registration are valid, this protocol is a **prepared framework only**. Any real route requires separately approved, human-operated progression under M12.
