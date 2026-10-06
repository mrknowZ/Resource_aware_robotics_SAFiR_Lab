# Substep wheel-energy validation — 2026-10-06

**Verdict: FAIL for both pre-registered signals.** Neither `P_shaft_ss` nor `P_trac_ss` is validated as a simulation analogue of the paper's battery-electrical Mp. These are simulated mechanical quantities even if their physics gates were to pass. No energy-learning claim should use them as validated Mp.

## Provenance and capture completeness

The original 2026-10-06 per-game-tick validation already failed (`results/20261003_power_model/validation_results/RESULTS.md`). Amendment 2026-10-06 12:30 UTC in `VALIDATION_PLAN.md` fixed the two new signal names and retained all original T0–T7 thresholds and the decision rule before the new drives.

The new session manifests list 29 bare-ground, 20 Track-D and 5 Track-C captures (54 total). `validation/ss_all.log` records completion of the first two sessions, but stops after starting Track C; `s3_trackC_ss.log` ends while launching the sixth Track-C drive. No sixth capture or slope-B session appears in this run's manifests. The wrapper is no longer running. Five Track-C captures were therefore measured, and the sixth and slope-B remain missing. We did not replace them with older captures or count them as completed.

Both analyzers loaded 54 captures and used 53. Track-C run 4 (`experiments/20261006_133730_pv_tC_fxP_04_capture`) failed the pre-registered power-gap gate (0.65 s versus 0.25 s maximum); its data remain preserved. This leaves four accepted Track-C drives. The original Track-C manifest still lacks run 6. The available data can reject the signal, but they cannot establish a complete pass.

## Unchanged validation rule applied to available data

| Test | `P_shaft_ss` | `P_trac_ss` | Threshold or meaning |
|---|---:|---:|---|
| T0 parked | PASS | PASS | Zero power at rest |
| T1 slope | **FAIL**, inferred mass ratio 0.1936 | **FAIL**, 0.1930 | Required within 15% of 1.0; planned replication site B missing |
| T2 acceleration | **FAIL**, high-throttle ratios 44.85 / 177.84 | **FAIL**, high-throttle ratios −2.74 / −3.27 | Required approximately 0.8–1.25 |
| T3 terrain | PASS on available C/D drives | PASS on available C/D drives | Coarse rock costs more than smooth; this alone does not validate energy |
| T4a throttle invariance | **FAIL**, effect/terrain 3.19 | PASS, 0.076 | Required magnitude ≤0.25 and CI inside ±0.50 |
| T4b prior throttle | **FAIL**, prior baseline better | PASS, terrain baseline better | Terrain predictor must beat prior-throttle predictor |
| T5 turning | LIMIT_CONFIRMED | LIMIT_CONFIRMED | Simulated wheel model lacks turning cost |
| T6 closure | **FAIL**, 90.4% acceptable, 14 hard violations | **FAIL**, 80.7%, 23 hard violations | Required ≥95% acceptable, no hard violations |
| T7 frame rate | **FAIL**, max relative difference 0.461 | **FAIL**, 0.578 | Required ≤0.10 |

Full capture exclusions, numeric details and bootstrap intervals are in `energy_partial/P_shaft_ss/validation_report.json` and `energy_partial/P_trac_ss/validation_report.json`. The command used the three new manifests, default 5,000 run-cluster resamples, default seed 0, and no fixture allowance.

## Diagnosis and consequence

What happened: substep integration produced nonzero terrain-sensitive signals, but both still measure only about 19% of the expected slope work and change strongly with frame rate. The shaft signal also carries severe throttle/spin effects. The traction signal removes much of that throttle dependence but fails the physics gates.

Why: **not yet established.** The source (`SubstepEnergyMovement.cpp`) accumulates wheel torque × angular speed and friction force × road speed per physics substep; the captured `counter_time_s` agrees closely with the run clock on the inspected Track-C drives. That shows the callback ran, not that its units, force choice or vehicle mechanics represent chassis work correctly. Possible unit and force-path errors require separate investigation; multiplying by the observed ratio would manufacture a passing label and is prohibited.

How found: compared the unchanged plan to the session manifests and logs, then ran `analyze_power_validation.py` on both signals. The failed run remains excluded by the analyzer's original gate.

Fix to research claims: keep Mp unavailable in simulation. Retain `Mp_sim` only as a named controller/effort proxy, and report the shaft and traction counters as unvalidated mechanical diagnostics. Do not train a claimed Mp model on them. A future code/physics fix needs a fresh preregistered validation run with the same checks, including the missing replication site.
