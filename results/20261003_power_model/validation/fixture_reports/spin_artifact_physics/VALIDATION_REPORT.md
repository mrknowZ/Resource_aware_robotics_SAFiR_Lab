# Power-signal validation report — FIXTURE (synthetic, code test only - NOT a result)

Signal `P_mech`; captures 53, used 41, excluded 12. Plan: `results/20261003_power_model/VALIDATION_PLAN.md`.

> **FIXTURE DATA.** Synthetic captures from `make_fixture.py`: they only check that the code runs and that the tests separate a physical signal from artefacts. Nothing here is a result.

| test | verdict | key numbers |
|---|---|---|
| T0_parked | **PASS** | mean P [0.0003] W (limit 1.0), counter drift [-0.0004] W |
| T1_slope | **PASS** | m_g/m_sim 1.0111 CI [1.0101, 1.0123] (m_sim 500.0 kg, F0 17.1299 N); per site C1 1.0107 @7.4374 deg, C2 1.0118 @6.4595 deg, C4 1.0107 @4.5959 deg |
| T2_accel | **PASS** | median m_a/m_eff by throttle {'0.15': 1.1169} (band [0.8, 1.25]) |
| T3_terrain | **PASS** | C: coarse dF 141.0438 N CI [136.8977, 145.0154] (0.0288 g), fine dF 37.0202 N; D: coarse dF 150.767 N CI [148.2277, 154.084] (0.0307 g), fine dF 56.333 N |
| T4a_throttle_invariance | **FAIL** | throttle effect / terrain effect 1.9919 CI [0.8074, 2.8802]; slope part None |
| T4b_prior_throttle | **FAIL** | fixed: terrain 630.0396 vs prior 675.9047 (diff CI [-224.2905, 82.6525]); Mp_sim terrain 1.9205 vs prior 0.7762; R2(signal, Mp_sim) 0.2644 |
| T5_turning | **LIMIT_CONFIRMED** | R3: dF -8.108 N CI [-16.5263, 0.3104]; R6: dF -8.2925 N CI [-16.5269, -0.0581] |
| T6_energy_closure | **PASS** | D>=-tol share 1.0, hard 0, C_rr-equivalent median 0.0049 |
| T7_frame_rate | **PASS** | max |diff| / coarse energy per m 0.0436 |

**Decision:** physics-consistent = True; controller-independent = False; terrain-sensitive = True; usable as Mp for terrain maps = False; turning cost = LIMIT_CONFIRMED.

Rule: physics_consistent = T0_parked, T1_slope, T2_accel, T6_energy_closure, T7_frame_rate PASS; controller_independent = T4a_throttle_invariance, T4b_prior_throttle PASS (both are judged against the terrain effect, so a terrain-blind signal cannot pass them); validated = both; usable for terrain Mp maps = validated AND T3 PASS; T5 is a model-limit check (LIMIT_CONFIRMED expected), reported, never corrected.

## Excluded captures

- `FIXTURE_slope_C2_up_t60_1_capture`: genuine power rate 0.0/s < 20.0
- `FIXTURE_slope_C2_up_t60_2_capture`: genuine power rate 0.0/s < 20.0
- `FIXTURE_flat_60_east_capture`: genuine power rate 0.0/s < 20.0
- `FIXTURE_flat_pi_east_capture`: genuine power rate 0.0/s < 20.0
- `FIXTURE_terrD_fx60_01_capture`: genuine power rate 0.0/s < 20.0
- `FIXTURE_terrD_fx60_02_capture`: genuine power rate 0.0/s < 20.0
- `FIXTURE_terrD_fx60_03_capture`: genuine power rate 0.0/s < 20.0
- `FIXTURE_terrD_fx60_04_capture`: genuine power rate 0.0/s < 20.0
- `FIXTURE_terrD_pi_01_capture`: genuine power rate 0.0/s < 20.0
- `FIXTURE_terrD_pi_02_capture`: genuine power rate 0.0/s < 20.0
- `FIXTURE_terrD_pi_03_capture`: genuine power rate 0.0/s < 20.0
- `FIXTURE_terrD_pi_04_capture`: genuine power rate 0.0/s < 20.0

Full numbers: `validation_report.json`.
