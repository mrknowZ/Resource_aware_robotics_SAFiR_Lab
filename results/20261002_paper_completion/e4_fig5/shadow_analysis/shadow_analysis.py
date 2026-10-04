#!/usr/bin/env python3
"""E4 field E: does the deep tree shadow raise the predicted cost? (offline, CPU only, no simulator, no GPU)

Inputs (read only):
  ../costmap/{Mz,Momega,Mp_sim}/resnet18/{costmap.npz,patches.json}   final ResNet18 maps of field E
  ../field_E/frames/fieldE_*_20m.{png,json}                           the 8 nadir frames the maps were built from
  ../field_E/layout.json                                               blob polygons [N, E]
  ../drive_test_analysis/drive_test_summary.json                       measured 3 m windows of the 12 drives
  ../plan_<m>/{drive_plan.json,obstacles.npz}                          plans and their blocked masks
  datasets/20261002_paper_pair_drone_ACD_r7/dataset/                   training patches (all views were used)
Outputs (this folder): shadow_results.json, fig_shadow_map.png, fig_shadow_effect.png, fig_training_luminance.png

Method
  Luminance Y = 0.299 R + 0.587 G + 0.114 B (sRGB 0-255). A pixel is "dark" if Y < T (primary T = 100; also 70, 126, 140).
  Every frame pixel is projected to the 0.25 m map grid with the same homography as build_costmap.py
  (ml.costmap.costmap.nadir_world_to_pixel); per cell: pixel-weighted dark fraction over all frames.
  A map cell's value is the mean of all 1.5 m patches centred within +-0.75 m (fuse_footprints), so the image area that
  drives a cell is a 3 m box with triangular weight; the cell's shadow exposure S = dark fraction convolved with that
  kernel (two 1.5 m box filters). Groups: shadow S >= 0.5, sun S <= 0.05 (cut-offs varied for robustness).
  Bare ground = surface 'smooth' AND >= 1.5 m (Chebyshev) from every blob, so no patch that feeds the cell touches a blob.
  Uncertainty: spatial block bootstrap (blocks of 2.5 m; 1.5 m and 5 m as sensitivity), blocks resampled with
  replacement within each group, 4000 replicates, 95 % percentile intervals. Neighbouring cells share patches, so cells
  are not independent; blocks of >= 2.5 m approximately are. There is ONE shadow (one tree): the interval covers the
  spatial variability within this field, not variation across shadows, sun angles or sites.
"""
import glob
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT))
from ml.costmap.costmap import Grid, dijkstra, nadir_world_to_pixel, path_profile  # noqa: E402

E4 = ROOT / 'results/20261002_paper_completion/e4_fig5'
OUT = Path(__file__).resolve().parent
DS = ROOT / 'datasets/20261002_paper_pair_drone_ACD_r7'
METRICS = ['Mz', 'Momega', 'Mp_sim']
THRESHOLDS = [70, 100, 126, 140]
T0 = 100
SHADOW_CUT, SUN_CUT = 0.5, 0.05
NBOOT = 4000
RNG = np.random.default_rng(0)


def luminance(rgb):
    rgb = np.asarray(rgb, float)
    return 0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2]


def load_maps():
    maps, norm = {}, {}
    for m in METRICS:
        z = np.load(E4 / f'costmap/{m}/resnet18/costmap.npz')
        maps[m] = z['mean']
        norm[m] = json.loads((E4 / f'costmap/{m}/resnet18/patches.json').read_text())['train_config']['normalization']
        surface, g = z['surface'], z['grid']
    x0, y0, cell, rows, cols = g
    grid = Grid(x0, y0, x0 + cols * cell, y0 + rows * cell, cell)
    return maps, norm, surface, grid


def load_frames():
    frames = []
    for p in sorted(glob.glob(str(E4 / 'field_E/frames/fieldE_*_20m.png'))):
        meta = json.loads(Path(p[:-4] + '.json').read_text())
        img = np.asarray(Image.open(p).convert('RGB'), float)
        n, e = meta['drone_husky_frame_ned'][:2]
        h = nadir_world_to_pixel((e, n), math.radians(meta['yaw_deg']), meta['m_per_px'], img.shape[1], img.shape[0])
        frames.append({'name': Path(p).stem, 'rgb': img, 'Y': luminance(img), 'H': h, 'meta': meta})
    return frames


def project_to_grid(frames, grid, bare=None):
    """Per cell: pixel count, sum of Y, dark counts per threshold (all frames pooled), and per-frame dark fraction.
    Also the histogram of Y over bare-ground pixels (threshold choice)."""
    hist = {}
    acc = {'n': np.zeros(grid.shape), 'sumY': np.zeros(grid.shape), **{f'd{t}': np.zeros(grid.shape) for t in THRESHOLDS}}
    per_frame = []
    for f in frames:
        h, w = f['Y'].shape
        v, u = np.mgrid[0:h, 0:w]
        q = np.linalg.inv(f['H']) @ np.stack([u.ravel(), v.ravel(), np.ones(u.size)])   # pixel index = u (as aligned_patch)
        c = np.floor((q[0] / q[2] - grid.x0) / grid.cell).astype(int)
        r = np.floor((q[1] / q[2] - grid.y0) / grid.cell).astype(int)
        ok = (r >= 0) & (r < grid.rows) & (c >= 0) & (c < grid.cols)
        idx = r[ok] * grid.cols + c[ok]; Y = f['Y'].ravel()[ok]
        nn = np.bincount(idx, minlength=grid.rows * grid.cols).reshape(grid.shape)
        acc['n'] += nn
        if bare is not None:
            hist[f['name']] = np.histogram(Y[bare.ravel()[idx]], bins=256, range=(0, 256))[0]
        acc['sumY'] += np.bincount(idx, Y, grid.rows * grid.cols).reshape(grid.shape)
        for t in THRESHOLDS:
            acc[f'd{t}'] += np.bincount(idx, (Y < t).astype(float), grid.rows * grid.cols).reshape(grid.shape)
        d0 = np.bincount(idx, (Y < T0).astype(float), grid.rows * grid.cols).reshape(grid.shape)
        with np.errstate(invalid='ignore', divide='ignore'):
            per_frame.append(np.where(nn > 20, d0 / np.maximum(nn, 1), np.nan))
    return acc, per_frame, hist


def exposure(dark, n, cell, patch_m=1.5):
    """Dark fraction seen by a fused map cell: two box filters of one patch width (= triangular 3 m kernel)."""
    k = int(round(patch_m / cell))
    num, den = dark.copy(), n.copy()
    for _ in range(2):
        num = ndimage.uniform_filter(num, k, mode='constant'); den = ndimage.uniform_filter(den, k, mode='constant')
    with np.errstate(invalid='ignore', divide='ignore'):
        return np.where(den > 0, num / den, np.nan)


def blob_masks(grid, layout):
    from matplotlib.path import Path as MPath
    gx, gy = grid.centres(); pts = np.stack([gx.ravel(), gy.ravel()], 1)
    out = {}
    for s in layout['strips']:
        poly = np.array(s['polygon_ne_m'])[:, ::-1]           # -> (E, N)
        out[s['name']] = (s['surface'], MPath(poly).contains_points(pts).reshape(grid.shape))
    return out


def block_ids(grid, size_m):
    gx, gy = grid.centres()
    return (np.floor((gx - grid.x0) / size_m).astype(int) * 10000 + np.floor((gy - grid.y0) / size_m).astype(int))


def block_sums(vals, blocks):
    ub, inv = np.unique(blocks, return_inverse=True)
    return np.bincount(inv, vals), np.bincount(inv).astype(float)


def boot_mean(vals, blocks, nboot=NBOOT):
    s, n = block_sums(vals, blocks)
    i = RNG.integers(0, len(s), (nboot, len(s)))
    return s[i].sum(1) / n[i].sum(1), len(s)


def summarise(bs):
    return [float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))]


def contrast(vals, blocks, a, b):
    """mean(a) - mean(b) with independent block bootstrap of each group."""
    ba, na = boot_mean(vals[a], blocks[a]); bb, nb = boot_mean(vals[b], blocks[b])
    d = vals[a].mean() - vals[b].mean()
    return {'mean_a': float(vals[a].mean()), 'mean_b': float(vals[b].mean()), 'diff': float(d),
            'diff_ci95': summarise(ba - bb), 'ci_a': summarise(ba), 'ci_b': summarise(bb),
            'cells_a': int(a.sum()), 'cells_b': int(b.sum()), 'blocks_a': na, 'blocks_b': nb,
            'block_welch_t_ci95': welch_blocks(vals, blocks, a, b)}


def welch_blocks(vals, blocks, a, b):
    """Cross-check for few blocks: Welch t interval on BLOCK means (every block weighted equally)."""
    from scipy import stats
    ma = [vals[a][blocks[a] == k].mean() for k in np.unique(blocks[a])]
    mb = [vals[b][blocks[b] == k].mean() for k in np.unique(blocks[b])]
    if len(ma) < 2 or len(mb) < 2:
        return None
    va, vb = np.var(ma, ddof=1) / len(ma), np.var(mb, ddof=1) / len(mb)
    se = math.sqrt(va + vb); d = np.mean(ma) - np.mean(mb)
    df = (va + vb) ** 2 / (va ** 2 / (len(ma) - 1) + vb ** 2 / (len(mb) - 1)) if va + vb > 0 else 1
    q = stats.t.ppf(0.975, df)
    return [float(d - q * se), float(d + q * se), float(d)]


def sample_patch(rgb, H, x, y, patch_m=1.5, pixels=64):
    """Same bilinear sampling as ml.aerial_features.pipeline.aligned_patch with yaw = north (verified below)."""
    axis = (np.arange(pixels) + 0.5) / pixels * patch_m - patch_m / 2
    right, down = np.meshgrid(axis, axis)
    forward, left = -down, -right
    yaw = math.pi / 2; c, s = math.cos(yaw), math.sin(yaw)
    X = x + c * forward - s * left; Yw = y + s * forward + c * left
    q = H @ np.stack([X.ravel(), Yw.ravel(), np.ones(X.size)])
    u, v = q[0] / q[2], q[1] / q[2]
    if u.min() < 0 or v.min() < 0 or u.max() >= rgb.shape[1] - 1 or v.max() >= rgb.shape[0] - 1:
        return None
    ix, iy = u.astype(int), v.astype(int); dx, dy = (u - ix)[:, None], (v - iy)[:, None]
    out = ((1 - dx) * (1 - dy) * rgb[iy, ix] + dx * (1 - dy) * rgb[iy, ix + 1]
           + (1 - dx) * dy * rgb[iy + 1, ix] + dx * dy * rgb[iy + 1, ix + 1])
    return np.uint8(np.clip(out.reshape(pixels, pixels, 3), 0, 255))


def main():
    res = {'inputs_git_head': None, 'threshold_primary': T0, 'shadow_cut': SHADOW_CUT, 'sun_cut': SUN_CUT}
    maps, norm, surface, grid = load_maps()
    layout = json.loads((E4 / 'field_E/layout.json').read_text())
    frames = load_frames()
    gx, gy = grid.centres()

    # ---- 1. shadow mask on the grid
    blobs = blob_masks(grid, layout)
    anyblob = np.zeros(grid.shape, bool)
    for _, mk in blobs.values():
        anyblob |= mk
    buf = int(round(1.5 / grid.cell))
    near_blob = ndimage.maximum_filter(anyblob, size=2 * buf + 1)
    bare = (surface == 'smooth') & ~near_blob
    for m in METRICS:
        bare &= np.isfinite(maps[m])
    acc, per_frame, hist = project_to_grid(frames, grid, bare)
    h = sum(hist.values()); c = np.arange(256) + 0.5; p = h / h.sum(); w = np.cumsum(p); mu = np.cumsum(p * c)
    otsu = float(c[np.argmax((mu[-1] * w - mu) ** 2 / (w * (1 - w) + 1e-12))])
    res['bare_pixel_luminance'] = {
        'n_pixels': int(h.sum()), 'mode': float(c[np.argmax(h)]), 'otsu': otsu,
        'percentiles_1_5_10_25_50': [float(c[np.searchsorted(w, q)]) for q in (0.01, 0.05, 0.1, 0.25, 0.5)],
        'fraction_below': {t: float(h[:t].sum() / h.sum()) for t in THRESHOLDS},
        'west_frames_fraction_below (E6 frames: no tree shadow, sunlit reference)': {
            t: float(sum(hist[k][:t].sum() for k in hist if k.endswith('_E6_20m')) /
                     sum(hist[k].sum() for k in hist if k.endswith('_E6_20m'))) for t in THRESHOLDS},
        'hist_4bins': (h.reshape(64, 4).sum(1) / h.sum()).round(5).tolist()}
    with np.errstate(invalid='ignore', divide='ignore'):
        cellY = np.where(acc['n'] > 0, acc['sumY'] / np.maximum(acc['n'], 1), np.nan)
    S = {t: exposure(acc[f'd{t}'], acc['n'], grid.cell) for t in THRESHOLDS}
    # inter-frame agreement of the per-cell dark fraction (registration / sun stability check)
    agree = []
    for i in range(len(per_frame)):
        for j in range(i + 1, len(per_frame)):
            m = np.isfinite(per_frame[i]) & np.isfinite(per_frame[j])
            if m.sum() > 2000:
                a = ndimage.uniform_filter(np.nan_to_num(per_frame[i]), 3)[m]; b = ndimage.uniform_filter(np.nan_to_num(per_frame[j]), 3)[m]
                agree.append({'pair': [frames[i]['name'], frames[j]['name']], 'cells': int(m.sum()),
                              'corr': float(np.corrcoef(a, b)[0, 1]), 'mean_abs_diff': float(np.mean(np.abs(a - b)))})
    res['interframe_dark_fraction_agreement'] = agree

    res['bare_cells'] = int(bare.sum())

    # ---- 2. bare ground: shadow vs sun, per metric, threshold and block-size sensitivity
    blocks = {b: block_ids(grid, b) for b in (1.5, 2.5, 5.0)}
    res['bare'] = {}
    for m in METRICS:
        v = maps[m]; vn = (v - norm[m]['min']) / (norm[m]['max'] - norm[m]['min'])
        r = {}
        for t in THRESHOLDS:
            for sc, uc in ((SHADOW_CUT, SUN_CUT), (0.3, 0.1), (0.7, 0.02)):
                a = bare & (S[t] >= sc); b = bare & (S[t] <= uc)
                if a.sum() < 20 or b.sum() < 20:
                    r[f'T{t}_S{sc}_{uc}'] = {'error': f'too few cells ({int(a.sum())}, {int(b.sum())})'}; continue
                for bs in (1.5, 2.5, 5.0):
                    if (t, sc, uc) != (T0, SHADOW_CUT, SUN_CUT) and bs != 2.5:
                        continue
                    c = contrast(v, blocks[bs], a, b)
                    cn = contrast(vn, blocks[bs], a, b)
                    c['diff_normalised'] = cn['diff']; c['diff_normalised_ci95'] = cn['diff_ci95']
                    c['ratio'] = c['mean_a'] / c['mean_b']
                    r[f'T{t}_S{sc}_{uc}_block{bs}'] = c
        # dose-response: bare cells binned by exposure
        bins = [0, 0.02, 0.05, 0.1, 0.2, 0.3, 0.5, 0.7, 1.01]
        dr = []
        for lo, hi in zip(bins[:-1], bins[1:]):
            k = bare & (S[T0] >= lo) & (S[T0] < hi)
            if k.sum() >= 10:
                bm, nb = boot_mean(v[k], blocks[2.5][k])
                dr.append({'S_lo': lo, 'S_hi': hi, 'cells': int(k.sum()), 'blocks': nb, 'mean': float(v[k].mean()), 'ci95': summarise(bm)})
        r['dose_response_T100'] = dr
        k = bare
        r['spearman_S_vs_pred_bare'] = float(np.corrcoef(np.argsort(np.argsort(S[T0][k])), np.argsort(np.argsort(v[k])))[0, 1])
        res['bare'][m] = r

    # ---- 2b. secondary: shadow north of the built field (N -269.4..-262; 'outside' label, never driven or surveyed as
    # part of the field). Excluded: within 1.5 m of a blob, and within 1.5 m of the planner's depth obstacles (tree
    # trunk/crown, inflated 2.5 m), so the dark crown itself is not counted as ground.
    obst = np.load(E4 / 'plan_Mz/obstacles.npz')['obstacles']
    near_obst = ndimage.maximum_filter(obst, size=2 * buf + 1)
    ext = ((surface == 'smooth') | (surface == 'outside')) & ~near_blob & ~near_obst & (gx >= 0) & (gx <= 44) & \
          (gy >= -286) & (gy <= -262)
    for m in METRICS:
        ext &= np.isfinite(maps[m])
    res['extended_bare_cells'] = int(ext.sum())
    res['extended_bare'] = {}
    for m in METRICS:
        v = maps[m]; r = {}
        for t in (70, T0, 140):
            a = ext & (S[t] >= SHADOW_CUT); b = ext & (S[t] <= SUN_CUT)
            r[f'T{t}_block2.5'] = contrast(v, blocks[2.5], a, b)
        r['T100_block5.0'] = contrast(v, blocks[5.0], ext & (S[T0] >= SHADOW_CUT), ext & (S[T0] <= SUN_CUT))
        res['extended_bare'][m] = r

    # ---- 2c. ground geometry check: collision ground grid of field E sampled BEFORE the blobs were spawned
    # (field_E/ground_grid_collision.npz, 0.5 m, rows north->south from sample_origin). Local relief = height minus its
    # 1.5 m running mean; roughness = std of that relief over 2.5 m. Shadowed vs sunlit points (exposure S, T = 100).
    gz = np.load(E4 / 'field_E/ground_grid_collision.npz')
    z = gz['ground_z']; n0, e0 = gz['sample_origin']; rs = float(gz['res'])
    rel = z - ndimage.uniform_filter(z, 3, mode='nearest')
    rough = np.sqrt(np.maximum(ndimage.uniform_filter(rel ** 2, 5, mode='nearest') - ndimage.uniform_filter(rel, 5, mode='nearest') ** 2, 0))
    ii, jj = np.mgrid[0:z.shape[0], 0:z.shape[1]]
    gN, gE = n0 - ii * rs, e0 + jj * rs
    rr = np.clip(np.floor((gN - grid.y0) / grid.cell).astype(int), 0, grid.rows - 1)
    cc = np.clip(np.floor((gE - grid.x0) / grid.cell).astype(int), 0, grid.cols - 1)
    Sg = S[T0][rr, cc]
    gsh, gsu = Sg >= SHADOW_CUT, Sg <= SUN_CUT
    res['ground_geometry'] = {
        'points_shadow': int(gsh.sum()), 'points_sun': int(gsu.sum()),
        'relief_abs_mean_m': {'shadow': float(np.abs(rel[gsh]).mean()), 'sun': float(np.abs(rel[gsu]).mean())},
        'roughness_2p5m_mean_m': {'shadow': float(rough[gsh].mean()), 'sun': float(rough[gsu].mean())},
        'roughness_2p5m_p95_m': {'shadow': float(np.percentile(rough[gsh], 95)), 'sun': float(np.percentile(rough[gsu], 95))},
        'note': 'collision surface before blobs were spawned; 0.5 m sampling cannot resolve sticks or pebbles'}

    # ---- 3. blobs: B4 (shadowed rock) vs B5/B6 (sunlit rock), gravel B1-B3
    ero = int(round(0.75 / grid.cell))
    res['blobs'] = {}
    interior = {}
    for name, (surf, mk) in blobs.items():
        inner = ndimage.binary_erosion(mk, structure=np.ones((2 * ero + 1, 2 * ero + 1))) & np.isfinite(maps['Mz'])
        interior[name] = inner
        rec = {'surface': surf, 'cells_interior': int(inner.sum()), 'S_T100_mean': float(np.nanmean(S[T0][inner])),
               'mean_luminance': float(np.nanmean(cellY[inner]))}
        for m in METRICS:
            bm, nb = boot_mean(maps[m][inner], blocks[2.5][inner])
            rec[m] = {'mean': float(maps[m][inner].mean()), 'ci95': summarise(bm), 'blocks': nb}
        res['blobs'][name] = rec
    rock_sun = interior['B5'] | interior['B6']
    gravel = interior['B1'] | interior['B2'] | interior['B3']
    sun_bare = bare & (S[T0] <= SUN_CUT); sh_bare = bare & (S[T0] >= SHADOW_CUT)
    res['blob_contrasts'] = {}
    for m in METRICS:
        v = maps[m]
        res['blob_contrasts'][m] = {
            'B4_minus_sunlit_rock(B5,B6)': contrast(v, blocks[2.5], interior['B4'], rock_sun),
            'shadow_bare_minus_sunlit_gravel(B1-B3)': contrast(v, blocks[2.5], sh_bare, gravel),
            'sunlit_gravel_minus_sunlit_bare': contrast(v, blocks[2.5], gravel, sun_bare),
            'sunlit_rock_minus_sunlit_bare': contrast(v, blocks[2.5], rock_sun, sun_bare),
        }
        rb = res['blob_contrasts'][m]
        gap = rb['sunlit_rock_minus_sunlit_bare']['diff']
        sh = res['bare'][m][f'T{T0}_S{SHADOW_CUT}_{SUN_CUT}_block2.5']['diff']
        rb['shadow_effect_as_fraction_of_rock_minus_bare_gap'] = sh / gap if gap != 0 else None

    # ---- 3b. measured drive windows (real simulated IMU/commands): shadowed vs sunlit bare ground, B4 vs B5
    summ = json.loads((E4 / 'drive_test_analysis/drive_test_summary.json').read_text())
    wins = []
    for d in summ['drives']:
        for w in d['windows']:
            n_, e_ = w['mid_ne']
            try:
                rc = grid.cell_of((e_, n_))
            except ValueError:
                continue
            blob_at = [k for k, (_, mk) in blobs.items() if mk[rc]]
            wins.append({'drive': d['capture'].split('/')[-1], 'path': d['path_name'], 'e': e_, 'n': n_, 'region': w['region'],
                         'S': float(S[T0][rc]), 'near_blob': bool(near_blob[rc]), 'blob': blob_at[0] if blob_at else None,
                         **{f'meas_{m}': w.get(m) for m in METRICS}, **{f'pred_{m}': float(maps[m][rc]) for m in METRICS}})
    res['drive_windows'] = wins
    def wgroup(f):
        g = [w for w in wins if f(w)]
        out = {'n_windows': len(g)}
        for m in METRICS:
            vals = [w[f'meas_{m}'] for w in g if w[f'meas_{m}'] is not None]
            out[f'meas_{m}_mean'] = float(np.mean(vals)) if vals else None
            out[f'meas_{m}_max'] = float(np.max(vals)) if vals else None
            out[f'pred_{m}_mean'] = float(np.mean([w[f'pred_{m}'] for w in g])) if g else None
        return out
    res['drive_window_groups'] = {
        'bare_shadow (no blob within 1.5 m, S>=0.5)': wgroup(lambda w: not w['near_blob'] and w['S'] >= SHADOW_CUT),
        'bare_sun (no blob within 1.5 m, S<=0.05)': wgroup(lambda w: not w['near_blob'] and w['S'] <= SUN_CUT),
        'B4 (shadowed rock)': wgroup(lambda w: w['blob'] == 'B4'),
        'B5 (sunlit rock)': wgroup(lambda w: w['blob'] == 'B5'),
    }

    # ---- 4. training patches vs field-E patches (same 64 px sampling)
    data = json.loads((DS / 'dataset/dataset.json').read_text())
    lab = json.loads((DS / 'surface_labels.json').read_text()); lab = lab.get('labels', lab)
    tr = []; data_views = []
    for s in data['samples']:
        sl = lab.get(s['patch_id']); sl = sl.get('surface') if isinstance(sl, dict) else sl
        for vw in s['views']:
            Yp = luminance(Image.open(DS / 'dataset' / vw['image']).convert('RGB')); data_views.append(vw['image'])
            tr.append({'loc': s['location'], 'surface': sl, 'meanY': float(Yp.mean()),
                       **{f'dark{t}': float((Yp < t).mean()) for t in THRESHOLDS}})
    fe = []
    centres = json.loads((E4 / 'costmap/Mz/resnet18/patches.json').read_text())['centres']
    fidx = {f['name']: f for f in frames}
    chk = None
    for c in centres:
        x, y = c['x_e'], c['y_n']
        if not (-1 <= x <= 45 and -287 <= y <= -268):
            continue
        rc = grid.cell_of((x, y))
        for vw in c['views']:
            if vw['heading'] != 'north':
                continue
            f = fidx[vw['frame']]
            p = sample_patch(f['rgb'], f['H'], x, y)
            if p is None:
                continue
            if chk is None:   # verify the re-implementation against the pipeline's aligned_patch on one patch
                from ml.aerial_features.pipeline import aligned_patch
                ref = np.asarray(aligned_patch(Image.fromarray(np.uint8(f['rgb'])), f['H'], (x, y, math.pi / 2), 1.5, 64))
                chk = int(np.abs(ref.astype(int) - p.astype(int)).max())
            Yp = luminance(p)
            fe.append({'frame': vw['frame'], 'x': x, 'y': y, 'bare': bool(bare[rc]), 'S': float(S[T0][rc]), 'meanY': float(Yp.mean()),
                       **{f'dark{t}': float((Yp < t).mean()) for t in THRESHOLDS}, 'pred_Mz': vw['pred']})
    res['patch_sampler_max_abs_diff_vs_aligned_patch'] = chk
    trd = np.array([r[f'dark{T0}'] for r in tr]); trY = np.array([r['meanY'] for r in tr])
    fsh = [r for r in fe if r['bare'] and r['S'] >= SHADOW_CUT]; fsu = [r for r in fe if r['bare'] and r['S'] <= SUN_CUT]
    def dist(a):
        a = np.asarray(a)
        return {'n': int(a.size), 'p5': float(np.percentile(a, 5)), 'p50': float(np.median(a)), 'p95': float(np.percentile(a, 95)),
                'max': float(a.max())}
    res['training_vs_field_patches'] = {
        'training_patch_views': len(tr),
        'training_meanY': dist(trY), 'training_dark100_fraction': dist(trd),
        'training_views_with_dark100>=0.5': int((trd >= 0.5).sum()),
        'training_views_with_dark100>=0.3': int((trd >= 0.3).sum()),
        'training_views_with_dark100>=0.1': int((trd >= 0.1).sum()),
        'training_views_meanY<120': int((trY < 120).sum()),
        'per_location_meanY': {L: dist([r['meanY'] for r in tr if r['loc'] == L]) for L in sorted({r['loc'] for r in tr})},
        'per_surface_meanY': {k: dist([r['meanY'] for r in tr if r['surface'] == k]) for k in sorted({str(r['surface']) for r in tr}) if k != 'None'},
        'per_threshold_training_views_dark>=0.5': {t: int((np.array([r[f'dark{t}'] for r in tr]) >= 0.5).sum()) for t in THRESHOLDS},
        'fieldE_bare_shadow_patches': {'meanY': dist([r['meanY'] for r in fsh]), 'dark100': dist([r[f'dark{T0}'] for r in fsh])},
        'fieldE_bare_sun_patches': {'meanY': dist([r['meanY'] for r in fsu]), 'dark100': dist([r[f'dark{T0}'] for r in fsu])},
        'fieldE_shadow_patches_with_meanY_below_training_min': int(sum(r['meanY'] < trY.min() for r in fsh)),
        'fieldE_shadow_patches_with_meanY_below_training_p1': int(sum(r['meanY'] < np.percentile(trY, 1) for r in fsh)),
    }
    darkest = sorted(range(len(tr)), key=lambda i: tr[i]['meanY'])[:12]
    res['training_darkest_views'] = [tr[i] for i in darkest]

    # ---- 5. paths: counterfactual re-plan with the shadow effect removed from non-blob cells
    res['paths'] = {}
    x0, y0 = grid.x0, grid.y0
    for m in METRICS:
        plan = json.loads((E4 / f'plan_{m}/drive_plan.json').read_text()); ob = np.load(E4 / f'plan_{m}/obstacles.npz')
        blocked = ob['obstacles'] | ob['fence'] | ob['unknown']
        st = plan['settings']; start, goal = grid.cell_of(st['start']), grid.cell_of(st['goal'])
        nm = norm[m]; pred = (maps[m] - nm['min']) / (nm['max'] - nm['min'])
        path0, _ = dijkstra(np.where(blocked, np.nan, pred), start, goal, grid.cell, st['distance_weight'])
        prof0 = path_profile(path0, maps[m], grid.cell)
        reproduced = abs(prof0['integral'] - plan['paths']['planned']['predicted']['integral']) < 1e-6
        sun_level = float(np.median(pred[sun_bare]))
        rec = {'reproduces_stored_plan': bool(reproduced), 'stored_length_m': plan['paths']['planned']['length_m'],
               'sunlit_bare_median_normalised': sun_level, 'variants': {}}
        def shadow_len(path):
            return float(sum(grid.cell * math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(path[:-1], path[1:])
                             if S[T0][a] >= 0.25))
        def xy(path):
            return np.array([grid.xy_of(p) for p in path])
        rec['original'] = {'length_m': prof0['length_m'], 'shadow_len_m(S>=0.25)': shadow_len(path0),
                           'N_range': [float(xy(path0)[:, 1].min()), float(xy(path0)[:, 1].max())]}
        rec['straight_shadow_len_m(S>=0.25)'] = shadow_len([grid.cell_of((e, -273.0)) for e in np.arange(-3, 47.01, 0.125)])
        for vname, mask in (('nonblob_S>=0.25', ~anyblob & (S[T0] >= 0.25)),
                            ('nonblob_S>=0.1', ~anyblob & (S[T0] >= 0.1)),
                            ('bare_only_S>=0.25', bare & (S[T0] >= 0.25))):
            cf = np.where(mask, np.minimum(pred, sun_level), pred)
            path1, _ = dijkstra(np.where(blocked, np.nan, cf), start, goal, grid.cell, st['distance_weight'])
            a0, a1 = xy(path0), xy(path1)
            dmat = np.hypot(a0[:, None, 0] - a1[None, :, 0], a0[:, None, 1] - a1[None, :, 1])
            rec['variants'][vname] = {
                'cells_replaced': int(mask.sum()), 'length_m': path_profile(path1, maps[m], grid.cell)['length_m'],
                'identical_to_original': path1 == path0, 'hausdorff_m': float(max(dmat.min(1).max(), dmat.min(0).max())),
                'shadow_len_m(S>=0.25)': shadow_len(path1),
                'N_range': [float(a1[:, 1].min()), float(a1[:, 1].max())],
                'orig_map_integral_original': prof0['integral'],
                'orig_map_integral_cf_path': path_profile(path1, maps[m], grid.cell)['integral'],
                'xy_en': a1[::8].round(2).tolist()}
            rec['variants'][vname]['_path'] = path1
            # margin: cheapest route forced NORTH of B5/B4 (south corridor closed) vs the chosen route, same cost map
            south_closed = ((gy < -274.0) & (gx > 5) & (gx < 40)) | anyblob   # forces the detour north of B5 and B4
            def cost_of(costmap, closed=None):
                bl = blocked | closed if closed is not None else blocked
                pth, tot = dijkstra(np.where(bl, np.nan, costmap), start, goal, grid.cell, st['distance_weight'])
                return pth, tot
            pf, tf = cost_of(cf, south_closed); _, tc = cost_of(cf)
            rec['variants'][vname]['forced_north_cost_over_chosen'] = tf / tc
            rec['variants'][vname]['forced_north_length_m'] = path_profile(pf, maps[m], grid.cell)['length_m']
            rec['variants'][vname]['forced_north_shadow_len_m(S>=0.25)'] = shadow_len(pf)
        pf, tf = dijkstra(np.where(blocked | ((gy < -274.0) & (gx > 5) & (gx < 40)) | anyblob, np.nan, pred), start, goal, grid.cell, st['distance_weight'])
        _, tc = dijkstra(np.where(blocked, np.nan, pred), start, goal, grid.cell, st['distance_weight'])
        rec['original']['forced_north_cost_over_chosen'] = tf / tc
        rec['original']['forced_north_length_m'] = path_profile(pf, maps[m], grid.cell)['length_m']
        rec['original']['forced_north_shadow_len_m(S>=0.25)'] = shadow_len(pf)
        rec['original']['forced_north_N_range'] = [float(xy(pf)[:, 1].min()), float(xy(pf)[:, 1].max())]
        rec['_pathN'] = pf
        rec['_path0'] = path0
        res['paths'][m] = rec

    # ---- figures
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    C_SH, C_SU = '#2a78d6', '#eb6834'
    fig, axs = plt.subplots(2, 2, figsize=(13, 7.5), sharex=True, sharey=True)
    ax = axs[0, 0]
    imY = ax.imshow(np.ma.masked_invalid(cellY), origin='lower', extent=grid.extent(), cmap='gray', vmin=0, vmax=230)
    fig.colorbar(imY, ax=ax, fraction=0.025)
    ax.contour(gx, gy, S[T0], levels=[SUN_CUT, SHADOW_CUT], colors=[C_SU, C_SH], linewidths=1.2)
    ax.set_title(f'Mean luminance per 0.25 m cell; contours: exposure S (T={T0}) = {SUN_CUT} (orange), {SHADOW_CUT} (blue)', fontsize=8)
    for k, m in enumerate(METRICS):
        ax = axs.flat[k + 1]
        im = ax.imshow(np.ma.masked_invalid(maps[m]), origin='lower', extent=grid.extent(), cmap='magma')
        ax.contour(gx, gy, S[T0], levels=[SHADOW_CUT], colors=[C_SH], linewidths=1.2)
        p0 = np.array([grid.xy_of(p) for p in res['paths'][m]['_path0']])
        p1 = np.array([grid.xy_of(p) for p in res['paths'][m]['variants']['nonblob_S>=0.25']['_path']])
        ax.plot(p0[:, 0], p0[:, 1], 'c-', lw=1.6, label='planned (stored)')
        ax.plot(p1[:, 0], p1[:, 1], 'w--', lw=1.4, label='re-planned, shadow removed')
        pn = np.array([grid.xy_of(p) for p in res['paths'][m]['_pathN']])
        ax.plot(pn[:, 0], pn[:, 1], ':', color='#9085e9', lw=1.4, label='best route forced north of B5/B4')
        ax.set_title(f'{m} predicted (ResNet18); blue = shadow S >= {SHADOW_CUT}', fontsize=8)
        fig.colorbar(im, ax=ax, fraction=0.025)
        if k == 0:
            ax.legend(fontsize=7, loc='lower left')
    for ax in axs.flat:
        for name, (surf, mk) in blobs.items():
            ax.contour(gx, gy, mk.astype(float), levels=[0.5], colors=['lime' if surf == 'coarse_rock' else 'yellow'], linewidths=0.8)
            cxy = np.array(next(s['polygon_ne_m'] for s in layout['strips'] if s['name'] == name)).mean(0)
            ax.text(cxy[1], cxy[0], name, color='w', fontsize=7, ha='center', va='center')
        ax.set_xlim(-3, 47); ax.set_ylim(-290, -262)
        ax.set_aspect('equal')
    for ax in axs[1]:
        ax.set_xlabel('East (m)')
    for ax in axs[:, 0]:
        ax.set_ylabel('North (m)')
    fig.suptitle('Field E: tree shadow vs predicted cost (blobs: lime = rock, yellow = gravel)', fontsize=10)
    fig.tight_layout(); fig.savefig(OUT / 'fig_shadow_map.png', dpi=120); plt.close(fig)

    fig, axs = plt.subplots(1, 3, figsize=(13, 3.8))
    for ax, m in zip(axs, METRICS):
        dr = res['bare'][m]['dose_response_T100']
        xs = [(d['S_lo'] + min(d['S_hi'], 1)) / 2 for d in dr]
        ax.errorbar(xs, [d['mean'] for d in dr], yerr=np.abs(np.array([d['ci95'] for d in dr]).T - [d['mean'] for d in dr]),
                    fmt='o-', color=C_SH, lw=2, ms=6, capsize=3, label='bare ground, by shadow exposure')
        for name, col, lsty in (('sunlit rock', '#4a3aa7', '--'), ('sunlit gravel', '#1baf7a', ':')):
            key = 'sunlit_rock_minus_sunlit_bare' if name == 'sunlit rock' else 'sunlit_gravel_minus_sunlit_bare'
            ax.axhline(res['blob_contrasts'][m][key]['mean_a'], color=col, ls=lsty, lw=1.5, label=f'{name} (B5,B6)' if 'rock' in name else f'{name} (B1-B3)')
        ax.axhline(res['blobs']['B4'][m]['mean'], color='#52514e', ls='-.', lw=1.5, label='B4 rock (shadowed)')
        ax.set_xlabel(f'shadow exposure S (fraction of pixels Y<{T0}, 3 m kernel)'); ax.set_title(f'{m} predicted', fontsize=9)
        ax.grid(alpha=0.25)
        if m == 'Mz':
            ax.legend(fontsize=7)
    axs[0].set_ylabel('predicted cost (model units)')
    fig.suptitle('Bare-ground prediction vs shadow exposure (95 % block-bootstrap CI, 2.5 m blocks)', fontsize=10)
    fig.tight_layout(); fig.savefig(OUT / 'fig_shadow_effect.png', dpi=120); plt.close(fig)

    fig, axs = plt.subplots(1, 2, figsize=(11, 3.6))
    bins = np.linspace(0, 230, 47)
    axs[0].hist(trY, bins, density=True, color='#52514e', alpha=0.6, label=f'training views (n={len(tr)})')
    axs[0].hist([r['meanY'] for r in fsu], bins, density=True, histtype='step', color=C_SU, lw=2, label=f'field E bare sun (n={len(fsu)})')
    axs[0].hist([r['meanY'] for r in fsh], bins, density=True, histtype='step', color=C_SH, lw=2, label=f'field E bare shadow (n={len(fsh)})')
    axs[0].set_xlabel('patch mean luminance'); axs[0].legend(fontsize=7); axs[0].set_title('64 px patches, mean luminance', fontsize=9)
    b2 = np.linspace(0, 1, 41)
    axs[1].hist(trd, b2, density=True, color='#52514e', alpha=0.6, label='training views')
    axs[1].hist([r[f'dark{T0}'] for r in fsu], b2, density=True, histtype='step', color=C_SU, lw=2, label='field E bare sun')
    axs[1].hist([r[f'dark{T0}'] for r in fsh], b2, density=True, histtype='step', color=C_SH, lw=2, label='field E bare shadow')
    axs[1].set_yscale('log'); axs[1].set_xlabel(f'fraction of patch pixels with Y < {T0}'); axs[1].legend(fontsize=7)
    axs[1].set_title('64 px patches, dark-pixel fraction (log density)', fontsize=9)
    for ax in axs:
        ax.grid(alpha=0.25)
    fig.tight_layout(); fig.savefig(OUT / 'fig_training_luminance.png', dpi=120); plt.close(fig)

    # patch montage: darkest training views vs field-E shadowed / sunlit bare-ground patches (64 px, as the model saw)
    fig, axs = plt.subplots(3, 8, figsize=(12, 5))
    rows = [('darkest training views', [(np.asarray(Image.open(DS / 'dataset' / data_views[i]).convert('RGB')), tr[i]['meanY']) for i in darkest[:8]])]
    pick = lambda g: [g[i] for i in np.linspace(0, len(g) - 1, 8).astype(int)]
    for lab_, g in (('field E bare, shadow', sorted(fsh, key=lambda r: r['meanY'])), ('field E bare, sun', sorted(fsu, key=lambda r: r['meanY']))):
        rows.append((lab_, [(sample_patch(fidx[r['frame']]['rgb'], fidx[r['frame']]['H'], r['x'], r['y']), r['meanY']) for r in pick(g)]))
    for i, (lab_, ims) in enumerate(rows):
        for j, (imgp, my) in enumerate(ims):
            axs[i, j].imshow(imgp); axs[i, j].set_xticks([]); axs[i, j].set_yticks([])
            axs[i, j].set_title(f'Y={my:.0f}', fontsize=7)
        axs[i, 0].set_ylabel(lab_, fontsize=8)
    fig.suptitle('1.5 m patches (64 px). Top: the 8 darkest of 8356 training views. Shadow/sun rows: spread over the luminance range', fontsize=9)
    fig.tight_layout(); fig.savefig(OUT / 'fig_patch_examples.png', dpi=110); plt.close(fig)

    for m in METRICS:
        res['paths'][m].pop('_path0'); res['paths'][m].pop('_pathN')
        for v in res['paths'][m]['variants'].values():
            v.pop('_path')
    (OUT / 'shadow_results.json').write_text(json.dumps(res, indent=1, default=lambda o: o.item() if hasattr(o, 'item') else str(o)))
    print('done')


if __name__ == '__main__':
    main()
