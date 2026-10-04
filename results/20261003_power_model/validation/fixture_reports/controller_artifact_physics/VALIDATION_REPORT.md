# Power-signal validation report — FIXTURE (synthetic, code test only - NOT a result)

Signal `P_mech`; captures 53, used 53, excluded 0. Plan: `results/20261003_power_model/VALIDATION_PLAN.md`.

> **FIXTURE DATA.** Synthetic captures from `make_fixture.py`: they only check that the code runs and that the tests separate a physical signal from artefacts. Nothing here is a result.

| test | verdict | key numbers |
|---|---|---|
| T0_parked | **PASS** | mean P [0.0003] W (limit 4.0063), counter drift [-0.0004] W |
| T1_slope | **FAIL** | m_g/m_sim 0.0189 CI [0.0188, 0.0189] (m_sim 500.0 kg, F0 165.2673 N); per site C1 0.0162 @7.4374 deg, C2 0.0193 @6.4595 deg, C4 0.0287 @4.5959 deg |
| T2_accel | **FAIL** | median m_a/m_eff by throttle {'0.15': 1.924, '0.3': 1.6214, '0.6': 0.5888} (band [0.8, 1.25]) |
| T3_terrain | **FAIL** | C: coarse dF -223.4021 N CI [-467.8417, 20.7319] (-0.0455 g), fine dF -98.7951 N; D: coarse dF 31.2887 N CI [11.2428, 50.6929] (0.0064 g), fine dF 18.9625 N |
| T4a_throttle_invariance | **FAIL** | throttle effect / terrain effect -4.5261 CI [-55.8919, 26.9785]; slope part {'levels': [0.15, 0.6], 'rel_diff': 0.7814, 'ok': False} |
| T4b_prior_throttle | **FAIL** | fixed: terrain 256.2684 vs prior 38.9752 (diff CI [137.0639, 287.5539]); Mp_sim terrain 5.0764 vs prior 0.1423; R2(signal, Mp_sim) 0.9775; PI protocol: terrain 96.1017 vs prior 21.8259 |
| T5_turning | **LIMIT_CONFIRMED** | R3: dF 1.6074 N CI [-35.3965, 38.6113]; R6: dF 1.365 N CI [-35.6061, 38.3368] |
| T6_energy_closure | **FAIL** | D>=-tol share 0.8698, hard 22, C_rr-equivalent median 0.0546 |
| T7_frame_rate | **PASS** | max |diff| / coarse energy per m 0.0041 |

**Decision:** physics-consistent = False; controller-independent = False; terrain-sensitive = False; usable as Mp for terrain maps = False; turning cost = LIMIT_CONFIRMED.

Rule: physics_consistent = T0_parked, T1_slope, T2_accel, T6_energy_closure, T7_frame_rate PASS; controller_independent = T4a_throttle_invariance, T4b_prior_throttle PASS (both are judged against the terrain effect, so a terrain-blind signal cannot pass them); validated = both; usable for terrain Mp maps = validated AND T3 PASS; T5 is a model-limit check (LIMIT_CONFIRMED expected), reported, never corrected.

Full numbers: `validation_report.json`.
