"""H1/H2: where do label information and view-to-view noise live in spatial frequency? CPU, read-only.
Per stored 64 px patch (canonical + every view): luma, mean removed, Hann window along the analysed axis, |rFFT|^2
averaged over the other axis -> vertical (along-track, the blurred axis) and horizontal spectra, k = cycles per patch
(1.5 m), k/64 = cycles per stored px. Bands below. For each band:
  rho_label   Spearman(log band power of the canonical patch, Mz), pooled and mean within-surface
  ICC_views   share of log-band-power variance that is between patches (vs between views of the same patch)
  blur_gain   power transfer of the E3 Gaussian at d3 (sigma 0.81) and d5 (2.10): exp(-4 pi^2 sigma^2 f^2)
"""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.stats import spearmanr
ROOT = Path('/home/holetown/resource_aware_exploration')
DS = {'regionA_p15': ROOT / 'datasets/20261002_paper_regA_pair_drone_all',
      'regionA_p15_tiltreg': ROOT / 'datasets/20261002_paper_regA_pair_drone_all_tiltreg'}
BANDS = [(1, 2), (3, 4), (5, 8), (9, 12), (13, 16), (17, 24), (25, 32)]
W = np.hanning(64)

def spectra(path):
    a = np.asarray(Image.open(path).convert('RGB'), dtype=np.float64) / 255
    y = a @ [0.299, 0.587, 0.114]
    y = y - y.mean()
    pv = (np.abs(np.fft.rfft(y * W[:, None], axis=0)) ** 2).mean(1)   # vertical frequency (rows)
    ph = (np.abs(np.fft.rfft(y * W[None, :], axis=1)) ** 2).mean(0)   # horizontal frequency (columns)
    return pv, ph, a.reshape(-1, 3).mean(0), a.reshape(-1, 3).std(0)

def bandlog(p):
    return np.array([np.log(p[lo:hi + 1].sum() + 1e-12) for lo, hi in BANDS])

out = {}
for name, dsdir in DS.items():
    base = dsdir / 'dataset'
    S = json.loads((base / 'dataset.json').read_text())['samples']
    surf = {k: v['surface'] for k, v in json.loads((dsdir / 'surface_labels.json').read_text())['labels'].items()}
    cache = {}
    def get(rel):
        if rel not in cache:
            cache[rel] = spectra(base / rel)
        return cache[rel]
    Bv, Bh, mz, sf, Pv, Ph = [], [], [], [], [], []
    view_v, view_h = [], []
    for s in S:
        pv, ph, _, _ = get(s['image'])
        Pv.append(pv); Ph.append(ph); Bv.append(bandlog(pv)); Bh.append(bandlog(ph)); mz.append(s['Mz']); sf.append(surf[s['patch_id']])
        vs = [get(v['image']) for v in s['views']]
        if len(vs) >= 2:
            view_v.append(np.array([bandlog(v[0]) for v in vs])); view_h.append(np.array([bandlog(v[1]) for v in vs]))
    Bv, Bh, mz, sf = np.array(Bv), np.array(Bh), np.array(mz), np.array(sf)
    Pv, Ph = np.array(Pv), np.array(Ph)
    def icc(groups):
        res = []
        for b in range(len(BANDS)):
            within = np.mean([g[:, b].var(ddof=1) for g in groups])
            means = np.array([g[:, b].mean() for g in groups])
            total = np.concatenate([g[:, b] for g in groups]).var(ddof=1)
            res.append({'within_view_var': float(within), 'total_var': float(total), 'icc': float(1 - within / total)})
        return res
    iv, ih = icc(view_v), icc(view_h)
    surfaces = ['smooth', 'fine_gravel', 'coarse_rock']
    rows = []
    for b, (lo, hi) in enumerate(BANDS):
        f = np.mean([lo, hi]) / 64
        r = {'band_k': [lo, hi], 'cyc_per_px_mid': f, 'scale_m': 1.5 / np.mean([lo, hi]),
             'power_transfer_d3': float(np.exp(-4 * np.pi ** 2 * 0.8125 ** 2 * f ** 2)),
             'power_transfer_d5': float(np.exp(-4 * np.pi ** 2 * 2.104 ** 2 * f ** 2)),
             'power_transfer_d8': float(np.exp(-4 * np.pi ** 2 * 5.17 ** 2 * f ** 2))}
        for ax, B, I in [('v', Bv, iv), ('h', Bh, ih)]:
            r[f'rho_label_{ax}'] = float(spearmanr(B[:, b], mz)[0])
            r[f'rho_within_surface_{ax}'] = float(np.mean([spearmanr(B[sf == s_, b], mz[sf == s_])[0] for s_ in surfaces]))
            r[f'icc_views_{ax}'] = I[b]['icc']
            # surface separability: between-surface share of variance of log band power (eta^2) on non-boundary samples
            m = np.isin(sf, surfaces); x = B[m, b]
            r[f'eta2_surface_{ax}'] = float(sum((sf[m] == s_).sum() * (x[sf[m] == s_].mean() - x.mean()) ** 2 for s_ in surfaces) / ((x - x.mean()) ** 2).sum())
        rows.append(r)
    # mean log spectrum per surface + power-law fit to look for an aliasing excess near Nyquist (k 25-32)
    ks = np.arange(33)
    spec = {}
    for ax, P in [('v', Pv), ('h', Ph)]:
        lm = np.log(P.mean(0)[1:]); kk = np.log(ks[1:])
        fit = np.polyfit(kk[(ks[1:] >= 4) & (ks[1:] <= 16)], lm[(ks[1:] >= 4) & (ks[1:] <= 16)], 1)
        resid = lm - np.polyval(fit, kk)
        spec[ax] = {'slope_k4_16': float(fit[0]), 'excess_log_k17_24': float(resid[16:24].mean()), 'excess_log_k25_32': float(resid[24:32].mean()),
                    'mean_power': P.mean(0).tolist(),
                    'per_surface_mean_power': {s_: P[sf == s_].mean(0).tolist() for s_ in surfaces + ['boundary']}}
    out[name] = {'n_samples': len(S), 'n_with_views': len(view_v), 'bands': rows, 'spectrum': spec}
    print(f'=== {name}: {len(S)} samples, {len(view_v)} with >= 2 views')
    print('band k  | scale m | T(d3) T(d5) T(d8) | rho_v  rho_h | within-surf rho_v rho_h | ICC_v ICC_h | eta2_v eta2_h')
    for r in rows:
        print(f'{r["band_k"][0]:2d}-{r["band_k"][1]:2d} | {r["scale_m"]:.3f} | {r["power_transfer_d3"]:.2f} {r["power_transfer_d5"]:.2f} {r["power_transfer_d8"]:.2f} | '
              f'{r["rho_label_v"]:+.2f} {r["rho_label_h"]:+.2f} | {r["rho_within_surface_v"]:+.2f} {r["rho_within_surface_h"]:+.2f} | '
              f'{r["icc_views_v"]:.2f} {r["icc_views_h"]:.2f} | {r["eta2_surface_v"]:.2f} {r["eta2_surface_h"]:.2f}')
    for ax in 'vh':
        print(f'  spectrum {ax}: power-law slope (k4-16) {spec[ax]["slope_k4_16"]:.2f}; excess over the fit, log units: k17-24 {spec[ax]["excess_log_k17_24"]:+.2f}, k25-32 {spec[ax]["excess_log_k25_32"]:+.2f}')
Path(sys.argv[1]).write_text(json.dumps(out, indent=1))
