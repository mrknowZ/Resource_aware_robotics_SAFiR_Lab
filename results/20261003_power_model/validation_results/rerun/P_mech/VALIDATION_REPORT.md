# Power-signal validation report — simulation

Signal `P_mech`; captures 58, used 58, excluded 0. Plan: `results/20261003_power_model/VALIDATION_PLAN.md`.

| test | verdict | key numbers |
|---|---|---|
| T0_parked | **PASS** | mean P [0.0002] W (limit 1.0), counter drift [0.0002] W |
| T1_slope | **FAIL** | m_g/m_sim 0.1847 CI [0.1781, 0.1917] (m_sim 500.0 kg, F0 5.7248 N); per site B 0.1837 @6.9814 deg, C2 0.1875 @6.2215 deg, C4 0.1809 @4.8128 deg |
| T2_accel | **FAIL** | median m_a/m_eff by throttle {'0.15': 0.8038, '0.3': 44.514, '0.6': 167.7948} (band [0.8, 1.25]) |
| T3_terrain | **PASS** | C: coarse dF 457.1553 N CI [181.047, 727.9095] (0.0933 g), fine dF 320.534 N; D: coarse dF 407.1771 N CI [263.6385, 559.841] (0.0831 g), fine dF 367.8052 N |
| T4a_throttle_invariance | **FAIL** | throttle effect / terrain effect 2.6477 CI [1.7895, 3.6906]; slope part {'levels': [0.15, 0.6], 'rel_diff': 16.504, 'ok': False} |
| T4b_prior_throttle | **FAIL** | fixed: terrain 16576.8096 vs prior 14212.7645 (diff CI [869.3663, 4323.0984]); Mp_sim terrain 4.2246 vs prior 0.5445; R2(signal, Mp_sim) 0.3168; PI protocol: terrain 14159.6807 vs prior 13402.6566 |
| T5_turning | **LIMIT_CONFIRMED** | R3: dF -9.1245 N CI [-11.3107, -6.9383]; R6: dF -6.4645 N CI [-8.5841, -4.3449] |
| T6_energy_closure | **FAIL** | D>=-tol share 0.8617, hard 24, C_rr-equivalent median 0.0137 |
| T7_frame_rate | **FAIL** | max |diff| / coarse energy per m 0.7663 |

**Decision:** physics-consistent = False; controller-independent = False; terrain-sensitive = True; usable as Mp for terrain maps = False; turning cost = LIMIT_CONFIRMED.

Rule: physics_consistent = T0_parked, T1_slope, T2_accel, T6_energy_closure, T7_frame_rate PASS; controller_independent = T4a_throttle_invariance, T4b_prior_throttle PASS (both are judged against the terrain effect, so a terrain-blind signal cannot pass them); validated = both; usable for terrain Mp maps = validated AND T3 PASS; T5 is a model-limit check (LIMIT_CONFIRMED expected), reported, never corrected.

Full numbers: `validation_report.json`.
