# welch_psd()

> God node · 13 connections · [/home/holetown/resource_aware_exploration/ml/terrain_costs/labels.py](file:///home/holetown/resource_aware_exploration/ml/terrain_costs/labels.py#L66)

## Call Trace Diagram

```mermaid
sequenceDiagram
    participant P0 as welch_psd()
    participant P1 as ValueError
    participant P2 as compute_mz()
    participant P3 as gaussian_smooth_1d()
    participant P4 as test_compute_mz_scalar_known_value()
    participant P5 as test_compute_mz_flat_ground_near_zero()
    participant P6 as test_compute_mz_query_times_low_then_high()
    participant P7 as test_compute_mz_alpha_is_a_real_parameter()
    participant P8 as test_compute_mz_psd_fn_injection()
    participant P9 as test_compute_mz_short_window_is_nan()
    participant P10 as test_compute_mz_length_mismatch_raises()
    participant P11 as compute_momega()
    participant P12 as test_momega_constant_rates_exact()
    participant P13 as test_momega_zero()
    participant P14 as test_momega_rms_vs_mean()
    participant P15 as test_momega_query_times_low_then_high()
    participant P16 as .__init__()
    participant P17 as .__init__()
    participant P18 as validate_node_names()
    participant P19 as normalize_namespace()
    participant P20 as resolve_service_name()
    participant P21 as ._validate_configuration()
    participant P22 as test_band_power_sine_in_band()
    participant P23 as test_band_power_sine_out_of_band()
    participant P24 as _periodic_hann()
    participant P25 as test_welch_peak_location()
    participant P26 as test_welch_parseval_sine()
    participant P27 as test_band_power_two_tones_additive()
    participant P28 as _default_nperseg()
    participant P29 as test_welch_parseval_white_noise()
    participant P30 as test_welch_white_noise_is_flat()
    participant P31 as test_welch_matches_scipy_if_available()
    P0->>+ P1: calls
    P1-->>- P0: return
    P1->>+ P0: calls
    P0-->>- P1: return
    P1->>+ P2: calls
    P2-->>- P1: return
    P2->>+ P1: calls
    P1-->>- P2: return
    P2->>+ P3: calls
    P3-->>- P2: return
    P2->>+ P4: calls
    P4-->>- P2: return
    P2->>+ P5: calls
    P5-->>- P2: return
    P2->>+ P6: calls
    P6-->>- P2: return
    P2->>+ P7: calls
    P7-->>- P2: return
    P2->>+ P8: calls
    P8-->>- P2: return
    P2->>+ P9: calls
    P9-->>- P2: return
    P2->>+ P10: calls
    P10-->>- P2: return
    P1->>+ P11: calls
    P11-->>- P1: return
    P11->>+ P1: calls
    P1-->>- P11: return
    P11->>+ P3: calls
    P3-->>- P11: return
    P11->>+ P12: calls
    P12-->>- P11: return
    P11->>+ P13: calls
    P13-->>- P11: return
    P11->>+ P14: calls
    P14-->>- P11: return
    P11->>+ P15: calls
    P15-->>- P11: return
    P1->>+ P16: calls
    P16-->>- P1: return
    P1->>+ P17: calls
    P17-->>- P1: return
    P1->>+ P18: calls
    P18-->>- P1: return
    P1->>+ P19: calls
    P19-->>- P1: return
    P1->>+ P20: calls
    P20-->>- P1: return
    P1->>+ P21: calls
    P21-->>- P1: return
    P0->>+ P22: calls
    P22-->>- P0: return
    P0->>+ P23: calls
    P23-->>- P0: return
    P0->>+ P24: calls
    P24-->>- P0: return
    P0->>+ P25: calls
    P25-->>- P0: return
    P0->>+ P26: calls
    P26-->>- P0: return
    P0->>+ P27: calls
    P27-->>- P0: return
    P0->>+ P28: calls
    P28-->>- P0: return
    P0->>+ P29: calls
    P29-->>- P0: return
    P0->>+ P30: calls
    P30-->>- P0: return
    P0->>+ P31: calls
    P31-->>- P0: return
```

## Connections by Relation

### calls
- [[ValueError]] `INFERRED`
- [[test_band_power_sine_in_band()]] `INFERRED`
- [[test_band_power_sine_out_of_band()]] `INFERRED`
- [[_periodic_hann()]] `EXTRACTED`
- [[test_welch_peak_location()]] `INFERRED`
- [[test_welch_parseval_sine()]] `INFERRED`
- [[test_band_power_two_tones_additive()]] `INFERRED`
- [[_default_nperseg()]] `EXTRACTED`
- [[test_welch_parseval_white_noise()]] `INFERRED`
- [[test_welch_white_noise_is_flat()]] `INFERRED`
- [[test_welch_matches_scipy_if_available()]] `INFERRED`

### contains
- [[labels.py]] `EXTRACTED`

### rationale_for
- [[One-sided power spectral *density* via Welch's method, numpy only.      Matches]] `EXTRACTED`

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*