"""Synthetic unit tests for ml/terrain_costs/labels.py.

No scipy. Run with:  python3 -m pytest ml/terrain_costs/test_labels.py -v
or standalone:        python3 ml/terrain_costs/test_labels.py

Correctness is checked against *analytically known* quantities:
* a pure sinusoid A*sin(2*pi*f0*t) has total power A**2/2, concentrated at f0;
* Parseval: integral of the one-sided density PSD == signal variance;
* ||[wx, wy]|| for constant rates is exactly sqrt(wx**2 + wy**2).
"""

from __future__ import annotations

import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
from labels import (  # noqa: E402
    band_power,
    compute_momega,
    compute_mp_sim,
    compute_mz,
    gaussian_smooth_1d,
    welch_psd,
)

FS = 200.0


def _sine(freq, amp, dur, fs=FS, phase=0.0):
    t = np.arange(0.0, dur, 1.0 / fs)
    return t, amp * np.sin(2.0 * np.pi * freq * t + phase)


# --------------------------------------------------------------------------- #
# welch_psd                                                                    #
# --------------------------------------------------------------------------- #
def test_welch_peak_location():
    _, x = _sine(10.0, 1.0, 20.0)
    freqs, psd = welch_psd(x, FS, nperseg=1024)
    df = freqs[1] - freqs[0]
    assert abs(freqs[np.argmax(psd)] - 10.0) <= df


def test_welch_parseval_sine():
    # Integral of one-sided density PSD == variance of the signal (== A**2/2).
    _, x = _sine(12.0, 2.0, 30.0)
    freqs, psd = welch_psd(x, FS, nperseg=2048)
    integ = np.trapezoid(psd, freqs) if hasattr(np, "trapezoid") else np.trapz(psd, freqs)
    assert np.isclose(integ, np.var(x), rtol=0.05), (integ, np.var(x))


def test_welch_parseval_white_noise():
    rng = np.random.default_rng(0)
    x = rng.standard_normal(200_000) * 3.0  # variance ~ 9
    freqs, psd = welch_psd(x, FS, nperseg=1024)
    integ = np.trapezoid(psd, freqs) if hasattr(np, "trapezoid") else np.trapz(psd, freqs)
    assert np.isclose(integ, np.var(x), rtol=0.05), (integ, np.var(x))


def test_welch_white_noise_is_flat():
    rng = np.random.default_rng(1)
    x = rng.standard_normal(200_000)
    freqs, psd = welch_psd(x, FS, nperseg=1024)
    band = (freqs > 5) & (freqs < 90)
    # flat spectrum: std across the band well under the mean level
    assert np.std(psd[band]) / np.mean(psd[band]) < 0.15


def test_welch_matches_scipy_if_available():
    try:
        from scipy.signal import welch as scipy_welch  # noqa: F401
    except Exception:
        return  # scipy intentionally absent in this project; nothing to compare
    rng = np.random.default_rng(2)
    x = rng.standard_normal(20_000)
    f_ours, p_ours = welch_psd(x, FS, nperseg=512, noverlap=256)
    f_sp, p_sp = scipy_welch(x, FS, window="hann", nperseg=512, noverlap=256,
                             detrend="constant", scaling="density", average="mean")
    assert np.allclose(f_ours, f_sp)
    assert np.allclose(p_ours, p_sp, rtol=1e-6, atol=1e-12)


# --------------------------------------------------------------------------- #
# band_power                                                                   #
# --------------------------------------------------------------------------- #
def test_band_power_sine_in_band():
    _, x = _sine(12.0, 2.0, 30.0)          # total power A**2/2 = 2.0
    freqs, psd = welch_psd(x, FS, nperseg=2048)
    b = band_power(freqs, psd, 1.0, 30.0)
    assert np.isclose(b, 2.0, rtol=0.1), b


def test_band_power_sine_out_of_band():
    _, x = _sine(60.0, 2.0, 30.0)          # peak at 60 Hz, outside [1, 30]
    freqs, psd = welch_psd(x, FS, nperseg=2048)
    b = band_power(freqs, psd, 1.0, 30.0)
    assert b < 0.02 * 2.0, b


def test_band_power_two_tones_additive():
    t = np.arange(0.0, 30.0, 1.0 / FS)
    x = 1.0 * np.sin(2 * np.pi * 8 * t) + 1.5 * np.sin(2 * np.pi * 45 * t)
    freqs, psd = welch_psd(x, FS, nperseg=4096)
    b_low = band_power(freqs, psd, 1.0, 30.0)     # only the 8 Hz tone -> 0.5
    b_all = band_power(freqs, psd, 1.0, 99.0)     # both -> 0.5 + 1.125
    assert np.isclose(b_low, 0.5, rtol=0.12), b_low
    assert np.isclose(b_all, 0.5 + 1.125, rtol=0.12), b_all


# --------------------------------------------------------------------------- #
# compute_mz                                                                   #
# --------------------------------------------------------------------------- #
def test_compute_mz_scalar_known_value():
    # A=2, f0=12 -> B ~ 2.0 -> Mz ~ ln(3) ~ 1.0986
    t, x = _sine(12.0, 2.0, 20.0)
    mz = compute_mz(x, t, FS, alpha=1.0)
    assert np.isclose(mz, np.log1p(2.0), rtol=0.1), mz


def test_compute_mz_flat_ground_near_zero():
    rng = np.random.default_rng(3)
    t = np.arange(0.0, 20.0, 1.0 / FS)
    x = 1e-4 * rng.standard_normal(t.size) - 9.81  # tiny wobble + gravity offset
    mz = compute_mz(x, t, FS, alpha=1.0)
    assert mz < 1e-3, mz  # detrending removes gravity; almost no band power


def test_compute_mz_query_times_low_then_high():
    fs = FS
    t = np.arange(0.0, 24.0, 1.0 / fs)
    quiet = 1e-3 * np.sin(2 * np.pi * 12 * t)
    loud = 1.5 * np.sin(2 * np.pi * 12 * t)
    x = np.where(t < 12.0, quiet, loud) - 9.81
    q = np.array([4.0, 8.0, 16.0, 20.0])
    mz = compute_mz(x, t, fs, alpha=1.5, query_times=q, smooth=False)
    assert mz.shape == q.shape
    assert np.all(mz[:2] < 0.02), mz
    assert np.all(mz[2:] > 0.5), mz


def test_compute_mz_alpha_is_a_real_parameter():
    # Loud everywhere EXCEPT a 1 s silent notch centred on the query. A narrow
    # window sees only the notch (Mz ~ 0); a wide window pulls in the
    # surrounding vibration (Mz high). The label must move with alpha, and in
    # the physically correct direction.
    fs = FS
    t = np.arange(0.0, 20.0, 1.0 / fs)
    loud = 2.0 * np.sin(2 * np.pi * 12 * t)
    silent_notch = (t > 9.5) & (t < 10.5)
    x = np.where(silent_notch, 0.0, loud)
    near = compute_mz(x, t, fs, alpha=0.4, query_times=[10.0], smooth=False)[0]
    far = compute_mz(x, t, fs, alpha=4.0, query_times=[10.0], smooth=False)[0]
    assert near < 0.05, near
    assert far > near + 0.5, (near, far)


def test_compute_mz_psd_fn_injection():
    # Inject a trivial PSD backend: flat density C over [0, fs/2] -> band power
    # over [1, 30] is C * 29. Confirms callers can swap in scipy later.
    C = 0.01
    calls = {"n": 0}

    def fake_psd(x, fs):
        calls["n"] += 1
        freqs = np.arange(0.0, fs / 2.0 + 1e-9, 0.02)   # fine grid
        return freqs, np.full_like(freqs, C)

    t = np.arange(0.0, 10.0, 1.0 / FS)
    mz = compute_mz(np.zeros_like(t), t, FS, alpha=1.0, psd_fn=fake_psd)
    assert calls["n"] == 1                              # backend actually used
    assert np.isclose(mz, np.log1p(C * 29.0), rtol=0.01), mz


def test_compute_mz_short_window_is_nan():
    t = np.arange(0.0, 10.0, 1.0 / FS)
    x = np.sin(2 * np.pi * 12 * t)
    out = compute_mz(x, t, FS, alpha=0.01, query_times=[5.0], smooth=False)
    assert np.isnan(out[0])


def test_compute_mz_length_mismatch_raises():
    try:
        compute_mz(np.zeros(10), np.zeros(9), FS, alpha=1.0)
    except ValueError:
        return
    raise AssertionError("expected ValueError on length mismatch")


# --------------------------------------------------------------------------- #
# compute_momega                                                               #
# --------------------------------------------------------------------------- #
def test_momega_constant_rates_exact():
    n = 500
    t = np.arange(n) / FS
    out = compute_momega(np.full(n, 0.3), np.full(n, 0.4), t, alpha=1.0)
    assert np.isclose(out, 0.5, atol=1e-9), out


def test_momega_zero():
    n = 500
    t = np.arange(n) / FS
    assert compute_momega(np.zeros(n), np.zeros(n), t, alpha=1.0) == 0.0


def test_momega_rms_vs_mean():
    n = 4000
    t = np.arange(n) / FS
    wx = np.sin(2 * np.pi * 2.0 * t)      # |wx| in [0, 1]
    wy = np.zeros(n)
    mean_v = compute_momega(wx, wy, t, alpha=1.0, reduce="mean")
    rms_v = compute_momega(wx, wy, t, alpha=1.0, reduce="rms")
    assert np.isclose(mean_v, 2.0 / np.pi, rtol=0.02), mean_v   # mean |sin| = 2/pi
    assert np.isclose(rms_v, np.sqrt(0.5), rtol=0.02), rms_v    # rms sin = 1/sqrt2


def test_momega_query_times_low_then_high():
    fs = FS
    t = np.arange(0.0, 24.0, 1.0 / fs)
    wx = np.where(t < 12.0, 0.01, 0.5) * np.sin(2 * np.pi * 3 * t)
    wy = np.where(t < 12.0, 0.01, 0.5) * np.cos(2 * np.pi * 3 * t)
    q = np.array([4.0, 8.0, 16.0, 20.0])
    out = compute_momega(wx, wy, t, alpha=1.5, query_times=q, smooth=False)
    assert np.all(out[:2] < 0.05), out
    assert np.all(out[2:] > 0.2), out


# --------------------------------------------------------------------------- #
# gaussian_smooth_1d                                                           #
# --------------------------------------------------------------------------- #
def test_gaussian_smooth_preserves_mean_and_partitions_unity():
    rng = np.random.default_rng(4)
    v = rng.standard_normal(200)
    s = gaussian_smooth_1d(v, sigma=0.5)
    assert np.isclose(s.mean(), v.mean(), atol=0.05)
    assert s.shape == v.shape
    # impulse response sums to 1
    imp = np.zeros(51)
    imp[25] = 1.0
    assert np.isclose(gaussian_smooth_1d(imp, 0.5).sum(), 1.0, atol=1e-9)


def test_gaussian_smooth_sigma_zero_is_identity():
    v = np.array([1.0, 5.0, 2.0, 9.0])
    assert np.allclose(gaussian_smooth_1d(v, 0.0), v)


def test_gaussian_smooth_reduces_variation():
    v = np.tile([0.0, 1.0], 50)  # alternating -> high local variation
    s = gaussian_smooth_1d(v, sigma=1.0)
    assert np.std(s) < np.std(v)


# --------------------------------------------------------------------------- #
# no scipy in the module source                                                #
# --------------------------------------------------------------------------- #
def test_module_is_numpy_only():
    src = open(os.path.join(os.path.dirname(__file__), "labels.py")).read()
    assert "import scipy" not in src
    assert "from scipy" not in src


# --------------------------------------------------------------------------- #
# compute_mp_sim (commanded tractive-energy proxy)                             #
# --------------------------------------------------------------------------- #
def test_mp_sim_constant_throttle_speed_known_value():
    t = np.arange(0.0, 20.0, 0.05)  # 20 Hz control log
    thr = np.full_like(t, 0.6)
    spd = np.full_like(t, 0.9)
    alpha = 0.8
    out = compute_mp_sim(thr, spd, t, alpha, query_times=[5.0, 10.0, 12.34], smooth=False)
    assert np.allclose(out, 0.6 * 0.9 * 2 * alpha, atol=1e-9)
    # smoothing a constant sequence leaves it unchanged
    out_s = compute_mp_sim(thr, spd, t, alpha, query_times=[5.0, 10.0, 12.34], smooth=True)
    assert np.allclose(out_s, 0.6 * 0.9 * 2 * alpha, atol=1e-9)


def test_mp_sim_negative_throttle_and_speed_count_zero():
    t = np.arange(0.0, 10.0, 0.1)
    thr = np.where(t < 5.0, 0.5, -0.4)       # brake mode after 5 s
    spd = np.full_like(t, 1.0)
    # window [6, 8] entirely braking -> 0
    assert compute_mp_sim(thr, spd, t, 1.0, query_times=[7.0], smooth=False)[0] == 0.0
    # window [4, 6]: half driving -> 0.5 * 1.0 * 1.0
    assert np.isclose(compute_mp_sim(thr, spd, t, 1.0, query_times=[5.0], smooth=False)[0], 0.5)
    spd_neg = np.full_like(t, -1.0)          # reversing speed counts as 0
    assert compute_mp_sim(np.full_like(t, 0.5), spd_neg, t, 1.0, query_times=[5.0], smooth=False)[0] == 0.0


def test_mp_sim_zero_order_hold_clipped_to_window():
    t = np.array([0.0, 1.0, 2.0, 3.0, 4.0])
    thr = np.array([1.0, 2.0, 3.0, 4.0, 5.0])
    spd = np.ones(5)
    # window [0.5, 2.5]: 0.5 s of 1, 1 s of 2, 0.5 s of 3 = 0.5 + 2 + 1.5 = 4.0
    v = compute_mp_sim(thr, spd, t, 1.0, query_times=[1.5], smooth=False, max_gap_s=1.5)[0]
    assert np.isclose(v, 4.0)


def test_mp_sim_capture_loop_pause_is_held_not_missing():
    # 20 Hz ticks with a 0.3 s pause every 1.25 s (drone image in the loop): hold, value exact for constant inputs
    t = []
    x = 0.0
    while x < 10.0:
        t.append(x)
        x += 0.3 if len(t) % 25 == 0 else 0.05
    t = np.array(t)
    out = compute_mp_sim(np.full_like(t, 0.5), np.full_like(t, 0.9), t, 1.0, query_times=[3.0, 6.0], smooth=False)
    assert np.allclose(out, 0.5 * 0.9 * 2.0)


def test_mp_sim_uncovered_or_gapped_window_is_nan_not_zero():
    t = np.concatenate([np.arange(0.0, 5.0, 0.05), np.arange(6.0, 10.0, 0.05)])  # 1 s gap
    thr = np.full_like(t, 0.5); spd = np.full_like(t, 1.0)
    out = compute_mp_sim(thr, spd, t, 0.5, query_times=[0.2, 2.5, 5.5, 9.8], smooth=False)
    assert np.isnan(out[0])      # starts before the log
    assert np.isclose(out[1], 0.5)
    assert np.isnan(out[2])      # spans the gap
    assert np.isnan(out[3])      # runs past the log end
    # smoothing never fills a nan
    out_s = compute_mp_sim(thr, spd, t, 0.5, query_times=[0.2, 2.5, 5.5, 9.8], smooth=True)
    assert np.isnan(out_s[[0, 2, 3]]).all()


if __name__ == "__main__":
    fns = [v for k, v in sorted(globals().items()) if k.startswith("test_") and callable(v)]
    failed = 0
    for fn in fns:
        try:
            fn()
            print(f"PASS  {fn.__name__}")
        except Exception as e:  # noqa: BLE001
            failed += 1
            print(f"FAIL  {fn.__name__}: {e!r}")
    print(f"\n{len(fns) - failed}/{len(fns)} passed")
    sys.exit(1 if failed else 0)


def test_smoothing_ignores_missing_windows_instead_of_zero_filling():
    # 2026-10-02 review: neighbours of a missing window were pulled towards 0 (0.5 -> 0.393)
    import numpy as np
    from ml.terrain_costs.labels import _smooth_finite, gaussian_smooth_1d
    v = np.array([np.nan, 0.5, np.nan, 0.5, 0.5, 0.5])
    out = _smooth_finite(v, np.isfinite(v), 0.5)
    assert np.allclose(out[[1, 3, 4, 5]], 0.5)
    w = np.array([0.1, 0.4, 0.2, 0.9, 0.3])
    assert np.allclose(_smooth_finite(w, np.isfinite(w), 0.5), gaussian_smooth_1d(w, 0.5))
