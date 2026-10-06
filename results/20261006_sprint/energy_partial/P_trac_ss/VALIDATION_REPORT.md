# Power-signal validation report — simulation

Signal `P_trac_ss`; captures 54, used 53, excluded 1. Plan: `results/20261003_power_model/VALIDATION_PLAN.md`.

| test | verdict | key numbers |
|---|---|---|
| T0_parked | **PASS** | mean P [0.0003] W (limit 1.0), counter drift [0.0003] W |
| T1_slope | **FAIL** | m_g/m_sim 0.193 CI [0.1923, 0.1939] (m_sim 500.0 kg, F0 4.415 N); per site C2 0.193 @6.216 deg, C4 0.1931 @4.8164 deg |
| T2_accel | **FAIL** | median m_a/m_eff by throttle {'0.15': 0.8921, '0.3': -2.735, '0.6': -3.2666} (band [0.8, 1.25]) |
| T3_terrain | **PASS** | C: coarse dF 442.7625 N CI [43.8672, 712.8482] (0.0904 g), fine dF 181.4653 N; D: coarse dF 198.2145 N CI [126.2884, 270.255] (0.0405 g), fine dF 183.4014 N |
| T4a_throttle_invariance | **PASS** | throttle effect / terrain effect 0.0757 CI [-0.0728, 0.3246]; slope part {'levels': [0.15, 0.6], 'rel_diff': -0.0046, 'ok': True} |
| T4b_prior_throttle | **PASS** | fixed: terrain 143.8519 vs prior 216.913 (diff CI [-94.9125, -50.7948]); Mp_sim terrain 4.3391 vs prior 0.5647; R2(signal, Mp_sim) 0.0043 |
| T5_turning | **LIMIT_CONFIRMED** | R3: dF -5.9134 N CI [-8.8239, -3.0029]; R6: dF -6.3886 N CI [-9.3759, -3.4014] |
| T6_energy_closure | **FAIL** | D>=-tol share 0.8072, hard 23, C_rr-equivalent median 0.001 |
| T7_frame_rate | **FAIL** | max |diff| / coarse energy per m 0.5781 |

**Decision:** physics-consistent = False; controller-independent = True; terrain-sensitive = True; usable as Mp for terrain maps = False; turning cost = LIMIT_CONFIRMED.

Rule: physics_consistent = T0_parked, T1_slope, T2_accel, T6_energy_closure, T7_frame_rate PASS; controller_independent = T4a_throttle_invariance, T4b_prior_throttle PASS (both are judged against the terrain effect, so a terrain-blind signal cannot pass them); validated = both; usable for terrain Mp maps = validated AND T3 PASS; T5 is a model-limit check (LIMIT_CONFIRMED expected), reported, never corrected.

## Excluded captures

- `20261006_133730_pv_tC_fxP_04_capture`: power gap 0.65 s

Full numbers: `validation_report.json`.
