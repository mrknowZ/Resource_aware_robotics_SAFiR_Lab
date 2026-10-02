"""Self-supervised terrain-cost labels (Mz vibration, Momega bumpiness, Mp_sim
commanded-tractive-energy proxy).

Pure, sim-agnostic function library. Implements the scalar self-supervised
labels from:

    J.-M. Fortin et al., "UAV-Assisted Self-Supervised Terrain Awareness for
    Off-Road Navigation", ICRA 2025 (arXiv:2409.18253).

Design rules (do not break these -- the real Jackal pipeline will import the
SAME functions):

* Nothing here knows about HERCULES, AirSim, ROS, a sample count, a robot
  length, a patch size, or the base paper's numeric constants. Every such
  value is passed in by the caller.
* ``alpha`` (half the integration window, in seconds) is ALWAYS a parameter.
  It is never read from a config or hardcoded from the paper. The capture
  pipeline computes it at runtime as ``(patch_size_m / achieved_speed_mps) / 2``
  and passes it here.
* Welch's PSD is implemented with numpy only (segment -> Hann window -> rFFT ->
  average periodograms). No scipy. The PSD estimator is injectable via
  ``psd_fn`` so ``scipy.signal.welch`` (or any other backend) can be swapped in
  later WITHOUT changing callers:

      def psd_fn(x, fs) -> (freqs, psd_density_one_sided)

Only dependency: numpy.
"""

from __future__ import annotations

from typing import Callable, Optional, Sequence, Tuple

import numpy as np

__all__ = [
    "welch_psd",
    "band_power",
    "gaussian_smooth_1d",
    "compute_mz",
    "compute_momega",
    "compute_mp_sim",
]

# numpy>=2 renamed trapz -> trapezoid; keep working on both.
_trapz: Callable = getattr(np, "trapezoid", None) or np.trapz

PsdFn = Callable[[np.ndarray, float], Tuple[np.ndarray, np.ndarray]]


# --------------------------------------------------------------------------- #
# Welch power spectral density (numpy only)                                    #
# --------------------------------------------------------------------------- #
def _periodic_hann(n: int) -> np.ndarray:
    """Periodic (DFT-even) Hann window, matching scipy's welch default."""
    if n == 1:
        return np.ones(1)
    return 0.5 - 0.5 * np.cos(2.0 * np.pi * np.arange(n) / n)


def _default_nperseg(n_samples: int) -> int:
    # 256 is a reasonable default: at 200 Hz -> ~0.78 Hz resolution, fine for a
    # 1-30 Hz band, and short enough to average a few segments inside a ~1-2 s
    # half-window. Callers can override.
    return int(min(256, max(8, n_samples)))


def welch_psd(
    x: Sequence[float],
    fs: float,
    nperseg: Optional[int] = None,
    noverlap: Optional[int] = None,
    *,
    detrend: str = "constant",
) -> Tuple[np.ndarray, np.ndarray]:
    """One-sided power spectral *density* via Welch's method, numpy only.

    Matches ``scipy.signal.welch(x, fs, window='hann', nperseg=nperseg,
    noverlap=noverlap, detrend='constant', scaling='density', average='mean')``
    to within floating-point / segmentation differences.

    Returns
    -------
    freqs : np.ndarray  (Hz, length nperseg//2 + 1)
    psd   : np.ndarray  (units of x**2 / Hz)
    """
    x = np.asarray(x, dtype=float)
    n = x.size
    if n == 0:
        raise ValueError("welch_psd: empty input")
    if fs <= 0:
        raise ValueError("welch_psd: fs must be positive")

    if nperseg is None:
        nperseg = _default_nperseg(n)
    nperseg = int(min(nperseg, n))
    if nperseg < 2:
        # Degenerate: not enough data for a spectrum.
        return np.array([0.0]), np.array([0.0])

    if noverlap is None:
        noverlap = nperseg // 2
    noverlap = int(min(max(noverlap, 0), nperseg - 1))
    step = nperseg - noverlap

    win = _periodic_hann(nperseg)
    win_norm = np.sum(win ** 2)  # for density scaling
    scale = 1.0 / (fs * win_norm)

    starts = range(0, n - nperseg + 1, step)
    segs = []
    for s in starts:
        seg = x[s : s + nperseg]
        if detrend == "constant":
            seg = seg - seg.mean()
        elif detrend not in (None, "none", False):
            raise ValueError(f"welch_psd: unsupported detrend {detrend!r}")
        spec = np.fft.rfft(seg * win)
        p = (spec.real ** 2 + spec.imag ** 2) * scale
        # one-sided: double everything except DC and (for even nperseg) Nyquist
        if nperseg % 2 == 0:
            p[1:-1] *= 2.0
        else:
            p[1:] *= 2.0
        segs.append(p)

    psd = np.mean(np.asarray(segs), axis=0)
    freqs = np.fft.rfftfreq(nperseg, d=1.0 / fs)
    return freqs, psd


def band_power(freqs: np.ndarray, psd: np.ndarray, f_lo: float, f_hi: float) -> float:
    """Integrate a PSD density over [f_lo, f_hi] (trapezoid rule)."""
    freqs = np.asarray(freqs, dtype=float)
    psd = np.asarray(psd, dtype=float)
    mask = (freqs >= f_lo) & (freqs <= f_hi)
    if mask.sum() < 2:
        return 0.0
    return float(_trapz(psd[mask], freqs[mask]))


# --------------------------------------------------------------------------- #
# 1-D discrete Gaussian smoothing along the sequence of points of interest     #
# --------------------------------------------------------------------------- #
def gaussian_smooth_1d(values: Sequence[float], sigma: float) -> np.ndarray:
    """Convolve a 1-D sequence with a normalized discrete Gaussian (reflect
    edges). ``sigma`` is in units of samples (i.e. spacing between points of
    interest). ``sigma <= 0`` returns the input unchanged.

    The base paper smooths each metric with N(0, 0.5**2); pass sigma=0.5.
    """
    v = np.asarray(values, dtype=float)
    if sigma is None or sigma <= 0 or v.size < 2:
        return v.copy()
    radius = int(max(1, np.ceil(3.0 * sigma)))
    k = np.arange(-radius, radius + 1)
    kernel = np.exp(-0.5 * (k / sigma) ** 2)
    kernel /= kernel.sum()
    padded = np.pad(v, radius, mode="reflect")
    return np.convolve(padded, kernel, mode="valid")


def _smooth_finite(values: np.ndarray, finite: np.ndarray, sigma: float) -> np.ndarray:
    """Gaussian smoothing that ignores missing (non-finite) entries: normalised convolution, i.e. smooth the values
    with missing set to 0, smooth the validity mask, divide. Identical to gaussian_smooth_1d when nothing is missing.
    2026-10-02 review: smoothing the zero-filled values alone pulled neighbours of a missing window towards 0
    (0.5 -> 0.393), contradicting "never zero-filled"."""
    num = gaussian_smooth_1d(np.where(finite, values, 0.0), sigma)
    den = gaussian_smooth_1d(finite.astype(float), sigma)
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.where(den > 0, num / np.where(den > 0, den, 1.0), np.nan)


# --------------------------------------------------------------------------- #
# Mz -- vibration                                                              #
# --------------------------------------------------------------------------- #
def compute_mz(
    accel_z: Sequence[float],
    timestamps: Sequence[float],
    sample_rate: float,
    alpha: float,
    query_times: Optional[Sequence[float]] = None,
    *,
    freq_band: Tuple[float, float] = (1.0, 30.0),
    nperseg: Optional[int] = None,
    noverlap: Optional[int] = None,
    smooth: bool = True,
    gaussian_sigma: float = 0.5,
    min_window_samples: int = 16,
    psd_fn: Optional[PsdFn] = None,
):
    """Vibration label ``Mz = ln(1 + B)``.

    ``B`` is the band power of the vertical acceleration over ``freq_band`` Hz,
    from a Welch PSD taken over the window ``W = [t - alpha, t + alpha]``.

    Parameters
    ----------
    accel_z, timestamps : 1-D sequences of equal length. ``timestamps`` in
        seconds, strictly increasing. Gravity/DC offset is fine -- each Welch
        segment is mean-detrended.
    sample_rate : Hz, used as ``fs`` for the PSD.
    alpha : half-window in **seconds**. Caller-computed, never hardcoded.
    query_times : if ``None``, treat the whole input as one window and return a
        single ``float``. Otherwise return ``np.ndarray`` with one Mz per query
        time, each over ``[qt - alpha, qt + alpha]``.
    freq_band : (f_lo, f_hi) integration band in Hz.
    smooth, gaussian_sigma : 1-D Gaussian smoothing along ``query_times``
        (ignored for the scalar path). sigma is in query-point spacings.
    min_window_samples : windows with fewer samples yield ``np.nan``.
    psd_fn : optional ``psd_fn(x, fs) -> (freqs, psd)`` to replace the built-in
        numpy Welch (e.g. ``scipy.signal.welch``). Signature is backend-neutral.

    Returns
    -------
    float  (query_times is None)  or  np.ndarray of shape (len(query_times),)
    """
    accel_z = np.asarray(accel_z, dtype=float)
    timestamps = np.asarray(timestamps, dtype=float)
    if accel_z.shape != timestamps.shape:
        raise ValueError("compute_mz: accel_z and timestamps must have equal length")
    if alpha <= 0:
        raise ValueError("compute_mz: alpha must be positive (seconds)")
    f_lo, f_hi = freq_band

    def _psd(x: np.ndarray):
        if psd_fn is not None:
            return psd_fn(x, sample_rate)
        return welch_psd(x, sample_rate, nperseg=nperseg, noverlap=noverlap)

    def _mz_over(x: np.ndarray) -> float:
        if x.size < min_window_samples:
            return float("nan")
        freqs, psd = _psd(x)
        b = band_power(freqs, psd, f_lo, f_hi)
        return float(np.log1p(max(b, 0.0)))

    if query_times is None:
        return _mz_over(accel_z)

    query_times = np.asarray(query_times, dtype=float)
    out = np.empty(query_times.shape, dtype=float)
    for i, qt in enumerate(query_times):
        m = (timestamps >= qt - alpha) & (timestamps <= qt + alpha)
        out[i] = _mz_over(accel_z[m])

    if smooth:
        finite = np.isfinite(out)
        if finite.any():
            sm = _smooth_finite(out, finite, gaussian_sigma)
            out = np.where(finite, sm, out)
    return out


# --------------------------------------------------------------------------- #
# Momega -- bumpiness (roll/pitch angular-rate magnitude)                      #
# --------------------------------------------------------------------------- #
def compute_momega(
    wx: Sequence[float],
    wy: Sequence[float],
    timestamps: Sequence[float],
    alpha: float,
    query_times: Optional[Sequence[float]] = None,
    *,
    reduce: str = "mean",
    smooth: bool = True,
    gaussian_sigma: float = 0.5,
    min_window_samples: int = 4,
):
    """Bumpiness label ``Momega`` from the roll/pitch angular rates.

    Per sample ``m(t) = sqrt(wx(t)**2 + wy(t)**2)`` (the norm of ``[wx, wy]``,
    exactly the base paper's definition). The per-window label is the window
    reduction of ``m``:

    * ``reduce="mean"`` (default): mean of ``m`` over ``[t - alpha, t + alpha]``.
    * ``reduce="rms"``           : root-mean-square of ``m``.

    ``query_times=None`` -> single ``float`` over the whole input.
    Otherwise -> ``np.ndarray``, one value per query time, optionally
    Gaussian-smoothed along the query sequence.
    """
    wx = np.asarray(wx, dtype=float)
    wy = np.asarray(wy, dtype=float)
    timestamps = np.asarray(timestamps, dtype=float)
    if not (wx.shape == wy.shape == timestamps.shape):
        raise ValueError("compute_momega: wx, wy, timestamps must have equal length")
    if alpha <= 0:
        raise ValueError("compute_momega: alpha must be positive (seconds)")
    if reduce not in ("mean", "rms"):
        raise ValueError(f"compute_momega: unknown reduce {reduce!r}")

    mag = np.sqrt(wx ** 2 + wy ** 2)

    def _reduce(v: np.ndarray) -> float:
        if v.size < min_window_samples:
            return float("nan")
        if reduce == "mean":
            return float(np.mean(v))
        return float(np.sqrt(np.mean(v ** 2)))

    if query_times is None:
        return _reduce(mag)

    query_times = np.asarray(query_times, dtype=float)
    out = np.empty(query_times.shape, dtype=float)
    for i, qt in enumerate(query_times):
        m = (timestamps >= qt - alpha) & (timestamps <= qt + alpha)
        out[i] = _reduce(mag[m])

    if smooth:
        finite = np.isfinite(out)
        if finite.any():
            sm = _smooth_finite(out, finite, gaussian_sigma)
            out = np.where(finite, sm, out)
    return out


# --------------------------------------------------------------------------- #
# Mp_sim -- commanded tractive energy PROXY (simulation only)                  #
# --------------------------------------------------------------------------- #
def compute_mp_sim(
    throttle: Sequence[float],
    speed: Sequence[float],
    timestamps: Sequence[float],
    alpha: float,
    query_times: Optional[Sequence[float]] = None,
    *,
    max_gap_s: float = 0.5,
    smooth: bool = True,
    gaussian_sigma: float = 0.5,
):
    """Commanded tractive-energy proxy ``Mp_sim`` over ``[t - alpha, t + alpha]``.

    NOT the paper's measured power metric Mp: the simulator has no battery. Its
    engine torque follows the throttle (flat torque curve), so the commanded
    tractive energy over the window is proportional to

        Mp_sim = integral of max(throttle(t), 0) * max(speed(t), 0) dt

    in units of throttle * m. Each control-log row is a command that holds until
    the next row (zero-order hold, which is how the controller applies it), and
    the hold intervals are clipped to the window. Negative throttle (brake mode
    on the skid-steer Husky) counts as 0.

    A window is ``nan`` (no value -- never zero-filled) if the log does not
    cover it (first row after ``t - alpha`` or last row before ``t + alpha``) or
    if two consecutive rows touching the window are more than ``max_gap_s``
    apart. Default 0.5 s: the capture loop (scripts/drive_straight_capture.py)
    pauses 0.30-0.34 s at every drone image (~1.25 s apart, measured on all
    2026-10-02 captures), during which the simulator keeps applying the last
    command, so the hold is exact for the throttle (the speed is held from the
    last tick). A longer silence is treated as missing data.

    ``query_times=None`` -> one ``float`` over the whole log span (``alpha`` is
    then ignored). Otherwise one value per query time, optionally Gaussian-
    smoothed along the query sequence (nan entries are left as nan).
    """
    thr = np.asarray(throttle, dtype=float)
    spd = np.asarray(speed, dtype=float)
    ts = np.asarray(timestamps, dtype=float)
    if not (thr.shape == spd.shape == ts.shape) or thr.ndim != 1:
        raise ValueError("compute_mp_sim: throttle, speed, timestamps must be equal-length 1-D")
    if ts.size < 2 or np.any(np.diff(ts) <= 0):
        raise ValueError("compute_mp_sim: need >= 2 strictly increasing timestamps")
    if query_times is not None and (alpha is None or not alpha > 0):
        raise ValueError("compute_mp_sim: alpha must be positive (seconds)")
    power = np.clip(thr, 0.0, None) * np.clip(spd, 0.0, None)

    def _over(lo: float, hi: float) -> float:
        if not (np.isfinite(lo) and np.isfinite(hi)) or ts[0] > lo or ts[-1] < hi:
            return float("nan")
        # rows whose hold interval [ts[i], ts[i+1]) overlaps [lo, hi]
        i0 = int(np.searchsorted(ts, lo, side="right")) - 1
        i1 = int(np.searchsorted(ts, hi, side="left"))
        i1 = min(i1, ts.size - 1)
        if np.any(np.diff(ts[i0:i1 + 1]) > max_gap_s):
            return float("nan")
        total = 0.0
        for i in range(i0, i1):
            a, b = max(ts[i], lo), min(ts[i + 1], hi)
            if b > a:
                total += power[i] * (b - a)
        return float(total)

    if query_times is None:
        return _over(float(ts[0]), float(ts[-1]))

    q = np.asarray(query_times, dtype=float)
    out = np.array([_over(t - alpha, t + alpha) for t in q], dtype=float)
    if smooth:
        finite = np.isfinite(out)
        if finite.any():
            sm = _smooth_finite(out, finite, gaussian_sigma)
            out = np.where(finite, sm, out)
    return out
