# Power-signal validation report — simulation

Signal `P_shaft_ss`; captures 54, used 53, excluded 1. Plan: `results/20261003_power_model/VALIDATION_PLAN.md`.

| test | verdict | key numbers |
|---|---|---|
| T0_parked | **PASS** | mean P [0.0003] W (limit 1.0), counter drift [0.0003] W |
| T1_slope | **FAIL** | m_g/m_sim 0.1936 CI [0.1924, 0.195] (m_sim 500.0 kg, F0 5.8638 N); per site C2 0.1918 @6.216 deg, C4 0.1982 @4.8164 deg |
| T2_accel | **FAIL** | median m_a/m_eff by throttle {'0.15': 1.0201, '0.3': 44.8526, '0.6': 177.8419} (band [0.8, 1.25]) |
| T3_terrain | **PASS** | C: coarse dF 661.7087 N CI [331.0789, 905.1981] (0.135 g), fine dF 324.2005 N; D: coarse dF 437.7575 N CI [281.5824, 597.8884] (0.0893 g), fine dF 319.6642 N |
| T4a_throttle_invariance | **FAIL** | throttle effect / terrain effect 3.1869 CI [2.4631, 3.974]; slope part {'levels': [0.15, 0.6], 'rel_diff': 19.165, 'ok': False} |
| T4b_prior_throttle | **FAIL** | fixed: terrain 18928.2525 vs prior 15970.8193 (diff CI [1190.5049, 4763.6648]); Mp_sim terrain 4.3391 vs prior 0.5647; R2(signal, Mp_sim) 0.3789 |
| T5_turning | **LIMIT_CONFIRMED** | R3: dF -5.8702 N CI [-8.6452, -3.0951]; R6: dF -6.3611 N CI [-9.1949, -3.5273] |
| T6_energy_closure | **FAIL** | D>=-tol share 0.9036, hard 14, C_rr-equivalent median 0.0163 |
| T7_frame_rate | **FAIL** | max |diff| / coarse energy per m 0.4611 |

**Decision:** physics-consistent = False; controller-independent = False; terrain-sensitive = True; usable as Mp for terrain maps = False; turning cost = LIMIT_CONFIRMED.

Rule: physics_consistent = T0_parked, T1_slope, T2_accel, T6_energy_closure, T7_frame_rate PASS; controller_independent = T4a_throttle_invariance, T4b_prior_throttle PASS (both are judged against the terrain effect, so a terrain-blind signal cannot pass them); validated = both; usable for terrain Mp maps = validated AND T3 PASS; T5 is a model-limit check (LIMIT_CONFIRMED expected), reported, never corrected.

## Excluded captures

- `20261006_133730_pv_tC_fxP_04_capture`: power gap 0.65 s

Full numbers: `validation_report.json`.
