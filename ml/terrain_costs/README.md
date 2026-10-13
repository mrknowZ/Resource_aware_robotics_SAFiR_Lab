# ml/terrain_costs

Sim-agnostic self-supervised **terrain-cost labels** shared by the HERCULES
UAV-UGV data-collection pilot and (later) the real Jackal/Husky pipeline.

Source of the formulas: J.-M. Fortin et al., *UAV-Assisted Self-Supervised
Terrain Awareness for Off-Road Navigation*, ICRA 2025 (arXiv:2409.18253),
Section III.

## What is here

`windows.py` provides explicit closed-interval labels and refuses missing/gapped sensor intervals.
It slices the measured [start,end] directly, so variable-speed spatial centres cannot shift the
IMU window. Tests include an accelerating-motion fixture; fixtures are not terrain evidence.

`labels.py` — pure functions, **numpy only**:

| function | returns | formula |
|---|---|---|
| `welch_psd(x, fs, nperseg, noverlap)` | `(freqs, psd)` | Welch one-sided density PSD, periodic Hann window, per-segment mean detrend, segments averaged. Matches `scipy.signal.welch(..., scaling='density', average='mean')`. |
| `band_power(freqs, psd, f_lo, f_hi)` | `float` | `∫ PSD df` over the band (trapezoid). |
| `gaussian_smooth_1d(values, sigma)` | `np.ndarray` | 1-D discrete Gaussian along the sequence of points of interest, reflect edges. Paper uses `N(0, 0.5²)` → `sigma=0.5`. |
| `compute_mz(accel_z, timestamps, sample_rate, alpha, query_times=None, ...)` | `float` or `np.ndarray` | **Mz = ln(1 + B)**, `B` = band power of vertical acceleration over `freq_band` (default 1–30 Hz) from a Welch PSD over `W = [t − alpha, t + alpha]`. |
| `compute_momega(wx, wy, timestamps, alpha, query_times=None, ...)` | `float` or `np.ndarray` | **Momega = ‖[wx, wy]‖** (roll/pitch rates), reduced over the window (`mean` default, or `rms`). |

`query_times=None` → one scalar over the whole input (caller pre-sliced the
window). `query_times=[...]` → one label per query time, each over its own
`± alpha` window, optionally Gaussian-smoothed along the query sequence.

## Design rules (do not break)

1. **No environment knowledge.** Nothing here knows about HERCULES, AirSim,
   ROS, robot length, patch size, sample counts, or the paper's numeric
   constants. The caller passes every such value.
2. **`alpha` is always a parameter**, in seconds, never hardcoded. The capture
   pipeline computes it at runtime as
   `alpha = (patch_size_m / achieved_speed_mps) / 2` and records the achieved
   speed and computed alpha in run metadata.
3. **No scipy.** Welch is implemented with numpy (`np.fft.rfft`). Do not try to
   "fix" scipy in any environment. The PSD backend is injectable via
   `psd_fn(x, fs) -> (freqs, psd)` so `scipy.signal.welch` (or another
   estimator) can be swapped in later **without changing callers**.
4. **Mp (energy) is not here and will not be** unless it is computed from a
   real measured battery current/voltage stream. The simulation has no battery
   model — see `docs/plans/HERCULES_PILOT_PLAN.md` §7.

## Tests

```
python3 -m pytest ml/terrain_costs/test_labels.py -v      # or:
python3 ml/terrain_costs/test_labels.py
```

23 synthetic tests, validated against analytically known quantities: sinusoid
total power `A²/2`, Parseval (∫ PSD df == variance), exact `‖[wx, wy]‖` for
constant rates, Gaussian-kernel partition of unity, `alpha` actually changing
the window, `psd_fn` injection. `test_welch_matches_scipy_if_available` also
cross-checks against `scipy.signal.welch` to `rtol=1e-6` when scipy happens to
import (it is not a dependency).
