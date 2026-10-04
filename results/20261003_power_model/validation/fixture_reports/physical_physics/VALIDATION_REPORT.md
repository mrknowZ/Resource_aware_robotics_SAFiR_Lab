# Power-signal validation report — FIXTURE (synthetic, code test only - NOT a result)

Signal `P_mech`; captures 53, used 53, excluded 0. Plan: `results/20261003_power_model/VALIDATION_PLAN.md`.

> **FIXTURE DATA.** Synthetic captures from `make_fixture.py`: they only check that the code runs and that the tests separate a physical signal from artefacts. Nothing here is a result.

| test | verdict | key numbers |
|---|---|---|
| T0_parked | **PASS** | mean P [0.0003] W (limit 1.0), counter drift [-0.0004] W |
| T1_slope | **PASS** | m_g/m_sim 1.0102 CI [1.0091, 1.0114] (m_sim 500.0 kg, F0 17.653 N); per site C1 1.0099 @7.4374 deg, C2 1.0109 @6.4595 deg, C4 1.0094 @4.5959 deg |
| T2_accel | **PASS** | median m_a/m_eff by throttle {'0.15': 0.9752, '0.3': 1.159, '0.6': 0.9816} (band [0.8, 1.25]) |
| T3_terrain | **PASS** | C: coarse dF 144.2199 N CI [142.5097, 146.049] (0.0294 g), fine dF 37.5046 N; D: coarse dF 148.2355 N CI [145.6558, 151.6519] (0.0302 g), fine dF 57.0237 N |
| T4a_throttle_invariance | **PASS** | throttle effect / terrain effect 0.0009 CI [-0.0107, 0.0109]; slope part {'levels': [0.15, 0.6], 'rel_diff': 0.0056, 'ok': True} |
| T4b_prior_throttle | **PASS** | fixed: terrain 94.2189 vs prior 233.5005 (diff CI [-210.4348, -54.5819]); Mp_sim terrain 5.0764 vs prior 0.1423; R2(signal, Mp_sim) 0.0062; PI protocol: terrain 51.2822 vs prior 123.9143 |
| T5_turning | **LIMIT_CONFIRMED** | R3: dF -9.3548 N CI [-17.9904, -0.7191]; R6: dF -9.4817 N CI [-18.0847, -0.8781] |
| T6_energy_closure | **PASS** | D>=-tol share 1.0, hard 0, C_rr-equivalent median 0.0043 |
| T7_frame_rate | **PASS** | max |diff| / coarse energy per m 0.0297 |

**Decision:** physics-consistent = True; controller-independent = True; terrain-sensitive = True; usable as Mp for terrain maps = True; turning cost = LIMIT_CONFIRMED.

Rule: physics_consistent = T0_parked, T1_slope, T2_accel, T6_energy_closure, T7_frame_rate PASS; controller_independent = T4a_throttle_invariance, T4b_prior_throttle PASS (both are judged against the terrain effect, so a terrain-blind signal cannot pass them); validated = both; usable for terrain Mp maps = validated AND T3 PASS; T5 is a model-limit check (LIMIT_CONFIRMED expected), reported, never corrected.

Full numbers: `validation_report.json`.
