# Power-signal validation report — FIXTURE (synthetic, code test only - NOT a result)

Signal `P_mech`; captures 53, used 53, excluded 0. Plan: `results/20261003_power_model/VALIDATION_PLAN.md`.

> **FIXTURE DATA.** Synthetic captures from `make_fixture.py`: they only check that the code runs and that the tests separate a physical signal from artefacts. Nothing here is a result.

| test | verdict | key numbers |
|---|---|---|
| T0_parked | **PASS** | mean P [0.0003] W (limit 1.0), counter drift [-0.0004] W |
| T1_slope | **PASS** | m_g/m_sim 1.0113 CI [1.0103, 1.0124] (m_sim 500.0 kg, F0 15.4971 N); per site C1 1.0208 @7.4374 deg, C2 0.9987 @6.4595 deg, C4 1.0102 @4.5959 deg |
| T2_accel | **PASS** | median m_a/m_eff by throttle {'0.15': 0.9017, '0.3': 0.9785, '0.6': 0.8017} (band [0.8, 1.25]) |
| T3_terrain | **PASS** | C: coarse dF 155.5938 N CI [136.574, 187.4961] (0.0317 g), fine dF 27.1623 N; D: coarse dF 134.589 N CI [110.0928, 151.5481] (0.0274 g), fine dF 69.0461 N |
| T4a_throttle_invariance | **PASS** | throttle effect / terrain effect 0.0058 CI [-0.1092, 0.1464]; slope part {'levels': [0.15, 0.6], 'rel_diff': 0.019, 'ok': True} |
| T4b_prior_throttle | **PASS** | fixed: terrain 121.0158 vs prior 247.4564 (diff CI [-196.3488, -42.7833]); Mp_sim terrain 5.0764 vs prior 0.1423; R2(signal, Mp_sim) 0.0057; PI protocol: terrain 74.2755 vs prior 130.411 |
| T5_turning | **LIMIT_CONFIRMED** | R3: dF -10.7519 N CI [-18.8188, -2.685]; R6: dF -10.5369 N CI [-18.5711, -2.5021] |
| T6_energy_closure | **PASS** | D>=-tol share 1.0, hard 0, C_rr-equivalent median 0.0046 |
| T7_frame_rate | **FAIL** | max |diff| / coarse energy per m 0.3072 |

**Decision:** physics-consistent = False; controller-independent = True; terrain-sensitive = True; usable as Mp for terrain maps = False; turning cost = LIMIT_CONFIRMED.

Rule: physics_consistent = T0_parked, T1_slope, T2_accel, T6_energy_closure, T7_frame_rate PASS; controller_independent = T4a_throttle_invariance, T4b_prior_throttle PASS (both are judged against the terrain effect, so a terrain-blind signal cannot pass them); validated = both; usable for terrain Mp maps = validated AND T3 PASS; T5 is a model-limit check (LIMIT_CONFIRMED expected), reported, never corrected.

Full numbers: `validation_report.json`.
