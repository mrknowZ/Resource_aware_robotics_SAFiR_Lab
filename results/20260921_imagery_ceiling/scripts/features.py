"""Feature extractors for the imagery-ceiling investigation.

`colour7` is copied verbatim (same formulas) from scripts/colour_ridge_baseline.py
so Part 1's degraded-resolution features are directly comparable to the
established 64x64 baseline. Every other family is new, built for Part 2/3.
"""
import numpy as np
from PIL import Image

COLOUR7_NAMES = ['mean_r', 'mean_g', 'mean_b', 'greenness', 'brightness',
                  'colour_spread', 'overall_std']


def colour7_from_array(a):
    """a: HxWx3 float array in [0,1]. Same formulas as colour_ridge_baseline.py."""
    r, g, b = a[..., 0].mean(), a[..., 1].mean(), a[..., 2].mean()
    grey = a.mean(axis=2)
    return np.array([r, g, b, g - (r + b) / 2.0, (r + g + b) / 3.0,
                      max(r, g, b) - min(r, g, b), grey.std()])


def load_rgb01(path):
    return np.asarray(Image.open(path).convert('RGB'), dtype=np.float64) / 255.0


def resize_box(img_or_array, size):
    """Degrade resolution to size x size using PIL's box (area-average) filter.

    Box filter is the correct simulator of "fewer sensor pixels": each output
    pixel is the mean of the source pixels it covers, so a 1x1 output is
    exactly the whole-image mean colour.
    """
    if isinstance(img_or_array, np.ndarray):
        img = Image.fromarray(np.uint8(np.clip(img_or_array * 255.0, 0, 255)))
    else:
        img = img_or_array
    if size == img.size[0] and size == img.size[1]:
        return img
    return img.resize((size, size), resample=Image.Resampling.BOX)


def colour7_at_resolution(path, size, native_size=64):
    a = load_rgb01(path)
    if size != native_size:
        img = resize_box(a, size)
        a = np.asarray(img, dtype=np.float64) / 255.0
    return colour7_from_array(a)


# ---------------------------------------------------------------------------
# Colour space families (Part 2)
# ---------------------------------------------------------------------------

HSV_NAMES = ['hsv_h_cos', 'hsv_h_sin', 'hsv_s_mean', 'hsv_v_mean',
             'hsv_s_std', 'hsv_v_std']


def hsv_features(path):
    hsv = np.asarray(Image.open(path).convert('HSV'), dtype=np.float64)
    h, s, v = hsv[..., 0] / 255.0, hsv[..., 1] / 255.0, hsv[..., 2] / 255.0
    theta = h * 2 * np.pi
    # circular mean of hue avoids the 0/1 wrap-around discontinuity
    h_cos, h_sin = np.cos(theta).mean(), np.sin(theta).mean()
    return np.array([h_cos, h_sin, s.mean(), v.mean(), s.std(), v.std()])


LAB_NAMES = ['lab_l_mean', 'lab_a_mean', 'lab_b_mean',
             'lab_l_std', 'lab_a_std', 'lab_b_std']


def lab_features(path):
    lab = np.asarray(Image.open(path).convert('LAB'), dtype=np.float64)
    L, a, b = lab[..., 0], lab[..., 1], lab[..., 2]
    return np.array([L.mean(), a.mean(), b.mean(), L.std(), a.std(), b.std()])


# ---------------------------------------------------------------------------
# Texture families (Part 2)
# ---------------------------------------------------------------------------

GRAD_NAMES = ['grad_mag_mean', 'grad_mag_std']


def gradient_features(path):
    a = load_rgb01(path)
    grey = a.mean(axis=2)
    gy, gx = np.gradient(grey)
    mag = np.sqrt(gx ** 2 + gy ** 2)
    return np.array([mag.mean(), mag.std()])


N_LBP_BINS = 10  # 9 uniform-pattern bins (0..8 ones-transitions groups) + 1 non-uniform bin


def _lbp_uniform_codes():
    """Map each of the 256 8-bit LBP codes to a uniform-pattern bin (0-8) or 9 (non-uniform)."""
    table = np.zeros(256, dtype=int)
    for code in range(256):
        bits = [(code >> k) & 1 for k in range(8)]
        transitions = sum(bits[k] != bits[(k + 1) % 8] for k in range(8))
        if transitions <= 2:
            table[code] = sum(bits)  # number of 1-bits: 0..8
        else:
            table[code] = 9
    return table


_LBP_TABLE = _lbp_uniform_codes()


def lbp_histogram(path):
    """Uniform LBP (P=8, R=1) histogram, normalised, on the greyscale patch."""
    a = load_rgb01(path)
    grey = (a.mean(axis=2) * 255.0)
    H, W = grey.shape
    center = grey[1:-1, 1:-1]
    offsets = [(-1, -1), (-1, 0), (-1, 1), (0, 1), (1, 1), (1, 0), (1, -1), (0, -1)]
    code = np.zeros_like(center, dtype=int)
    for k, (dy, dx) in enumerate(offsets):
        neighbour = grey[1 + dy:H - 1 + dy, 1 + dx:W - 1 + dx]
        code |= (neighbour >= center).astype(int) << k
    bins = _LBP_TABLE[code.ravel()]
    hist = np.bincount(bins, minlength=N_LBP_BINS).astype(float)
    hist /= hist.sum()
    return hist


LBP_NAMES = [f'lbp_bin{k}' for k in range(N_LBP_BINS)]


FFT_NAMES = ['fft_band0_low', 'fft_band1_midlow', 'fft_band2_midhigh', 'fft_band3_high']


def fft_band_energies(path, n_bands=4):
    """Radially-binned power-spectrum energy fractions (excludes DC), on greyscale."""
    a = load_rgb01(path)
    grey = a.mean(axis=2)
    grey = grey - grey.mean()
    F = np.fft.fftshift(np.fft.fft2(grey))
    P = np.abs(F) ** 2
    H, W = grey.shape
    cy, cx = H // 2, W // 2
    yy, xx = np.mgrid[0:H, 0:W]
    r = np.sqrt((yy - cy) ** 2 + (xx - cx) ** 2)
    r_max = r.max()
    P_flat = P.copy()
    P_flat[cy, cx] = 0.0  # drop DC (mean already captured by colour features)
    total = P_flat.sum()
    edges = np.linspace(0, r_max, n_bands + 1)
    energies = np.zeros(n_bands)
    for k in range(n_bands):
        mask = (r >= edges[k]) & (r < edges[k + 1] if k < n_bands - 1 else r <= edges[k + 1])
        energies[k] = P_flat[mask].sum()
    if total > 0:
        energies = energies / total
    return energies


FAMILIES = {
    'colour7': (COLOUR7_NAMES, lambda p: colour7_from_array(load_rgb01(p))),
    'hsv': (HSV_NAMES, hsv_features),
    'lab': (LAB_NAMES, lab_features),
    'gradient': (GRAD_NAMES, gradient_features),
    'lbp': (LBP_NAMES, lbp_histogram),
    'fft': (FFT_NAMES, fft_band_energies),
}
