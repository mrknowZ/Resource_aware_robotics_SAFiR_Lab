#!/usr/bin/env python3
"""Plan routes on ONE straight-down drone image with our DINOv2 terrain model (the paper's Fig. 5 step). GPU.

Model: frozen DINOv2 ViT-S/14 whole-image features + the paper-protocol head (3 seeds), trained on ALL steady session-3
track points of our own raw-image dataset (datasets/20261012_raw_image_dataset, Addendum M): vibration Mz, bumpiness
Momega and motor energy per 1.5 m (V_batt x (I_left + I_right), 50 Hz; NOT the paper's battery Mp).
Image: resampled to 1.25 cm/px (the training scale) from --m-per-px; DINOv2 on 20 x 20 m tiles (half overlap, outside the
image = mean colour as in training); token features averaged over a 1.5 m window (9 x 9 tokens) = one training point.
Unknown: a window whose nearest training-point feature is farther than the 95th percentile of the same distance for
single-frame session-3 point features measured against OTHER 40 m blocks (same pipeline both sides). Unknown and
outside-image cells are impassable.
Routes: Dijkstra (ml/costmap, feasibility gate) per metric between --start and --goal (pixels of the input image);
baseline = shortest path over known cells.
Also writes maps_<tag>.npz (predicted maps, known mask, start/goal cells) for multiobjective_drone_routes.py.
Usage: plan_from_drone_image.py --image JPG [--mask PNG] --m-per-px 0.015 --start X Y --goal X Y --out DIR [--tag T]
"""
import argparse
import csv
import json
import sys
from pathlib import Path

import cv2
import numpy as np
import torch
import torch.nn.functional as Fnn

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_outdoor_patch_labels import read_table  # noqa: E402
from dino_whole_frame import mlp_head, dinov2, MEAN, STD, DEV  # noqa: E402
import raw_image_dataset as RD  # noqa: E402

RES, PS, TILE, WIN = 0.0125, 14, 1596, 9
METRICS = (('Mz', 'vibration Mz', '#7b2fbe'), ('Momega', 'bumpiness Mω', '#d6457a'), ('E_motor_J', 'motor energy (not Mp)', '#f08a24'))


def motor_energy(P):
    """Motor energy over each point's 1.5 m window (same window as its Mz)."""
    out = {}
    for rec in ('s3r1', 's3r2'):
        T = RD.TAB[rec] / 'tables'; od = read_table(T / 'platform__odom.csv.gz'); fb = read_table(T / 'platform__motors__feedback.csv.gz')
        pw = read_table(T / 'platform__mcu__status__power.csv.gz'); V = np.interp(fb['t'], pw['t'], pw['measured_voltages.0'])
        Pm = V * (fb['drivers.0.current'] + fb['drivers.1.current'])
        s = np.r_[0, np.cumsum(np.hypot(np.diff(od['x']), np.diff(od['y'])))]; su, iu = np.unique(s, return_index=True); tu = od['t'][iu]
        for p in P:
            if p['rec'] != rec:
                continue
            ta, tb = np.interp([float(p['s_m']) - 0.75, float(p['s_m']) + 0.75], su, tu); g = np.linspace(ta, tb, 100)
            out[p['point_id']] = float(np.trapz(np.interp(g, fb['t'], Pm), g))
    return out


def single_frame_reference(P, F, fwd, n_frames=60):
    """Single-frame drone point features (as at deployment) -> NN distance to training points of OTHER blocks -> 95th pct."""
    R = RD.REC['s3r1']; import build_odom_mosaic as BOM
    trk = np.load(R['track']); tel = np.genfromtxt(R['tel'], delimiter=',', names=True); off = json.load(open(R['clock']))['offset_s']
    od = read_table(R['odom']); chk = {int(r['frame']): int(r['flag']) for r in csv.DictReader(open(R['check']))}
    maps = BOM.frame_mappings(trk, tel, off, od, chk, 48, 2.0, 2590.0); want = sorted(maps)[::max(1, len(maps) // n_frames)]
    Pr = [p for p in P if p['rec'] == 's3r1']; xy = np.array([[float(p['x']), float(p['y'])] for p in Pr]); hd = np.array([float(p['heading']) for p in Pr])
    tw, th = float(trk['width']), float(trk['height']); sc = 1920 / tw; NPX = RD.NPX; NT = RD.NT; HALF = RD.HALF
    g1 = (torch.arange(NPX, device=DEV) + 0.5) * RES - HALF; tok = (np.arange(NT) + 0.5) * PS * RES - HALF; TX, TY = np.meshgrid(tok, -tok)
    single = []; cap = cv2.VideoCapture(str(R['video']))
    for pos in want:
        cap.set(cv2.CAP_PROP_POS_FRAMES, pos); ok_, img = cap.read()
        if not ok_:
            continue
        img = cv2.resize(img, (1920, int(round(th * sc))), interpolation=cv2.INTER_AREA); M, c0, Rri, _, rp = maps[pos]
        ys, xs = rp[1] - g1, rp[0] + g1; gy, gx = torch.meshgrid(ys, xs, indexing='ij')
        Pq = torch.stack([gx - c0[0], gy - c0[1]], -1).double(); rr = Pq @ torch.tensor(M, device=DEV)[:, :2].T + torch.tensor(M, device=DEV)[:, 2]
        q = torch.cat([rr, torch.ones_like(rr[..., :1])], -1) @ torch.tensor(Rri, device=DEV).T; uv = q[..., :2] / q[..., 2:3]
        u, v = uv[..., 0] * sc, uv[..., 1] * sc; W0, H0 = tw * sc, th * sc; ok = (u > 0.03 * W0) & (u < 0.97 * W0) & (v > 0.03 * H0) & (v < 0.97 * H0)
        it = torch.from_numpy(img[..., ::-1].copy()).to(DEV).permute(2, 0, 1)[None].float().div(255)
        gimg = Fnn.grid_sample(it, torch.stack([u / (W0 - 1) * 2 - 1, v / (H0 - 1) * 2 - 1], -1).float()[None], mode='bilinear', align_corners=True)
        Tn = fwd((gimg - MEAN) / STD * ok[None, None].float())[0].float().reshape(NT, NT, -1).cpu().numpy()
        tv = (Fnn.avg_pool2d(ok[None, None].float(), PS)[0, 0] > 0.9).cpu().numpy(); d = np.hypot(*(xy - rp).T)
        for k in np.flatnonzero((d >= 1.9) & (d <= 4.0)):
            rx, ry = TX - (xy[k, 0] - rp[0]), TY - (xy[k, 1] - rp[1]); c, s = np.cos(-hd[k]), np.sin(-hd[k])
            m = (np.abs(rx * c - ry * s) <= 0.75) & (np.abs(rx * s + ry * c) <= 0.75) & tv
            if m.sum() >= 16 and Pr[k]['point_id'] in F:
                single.append((Pr[k]['block40'], Tn[m].mean(0)))
    return single


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--image', required=True); ap.add_argument('--mask'); ap.add_argument('--m-per-px', type=float, required=True)
    ap.add_argument('--start', type=float, nargs=2, required=True); ap.add_argument('--goal', type=float, nargs=2, required=True)
    ap.add_argument('--out', required=True); ap.add_argument('--tag', default='')
    ap.add_argument('--holdout-rec', default=None, help='recording whose nearby training points are removed (honest test)')
    ap.add_argument('--holdout-xy', type=float, nargs=2, default=None); ap.add_argument('--holdout-radius', type=float, default=25.0)
    ap.add_argument('--actual-path', default=None, help='JSON list of [x, y] image pixels: the route the robot really drove (drawn in blue)')
    ap.add_argument('--shuffle-labels', type=int, default=None, help='CONTROL: train on randomly shuffled labels (seed); destroys the model')
    ap.add_argument('--ignore-unknown', action='store_true', help='plan over every image cell (FORCED; untrustworthy where unknown)')
    a = ap.parse_args(); out = Path(a.out); out.mkdir(parents=True, exist_ok=True); tag = a.tag or f'{a.m_per_px * 100:.2f}cm'
    # ---------- training data (our own raw-image dataset)
    P = [p for p in csv.DictReader(open(RD.DS / 'points.csv')) if int(p['steady'])]
    z = np.load(RD.DS / 'features.npz', allow_pickle=True); F = dict(zip(z['drone_id'], z['drone']))
    P = [p for p in P if p['point_id'] in F]
    if a.holdout_rec:                                                            # remove training points near the test image
        P = [p for p in P if not (p['rec'] == a.holdout_rec and np.hypot(float(p['x']) - a.holdout_xy[0], float(p['y']) - a.holdout_xy[1]) < a.holdout_radius)]
    E = motor_energy(P)
    X = np.array([F[p['point_id']] for p in P]); Y = {'Mz': np.array([float(p['Mz']) for p in P]), 'Momega': np.array([float(p['Momega']) for p in P]),
                                                      'E_motor_J': np.array([E[p['point_id']] for p in P])}
    blk = np.array([p['block40'] for p in P])
    if a.shuffle_labels is not None:                                             # control: break image -> label link
        perm = np.random.default_rng(a.shuffle_labels).permutation(len(P)); Y = {k: v[perm] for k, v in Y.items()}
    # ---------- image -> 1.25 cm/px, tiles -> tokens
    img = cv2.imread(a.image)[..., ::-1]; H0, W0 = img.shape[:2]
    mask = (cv2.imread(a.mask, 0) > 0) if a.mask else np.ones((H0, W0), bool)
    f = a.m_per_px / RES; W1, H1 = int(round(W0 * f)), int(round(H0 * f))
    im1 = cv2.resize(img, (W1, H1), interpolation=cv2.INTER_AREA if f < 1 else cv2.INTER_LINEAR)
    m1 = cv2.resize(mask.astype(np.uint8), (W1, H1), interpolation=cv2.INTER_NEAREST) > 0
    pad = lambda n: int(np.ceil(max(n - TILE, 0) / (TILE // 2))) * (TILE // 2) + TILE
    Wp, Hp = pad(W1), pad(H1); canvas = np.zeros((Hp, Wp, 3), np.uint8); canvas[:H1, :W1] = im1; valid = np.zeros((Hp, Wp), bool); valid[:H1, :W1] = m1
    NTx, NTy = Wp // PS, Hp // PS; acc = np.zeros((NTy, NTx, 384), np.float32); cnt = np.zeros((NTy, NTx), np.float32)
    fwd = dinov2(); tvalid = cv2.resize(valid.astype(np.float32), (NTx, NTy), interpolation=cv2.INTER_AREA) > 0.9
    for y0 in range(0, Hp - TILE + 1, TILE // 2):
        for x0 in range(0, Wp - TILE + 1, TILE // 2):
            v = valid[y0:y0 + TILE, x0:x0 + TILE]
            if v.mean() < 0.05:
                continue
            x = torch.from_numpy(canvas[y0:y0 + TILE, x0:x0 + TILE].copy()).to(DEV).permute(2, 0, 1)[None].float().div(255)
            x = (x - MEAN) / STD * torch.from_numpy(v).to(DEV)[None, None].float()
            T = fwd(x)[0].float().reshape(TILE // PS, TILE // PS, -1).cpu().numpy()
            ty, tx = y0 // PS, x0 // PS; acc[ty:ty + TILE // PS, tx:tx + TILE // PS] += T; cnt[ty:ty + TILE // PS, tx:tx + TILE // PS] += 1
    tok = acc / np.maximum(cnt, 1)[..., None]; tv = tvalid & (cnt > 0)
    Tt = torch.from_numpy(tok * tv[..., None]).permute(2, 0, 1)[None]; Vt = torch.from_numpy(tv.astype(np.float32))[None, None]
    c9 = Fnn.avg_pool2d(Vt, WIN, 1, padding=WIN // 2, count_include_pad=False); win = (Fnn.avg_pool2d(Tt, WIN, 1, padding=WIN // 2, count_include_pad=False) / c9.clamp(min=1e-6))[0].permute(1, 2, 0).numpy()
    full = (c9[0, 0].numpy() > 0.999) & tv
    # ---------- unknown threshold (apples to apples) and predictions
    mu, sd = X.mean(0), X.std(0) + 1e-9; G = torch.from_numpy((X - mu) / sd).to(DEV).float()
    single = single_frame_reference(P, F, fwd)
    dref = []
    for b, f_ in single:
        o = torch.from_numpy(blk != b).to(DEV)
        dref.append(float(torch.cdist(torch.from_numpy(((f_ - mu) / sd)[None]).to(DEV).float(), G[o]).min()))
    thr = float(np.percentile(dref, 95))
    W = win[full]; dist = np.full(full.shape, np.inf); dist[full] = torch.cdist(torch.from_numpy((W - mu) / sd).to(DEV).float(), G).min(1).values.cpu().numpy()
    known = full & (dist <= thr); known_true = known.copy()
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    fig, ax = plt.subplots(1, 2, figsize=(18, 7), constrained_layout=True); ext0 = [0, NTx * PS / f, NTy * PS / f, 0]
    ax[0].imshow(img); ax[0].imshow(np.where(full, known.astype(float), np.nan), extent=ext0, cmap='RdYlGn', vmin=0, vmax=1, alpha=0.45)
    ax[0].set_title(f'green = model knows this ground, red = unknown ({known.sum() / max(full.sum(), 1):.0%} known)')
    ax[1].hist([dref, dist[full]], bins=60, label=['session-3 reference (single frame)', 'this image'], density=True); ax[1].axvline(thr, color='k')
    ax[1].legend(); ax[1].set_title('distance to nearest training feature')
    for a_ in ax[:1]:
        a_.set_xlim(0, W0); a_.set_ylim(H0, 0); a_.axis('off')
    fig.savefig(out / f'known_{tag}.png', dpi=60); plt.close(fig)
    print(f'known share {known.sum() / max(full.sum(), 1):.2f}, threshold {thr:.1f}, image distances p5/p50/p95 {np.percentile(dist[full], [5, 50, 95]).round(1)}', flush=True)
    if a.ignore_unknown:
        known = full.copy()
    pred = {}
    for k, _, _ in METRICS:
        p_ = np.full(full.shape, np.nan); p_[full] = mlp_head(X, Y[k], W); pred[k] = p_
    # ---------- routes
    from ml.costmap.costmap import dijkstra
    cell = PS * RES; g = lambda xy: (int(np.clip(xy[1] * f / PS, 0, NTy - 1)), int(np.clip(xy[0] * f / PS, 0, NTx - 1)))
    st, gl = g(a.start), g(a.goal); routes = {}; info = {}
    def norm(p):
        q = np.where(known, p, np.nan); lo, hi = np.nanpercentile(q, 2), np.nanpercentile(q, 98); return np.clip((q - lo) / (hi - lo + 1e-12), 0, 1) + 0.05
    base = np.where(known, 1.0, np.nan)
    snapped = {}
    for name_, c_ in (('start', st), ('goal', gl)):                              # nearest known cell within 1.5 m, reported
        if not known[c_]:
            kr, kc = np.nonzero(known); d_ = np.hypot(kr - c_[0], kc - c_[1]) * cell
            if d_.min() > 1.5:
                raise SystemExit(f'{name_} cell {c_} has no known cell within 1.5 m: pick another point')
            j = int(np.argmin(d_)); snapped[name_] = round(float(d_[j]), 2); c_ = (int(kr[j]), int(kc[j]))
        if name_ == 'start':
            st = c_
        else:
            gl = c_
    routes['shortest'], _ = dijkstra(base, st, gl, cell, 0.0)
    for k, _, _ in METRICS:
        routes[k], _ = dijkstra(norm(pred[k]), st, gl, cell, 0.0)
    for name, path in routes.items():
        L = float(sum(np.hypot(*np.subtract(path[i + 1], path[i])) for i in range(len(path) - 1)) * cell)
        info[name] = dict(length_m=round(L, 1), **{f'mean_pred_{k}': round(float(np.nanmean([pred[k][rc] for rc in path])), 4) for k, _, _ in METRICS})
    # ---------- predicted maps for the multi-objective choice (scripts/field/multiobjective_drone_routes.py)
    np.savez_compressed(out / f'maps_{tag}.npz', known=known, known_true=known_true, full=full, cell_m=cell, px_per_cell=PS / f,
                        start=np.array(st), goal=np.array(gl), image=a.image, **{f'pred_{k}': pred[k].astype(np.float32) for k, _, _ in METRICS})
    # ---------- the route the robot really drove, scored by the same model
    if a.actual_path:
        ap_px = np.array(json.load(open(a.actual_path))); cells = sorted({g(xy_) for xy_ in ap_px}, key=lambda rc: 0)
        cells = [g(xy_) for xy_ in ap_px]; L = float(np.sum(np.hypot(*np.diff(ap_px, axis=0).T)) * a.m_per_px)
        info['robot_actually_drove'] = dict(length_m=round(L, 1), **{f'mean_pred_{k}': round(float(np.nanmean([pred[k][rc] for rc in cells])), 4) for k, _, _ in METRICS})
    # ---------- figure (Fig. 5 style), cropped to the image area
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    ext = [0, NTx * PS / f, NTy * PS / f, 0]
    xy = lambda path: np.array([((c + 0.5) * PS / f, (r + 0.5) * PS / f) for r, c in path])
    vy, vx = np.nonzero(mask); x0_, x1_, y0_, y1_ = vx.min() - 20, vx.max() + 20, vy.min() - 20, vy.max() + 20
    fig, ax = plt.subplots(2, 2, figsize=(18, 18), constrained_layout=True); ax = ax.ravel()
    ax[0].imshow(img); ax[0].imshow(np.where(full & ~known_true, 1.0, np.nan), extent=ext, cmap='Greys', vmin=0, vmax=1.5, alpha=0.5)
    ax[0].set_title(('FORCED (unknown allowed) — ' if a.ignore_unknown else '') + f'Routes on the drone image ({a.m_per_px * 100:.2f} cm/px; grey = unknown)', fontsize=13)
    q = xy(routes['shortest']); ax[0].plot(q[:, 0], q[:, 1], 'k--', lw=3, label=f"shortest ({info['shortest']['length_m']} m)")
    for (k, lab, col), a_ in zip(METRICS, ax[1:]):
        q = xy(routes[k]); ax[0].plot(q[:, 0], q[:, 1], color=col, lw=3, label=f"least {lab} ({info[k]['length_m']} m)")
        im_ = a_.imshow(np.where(known, pred[k], np.nan), extent=ext, cmap='Greys'); a_.imshow(np.where(full & ~known_true, 1.0, np.nan), extent=ext, cmap='Blues', vmin=0, vmax=2, alpha=0.35)
        a_.plot(q[:, 0], q[:, 1], color=col, lw=3); qs = xy(routes['shortest']); a_.plot(qs[:, 0], qs[:, 1], 'k--', lw=2)
        a_.set_title(f'Predicted {lab} (darker = higher; light blue = unknown)', fontsize=13); fig.colorbar(im_, ax=a_, fraction=0.035)
    if a.actual_path:
        for a_ in ax:
            a_.plot(ap_px[:, 0], ap_px[:, 1], color='#1f77b4', lw=2.5, ls=':', label='robot actually drove')
    for a_ in ax:
        a_.plot(*a.start, 'wo', ms=14, mec='k', mew=2); a_.plot(*a.goal, 'wo', ms=14, mec='k', mew=2)
        a_.set_xlim(x0_, x1_); a_.set_ylim(y1_, y0_); a_.axis('off')
    ax[0].legend(loc='lower left', fontsize=12)
    fig.savefig(out / f'routes_{tag}.png', dpi=60); plt.close(fig)
    res = dict(holdout=dict(rec=a.holdout_rec, xy=a.holdout_xy, radius_m=a.holdout_radius) if a.holdout_rec else None, shuffled_labels=a.shuffle_labels, forced=bool(a.ignore_unknown), known_share_true=float(known_true.sum() / max(full.sum(), 1)), snapped_m=snapped, image=a.image, m_per_px=a.m_per_px, start=a.start, goal=a.goal, unknown_threshold=thr, known_share=float(known.sum() / max(full.sum(), 1)),
               n_training_points=len(P), routes=info, route_cells={k: [list(map(int, rc)) for rc in v] for k, v in routes.items()})
    json.dump(res, open(out / f'routes_{tag}.json', 'w'), indent=1)
    print(json.dumps({k: v for k, v in res.items() if k != 'route_cells'}, indent=1))


if __name__ == '__main__':
    main()
