# Power-signal validation report — simulation

Signal `P_trac_est`; captures 49, used 0, excluded 49. Plan: `results/20261003_power_model/VALIDATION_PLAN.md`.

| test | verdict | key numbers |
|---|---|---|
| T0_parked | **INCONCLUSIVE** | no parked capture |
| T1_slope | **INCONCLUSIVE** | 0 usable rows, slope sites [] |
| T2_accel | **INCONCLUSIVE** | no usable acceleration |
| T3_terrain | **INCONCLUSIVE** | no terrain captures |
| T4a_throttle_invariance | **INCONCLUSIVE** | need terrain strips at >= 2 fixed throttles |
| T4b_prior_throttle | **INCONCLUSIVE** | 0 captures (< 4) |
| T5_turning | **INCONCLUSIVE** | need >= 2 flat fixed-throttle drives and turn drives |
| T6_energy_closure | **INCONCLUSIVE** | no segments |
| T7_frame_rate | **INCONCLUSIVE** | no FPS-capped capture |

**Decision:** physics-consistent = False; controller-independent = False; terrain-sensitive = False; usable as Mp for terrain maps = False; turning cost = INCONCLUSIVE.

Rule: physics_consistent = T0_parked, T1_slope, T2_accel, T6_energy_closure, T7_frame_rate PASS; controller_independent = T4a_throttle_invariance, T4b_prior_throttle PASS (both are judged against the terrain effect, so a terrain-blind signal cannot pass them); validated = both; usable for terrain Mp maps = validated AND T3 PASS; T5 is a model-limit check (LIMIT_CONFIRMED expected), reported, never corrected.

## Excluded captures

- `20261006_022655_pv_parked01_capture`: genuine power rate 15.7/s < 20.0; power gap 0.30 s
- `20261006_022839_pv_slope_C2_up_01_capture`: genuine power rate 16.5/s < 20.0; power gap 0.27 s
- `20261006_022943_pv_slope_C2_up_02_capture`: genuine power rate 16.5/s < 20.0; power gap 0.27 s
- `20261006_023046_pv_slope_C2_up_03_capture`: genuine power rate 16.5/s < 20.0; power gap 0.28 s
- `20261006_023155_pv_slope_C1_up_04_capture`: genuine power rate 16.4/s < 20.0; power gap 0.30 s
- `20261006_023338_pv_slope_C1_up_05_capture`: genuine power rate 16.4/s < 20.0; power gap 0.27 s
- `20261006_023519_pv_slope_C1_up_06_capture`: genuine power rate 16.4/s < 20.0; power gap 0.28 s
- `20261006_023704_pv_slope_C4_up_07_capture`: genuine power rate 16.4/s < 20.0; power gap 0.28 s
- `20261006_023850_pv_slope_C4_up_08_capture`: genuine power rate 16.4/s < 20.0; power gap 0.30 s
- `20261006_024032_pv_slope_C2_up_hi_01_capture`: genuine power rate 16.5/s < 20.0; power gap 0.28 s
- `20261006_024137_pv_slope_C2_up_hi_02_capture`: genuine power rate 16.5/s < 20.0; power gap 0.27 s
- `20261006_024404_pv_slope_C4_down_01_capture`: genuine power rate 16.3/s < 20.0; power gap 0.27 s
- `20261006_024513_pv_slope_C4_down_02_capture`: genuine power rate 16.3/s < 20.0; power gap 0.27 s
- `20261006_024707_pv_flat_01_capture`: genuine power rate 16.6/s < 20.0; power gap 0.29 s
- `20261006_024825_pv_flat_02_capture`: genuine power rate 16.5/s < 20.0; power gap 0.30 s
- `20261006_024943_pv_flat_03_capture`: genuine power rate 16.5/s < 20.0; power gap 0.29 s
- `20261006_025101_pv_flat_04_capture`: genuine power rate 16.5/s < 20.0; power gap 0.27 s
- `20261006_025221_pv_flat_05_capture`: genuine power rate 16.5/s < 20.0; power gap 0.29 s
- `20261006_025340_pv_flat_06_capture`: genuine power rate 16.5/s < 20.0; power gap 0.29 s
- `20261006_025458_pv_flat_07_capture`: genuine power rate 16.5/s < 20.0; power gap 0.31 s
- `20261006_025617_pv_flat_08_capture`: genuine power rate 16.5/s < 20.0; power gap 0.27 s
- `20261006_025738_pv_turn_01_capture`: genuine power rate 16.6/s < 20.0; power gap 0.29 s
- `20261006_025919_pv_turn_02_capture`: genuine power rate 16.6/s < 20.0; power gap 0.28 s
- `20261006_030100_pv_turn_03_capture`: genuine power rate 16.6/s < 20.0; power gap 0.27 s
- `20261006_030249_pv_turn_04_capture`: genuine power rate 16.6/s < 20.0; power gap 0.29 s
- `20261006_030440_pv_turn_05_capture`: genuine power rate 16.5/s < 20.0; power gap 0.27 s
- `20261006_030621_pv_turn_06_capture`: genuine power rate 16.5/s < 20.0; power gap 0.26 s
- `20261006_030852_pv_turn_07_capture`: genuine power rate 16.5/s < 20.0; power gap 0.31 s
- `20261006_031041_pv_turn_08_capture`: genuine power rate 16.6/s < 20.0; power gap 0.28 s
- `20261006_031339_pv_tD_fxP_01_capture`: genuine power rate 16.4/s < 20.0; power gap 0.31 s
- `20261006_031458_pv_tD_fxP_02_capture`: genuine power rate 16.4/s < 20.0; power gap 0.28 s
- `20261006_031617_pv_tD_fxP_03_capture`: genuine power rate 16.4/s < 20.0; power gap 0.30 s
- `20261006_031737_pv_tD_fxP_04_capture`: genuine power rate 16.4/s < 20.0; power gap 0.30 s
- `20261006_031857_pv_tD_fxP_05_capture`: genuine power rate 16.5/s < 20.0; power gap 0.28 s
- `20261006_032015_pv_tD_fxP_06_capture`: genuine power rate 16.4/s < 20.0; power gap 0.30 s
- `20261006_032133_pv_tD_fx3_01_capture`: genuine power rate 16.4/s < 20.0; power gap 0.31 s
- `20261006_032252_pv_tD_fx3_02_capture`: genuine power rate 16.5/s < 20.0; power gap 0.30 s
- `20261006_032412_pv_tD_fx3_03_capture`: genuine power rate 16.4/s < 20.0; power gap 0.32 s
- `20261006_032533_pv_tD_fx3_04_capture`: genuine power rate 16.5/s < 20.0; power gap 0.29 s
- `20261006_032653_pv_tD_fx6_01_capture`: genuine power rate 16.4/s < 20.0; power gap 0.31 s
- `20261006_032812_pv_tD_fx6_02_capture`: genuine power rate 16.5/s < 20.0; power gap 0.30 s
- `20261006_032933_pv_tD_fx6_03_capture`: genuine power rate 16.4/s < 20.0; power gap 0.30 s
- `20261006_033055_pv_tD_fx6_04_capture`: genuine power rate 16.4/s < 20.0; power gap 0.31 s
- `20261006_033215_pv_tD_pi_01_capture`: genuine power rate 16.4/s < 20.0; power gap 0.31 s
- `20261006_033332_pv_tD_pi_02_capture`: genuine power rate 16.5/s < 20.0; power gap 0.27 s
- `20261006_033454_pv_tD_pi_03_capture`: genuine power rate 16.4/s < 20.0; power gap 0.30 s
- `20261006_033614_pv_tD_pi_04_capture`: genuine power rate 16.3/s < 20.0; power gap 0.31 s
- `20261006_040508_pv_tD_fps40_01_capture`: genuine power rate 16.4/s < 20.0; power gap 0.28 s
- `20261006_040627_pv_tD_fps40_02_capture`: genuine power rate 16.4/s < 20.0; power gap 0.30 s

Full numbers: `validation_report.json`.
