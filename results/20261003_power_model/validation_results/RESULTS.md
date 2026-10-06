# Power-signal validation — result (2026-10-06, simulation only)

**Question:** can the plugin's wheel-energy counters (HERCULES54 a1c0b145) stand in for the paper's battery power Mp?
**Answer: no, not as built.** The signal reacts to terrain (rock costs more than smooth ground, replicated on two
tracks), but it is not physically consistent and the throttle leaks into it. The pre-registered decision rule
(`VALIDATION_PLAN.md` §4) gives *usable as Mp for terrain maps = False*. Nothing was tuned, refilled or relabelled.

## Data
- 58 captures, **58 used, 0 excluded**, over 5 manifests:
  - `validation/runs/20261006_082323_s1_bare` (27);
  - `validation/runs/20261006_091514_s2_track_D` (17);
  - `validation/runs/20261006_094806_s2_track_C` (4);
  - `validation/runs/20261006_095934_s1b_slopeB` (3);
  - `validation/runs/20261006_100518_s_makeup` (7, the drives lost to the logger-startup bug).
- Videos: `experiments/20261006_power_validation_videos/rerun_*.webm`.
- The first pass (55 captures) is kept but unusable: all of it failed the 20 Hz log gate (`validation_results/prelim_s1_s2/`).
- Reports: `validation_results/rerun/P_mech/` (primary) and `rerun/P_trac_est/` (secondary). Full numbers are in
  each `validation_report.json`.

## Verdicts (P_mech = Σ τ·ω, plugin counters)

| test | verdict | key number |
|---|---|---|
| T0 parked | PASS | mean 0.0002 W |
| T1 slope | FAIL | m_g / m_sim = 0.185 [0.178, 0.192]; per site B 0.184, C2 0.188, C4 0.181 |
| T2 acceleration | FAIL | m_a / m_eff = 0.80 at throttle 0.15; 44.5 at 0.3; 168 at 0.6 |
| T3 terrain | PASS | coarse − smooth: D 407 N [264, 560]; C 457 N [181, 728] (replicated) |
| T4a throttle invariance | FAIL | throttle effect / terrain effect = 2.65 [1.79, 3.69] |
| T4b prior throttle | FAIL | the prior-throttle model beats the terrain model (difference CI [869, 4323] > 0) |
| T5 turning | LIMIT_CONFIRMED | R3 −9.1 N, R6 −6.5 N (no extra turning cost) |
| T6 energy closure | FAIL | 86 % of segments consistent (≥ 95 % needed); 24 hard violations |
| T7 frame rate | FAIL | max difference / coarse energy per metre = 0.77 (≤ 0.10 needed) |

Secondary `P_trac_est`: fails T1 (0.12), T2, T3 (Track C CI includes 0), T4a, T4b, T6 and T7. Not usable.

## Pre-registered expectations, scored unedited
1. T5 LIMIT_CONFIRMED: **correct**.
2. T1 passes at throttle 0.15: **wrong** (the counter sees 18 % of the climbing work).
3. T4a shows a throttle effect from wheel spin: **correct**, and it is larger than the terrain effect.
4. T7 fails if the counters are a per-frame accumulator: **correct** (they are per game tick; T7 fails).
5. T3 coarse > smooth at Track D: **correct**, and replicated at Track C.

## What the failures point to (interpretation, not tested here)
- **Per-frame counter (T7, T1, T6).** The plugin adds τ·ω once per game tick, from the last physics substep. The
  speed governor switches the torque on and off at substep rate, so most of the climbing torque falls between
  samples. That gives a stable ≈ 0.18 of m·g·h at every grade, and a strong frame-rate effect. The plan's route C3
  is the fix: integrate inside the Chaos physics callback, every substep.
- **Wheel spin (T2, T4a, T4b).** Above the grip limit, extra torque spins the wheel, and τ·ω counts it as energy.
  Chaos resets ω every step, so this energy is a modelling artefact, not a real loss. A traction-based signal
  (force at the contact × ground speed), integrated per substep, would remove it; the current P_trac_est is that
  idea, sampled per frame.
- **Data side:** C1 stalls and C4 crawls at 0.15, as amended; the spare site B replaced C1.

## Consequence
Mp stays a known gap in simulation. The power label cannot be trained from this signal. The next step needs a plugin
change (route C3: per-substep integration of shaft and traction energy), then this same validation again.
