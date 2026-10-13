"""Explicit sensor intervals. Spatial image centres need not be time midpoints."""
import numpy as np

from .labels import compute_momega, compute_mz


def interval_indices(timestamps, start, end, *, min_samples=16, max_gap_s=0.05):
    """Return indices for the closed measured interval, refusing extrapolation/gaps."""
    t = np.asarray(timestamps, dtype=float)
    if t.ndim != 1 or len(t) < 2 or not np.isfinite(t).all() or np.any(np.diff(t) <= 0):
        raise ValueError('timestamps must be finite and strictly increasing')
    if not np.isfinite([start, end]).all() or end <= start:
        raise ValueError('invalid interval endpoints')
    if start < t[0] or end > t[-1]:
        raise ValueError('incomplete sensor interval')
    lo, hi = np.searchsorted(t, [start, end], side='left')
    hi = int(np.searchsorted(t, end, side='right'))
    # Include the brackets when checking gaps: a gap at an interval edge is still a gap.
    if hi - lo < min_samples or np.max(np.diff(t[max(0, lo-1):min(len(t), hi+1)])) > max_gap_s:
        raise ValueError('too few samples or gapped sensor interval')
    return int(lo), hi


def interval_labels(az, gx, gy, timestamps, start, end, sample_rate, *, band=(1., 20.)):
    """Measured scalar labels over exactly [start,end], without label smoothing."""
    lo, hi = interval_indices(timestamps, start, end)
    t = np.asarray(timestamps)[lo:hi]
    arrays = [np.asarray(v)[lo:hi] for v in (az, gx, gy)]
    if any(len(v) != len(t) or not np.isfinite(v).all() for v in arrays):
        raise ValueError('nonfinite or missing sensor values')
    if not 0 < band[0] < band[1] < sample_rate / 2:
        raise ValueError('band must lie strictly below native Nyquist')
    half = (end-start)/2
    return {
        'Mz': compute_mz(arrays[0], t, sample_rate, half, freq_band=band, smooth=False),
        'Momega': compute_momega(arrays[1], arrays[2], t, half, smooth=False),
        't_start': float(start), 't_end': float(end), 'imu_center_t': float((start+end)/2),
        'imu_samples': hi-lo,
    }
