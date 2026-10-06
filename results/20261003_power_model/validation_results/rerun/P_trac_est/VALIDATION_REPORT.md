# Power-signal validation report — simulation

Signal `P_trac_est`; captures 58, used 58, excluded 0. Plan: `results/20261003_power_model/VALIDATION_PLAN.md`.

| test | verdict | key numbers |
|---|---|---|
| T0_parked | **PASS** | mean P [0.0002] W (limit 1.0), counter drift [0.0002] W |
| T1_slope | **FAIL** | m_g/m_sim 0.1205 CI [0.1162, 0.1256] (m_sim 500.0 kg, F0 2.2478 N); per site B 0.1187 @6.9814 deg, C2 0.1252 @6.2215 deg, C4 0.114 @4.8128 deg |
| T2_accel | **FAIL** | median m_a/m_eff by throttle {'0.15': 0.5655, '0.3': 3.322, '0.6': 4.2168} (band [0.8, 1.25]) |
| T3_terrain | **FAIL** | C: coarse dF 151.9967 N CI [-203.7982, 540.3602] (0.031 g), fine dF 115.8803 N; D: coarse dF 124.3166 N CI [71.5409, 178.9126] (0.0254 g), fine dF 123.0063 N |
| T4a_throttle_invariance | **FAIL** | throttle effect / terrain effect 1.0113 CI [0.3544, 2.4031]; slope part {'levels': [0.15, 0.6], 'rel_diff': 0.5317, 'ok': False} |
| T4b_prior_throttle | **FAIL** | fixed: terrain 1217.1064 vs prior 1227.4749 (diff CI [-82.0703, 142.3114]); Mp_sim terrain 4.2246 vs prior 0.5445; R2(signal, Mp_sim) 0.096; PI protocol: terrain 814.1043 vs prior 998.2463 |
| T5_turning | **LIMIT_CONFIRMED** | R3: dF -9.3504 N CI [-12.3184, -6.3823]; R6: dF -6.8335 N CI [-9.8146, -3.8525] |
| T6_energy_closure | **FAIL** | D>=-tol share 0.7979, hard 37, C_rr-equivalent median 0.0019 |
| T7_frame_rate | **FAIL** | max |diff| / coarse energy per m 0.8093 |

**Decision:** physics-consistent = False; controller-independent = False; terrain-sensitive = False; usable as Mp for terrain maps = False; turning cost = LIMIT_CONFIRMED.

Rule: physics_consistent = T0_parked, T1_slope, T2_accel, T6_energy_closure, T7_frame_rate PASS; controller_independent = T4a_throttle_invariance, T4b_prior_throttle PASS (both are judged against the terrain effect, so a terrain-blind signal cannot pass them); validated = both; usable for terrain Mp maps = validated AND T3 PASS; T5 is a model-limit check (LIMIT_CONFIRMED expected), reported, never corrected.

Full numbers: `validation_report.json`.
