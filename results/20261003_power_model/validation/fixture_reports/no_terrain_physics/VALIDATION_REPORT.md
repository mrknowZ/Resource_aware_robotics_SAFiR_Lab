# Power-signal validation report — FIXTURE (synthetic, code test only - NOT a result)

Signal `P_mech`; captures 53, used 53, excluded 0. Plan: `results/20261003_power_model/VALIDATION_PLAN.md`.

> **FIXTURE DATA.** Synthetic captures from `make_fixture.py`: they only check that the code runs and that the tests separate a physical signal from artefacts. Nothing here is a result.

| test | verdict | key numbers |
|---|---|---|
| T0_parked | **PASS** | mean P [0.0003] W (limit 1.0), counter drift [-0.0004] W |
| T1_slope | **PASS** | m_g/m_sim 1.0102 CI [1.0091, 1.0114] (m_sim 500.0 kg, F0 17.653 N); per site C1 1.0099 @7.4374 deg, C2 1.0109 @6.4595 deg, C4 1.0094 @4.5959 deg |
| T2_accel | **PASS** | median m_a/m_eff by throttle {'0.15': 0.9752, '0.3': 1.159, '0.6': 0.9816} (band [0.8, 1.25]) |
| T3_terrain | **FAIL** | C: coarse dF -10.9883 N CI [-13.3263, -7.9472] (-0.0022 g), fine dF -29.1898 N; D: coarse dF 0.6461 N CI [-1.7856, 2.8075] (0.0001 g), fine dF -2.5076 N |
| T4a_throttle_invariance | **FAIL** | throttle effect / terrain effect -0.2602 CI [-1.7446, 1.1137]; slope part {'levels': [0.15, 0.6], 'rel_diff': 0.0056, 'ok': True} |
| T4b_prior_throttle | **PASS** | fixed: terrain 95.6804 vs prior 170.506 (diff CI [-129.4344, -0.2919]); Mp_sim terrain 5.0798 vs prior 0.1537; R2(signal, Mp_sim) 0.0191; PI protocol: terrain 8.5039 vs prior 26.5157 |
| T5_turning | **LIMIT_CONFIRMED** | R3: dF -9.3548 N CI [-17.9904, -0.7191]; R6: dF -9.4817 N CI [-18.0847, -0.8781] |
| T6_energy_closure | **PASS** | D>=-tol share 1.0, hard 0, C_rr-equivalent median 0.005 |
| T7_frame_rate | **PASS** | max |diff| / coarse energy per m 0.0 |

**Decision:** physics-consistent = True; controller-independent = False; terrain-sensitive = False; usable as Mp for terrain maps = False; turning cost = LIMIT_CONFIRMED.

Rule: physics_consistent = T0_parked, T1_slope, T2_accel, T6_energy_closure, T7_frame_rate PASS; controller_independent = T4a_throttle_invariance, T4b_prior_throttle PASS (both are judged against the terrain effect, so a terrain-blind signal cannot pass them); validated = both; usable for terrain Mp maps = validated AND T3 PASS; T5 is a model-limit check (LIMIT_CONFIRMED expected), reported, never corrected.

Full numbers: `validation_report.json`.
