#!/usr/bin/env python3
"""Addendum L: whole-frame DINOv2 features vs 1.5 m patch crops. REAL Jackal + drone (session 3 videos), GPU.

Preregistered in results/20261008_jackal_s3_drone_patches/PROTOCOL.md (Addendum L).

Stage 1 (features, GPU): for about one drone frame per second with a verified mapping
(build_odom_mosaic.frame_mappings; robot check flag 0) the frame (decoded, 1920 px) is resampled on the GPU to a
north-up odometry grid at 2.5 cm/px, ±20 m around the robot (1596 x 1596 px). Frozen DINOv2 ViT-S/14 runs on the WHOLE
grid image in one pass (114 x 114 tokens of 35 cm). For every dataset patch (v6 steady) of this recording's frame whose
centre is 1.9–4.0 m from the robot, the tokens inside its 1.5 m square (patch yaw) are averaged; the patch's feature is
the mean over all such frames. Token grids of every 25th frame are kept for the deployment figure.
Stage 2: crop feature = DINOv2 mean token of the dataset's own 1.5 m patch image (the current method).
Stage 3: ridge (alpha by inner 5-fold CV on the training fold): A surface one-hot, B crop, C whole-frame;
J1 within s3 (40 m blocks), J2 s3 -> s1 + s2; Mz (primary), Momega; cluster bootstrap over 10 m stretches.
Stage 4: deployment figure on frames of a held-out block (J1 fold 0): predicted Mz for every square, "unknown" mask
(nearest-neighbour distance to training patches > their 95th percentile), shortest vs least-cost route to where the
robot was 15 s later.
Writes results/20261012_dino_whole_frame/{RESULTS.md, results.json, features.npz, deploy_*.png, run.log}.
"""
import csv
import json
import os
import sys
import time
from pathlib import Path

import cv2
import numpy as np
import torch
import torch.nn.functional as Fnn
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_odom_mosaic import frame_mappings  # noqa: E402
from build_outdoor_patch_labels import read_table  # noqa: E402

E = ROOT / 'experiments/20261007_jackal_outdoor_s3/drone'; V = ROOT / 'results/20261009_s3_verification'
F = ROOT / 'datasets/field/20261007_jackal_outdoor_s3'
REC = {'s3r1': dict(video=E / 'DJI_20261007172955_0016_D.MP4', tel=E / 'drone_telemetry.csv', track=E / 'robot_track_0016_step1.npz',
                    clock=E / 'clock_alignment.json', odom=F / '20261007T212358Z_j100_0751_s3_clean_v1/tables/platform__odom.csv.gz',
                    check=V / 'track_check_0016_all.csv', source='mosaic_s3r1'),
       's3r2': dict(video=E / 'DJI_20261007180743_0022_D.MP4', tel=E / 'drone_telemetry_0022.csv', track=E / 'robot_track_0022_step1.npz',
                    clock=E / 'clock_alignment_0022_20261007T220054Z.json', odom=F / '20261007T220054Z_j100_0751_s3_clean_v1/tables/platform__odom.csv.gz',
                    check=V / 'track_check_0022_all.csv', source='mosaic_s3r2')}
BACKBONE = os.environ.get('BACKBONE', 'dinov2')            # dinov2 | dinov3 | resnet18 (Addendum N); all frozen
D = ROOT / 'datasets/20261011_prior_map_v6_steady'
OUT = ROOT / ('results/20261012_dino_whole_frame' if BACKBONE == 'dinov2' else f'results/20261012_whole_frame_{BACKBONE}')
SCR = Path('/tmp/claude-1000/-home-holetown-resource-aware-exploration/bade8bcd-657b-49ec-a42d-fb1c20de1fe9/scratchpad/whole_frame_tokens' + ('' if BACKBONE == 'dinov2' else '_' + BACKBONE))
PS = 14 if BACKBONE == 'dinov2' else 16; RES, HALF = 0.025, 20.0; NPX = 1596 if PS == 14 else 1600; NT = NPX // PS
DEV = 'cuda'; MEAN = torch.tensor([0.485, 0.456, 0.406], device=DEV).view(1, 3, 1, 1); STD = torch.tensor([0.229, 0.224, 0.225], device=DEV).view(1, 3, 1, 1)
DMIN, DMAX, WORK_W = 1.9, 4.0, 1920
MASK_R = float(sys.argv[sys.argv.index('--mask-robot') + 1]) if '--mask-robot' in sys.argv else 0.0
FEAT_NAME = 'features.npz' if MASK_R == 0 else f'features_maskrobot{MASK_R:g}.npz'


def dinov2():
    """Token extractor of the selected BACKBONE (name kept for the callers): x (B,3,H,W) normalised -> (B, N, C)."""
    if BACKBONE == 'dinov3':
        from ml.dinov3 import features as fx3
        net3 = fx3.load_backbone(fx3.DEFAULT_MODEL).to(DEV).eval(); return lambda x: fx3.patch_tokens(net3, x)
    if BACKBONE == 'resnet18':
        from torchvision.models import resnet18
        r = resnet18(weights=None); r.load_state_dict(torch.load(ROOT / 'models/pretrained/resnet18_imagenet1k_v1.pth', map_location='cpu', weights_only=True))
        body = torch.nn.Sequential(r.conv1, r.bn1, r.relu, r.maxpool, r.layer1, r.layer2, r.layer3).to(DEV).eval()
        def fwd_r(x):
            with torch.no_grad():
                return body(x).flatten(2).transpose(1, 2)                         # layer3: 256 channels, stride 16
        return fwd_r
    from ml.dinov2 import features as fx
    net = fx.load_backbone(fx.DEFAULT_REPO_PATH, fx.DEFAULT_WEIGHTS_PATH).to(DEV).eval()
    return lambda x: fx.patch_tokens(net, x)


def grid_image(img_t, M, c0, Rri, rp, sc, tw, th):
    """North-up odometry grid around rp -> (3, NPX, NPX) image on GPU and a validity mask, by grid_sample."""
    xs = rp[0] - HALF + (torch.arange(NPX, device=DEV) + 0.5) * RES
    ys = rp[1] + HALF - (torch.arange(NPX, device=DEV) + 0.5) * RES          # row 0 = north
    gy, gx = torch.meshgrid(ys, xs, indexing='ij')
    P = torch.stack([gx - c0[0], gy - c0[1]], -1).double()
    Mt = torch.tensor(M, device=DEV); Rt = torch.tensor(Rri, device=DEV)
    rr = P @ Mt[:, :2].T + Mt[:, 2]; q = torch.cat([rr, torch.ones_like(rr[..., :1])], -1) @ Rt.T; uv = q[..., :2] / q[..., 2:3]
    u, v = uv[..., 0] * sc, uv[..., 1] * sc; W0, H0 = tw * sc, th * sc
    ok = (u > 0.03 * W0) & (u < 0.97 * W0) & (v > 0.03 * H0) & (v < 0.97 * H0)
    g = torch.stack([u / (W0 - 1) * 2 - 1, v / (H0 - 1) * 2 - 1], -1).float()[None]
    out = Fnn.grid_sample(img_t, g, mode='bilinear', align_corners=True)[0]
    return out, ok


def stage1(S):
    fwd = dinov2(); acc = {}; acc_ring = {}; keep = {}; SCR.mkdir(parents=True, exist_ok=True); t0 = time.time()
    for rec, P in REC.items():
        trk = np.load(P['track']); tel = np.genfromtxt(P['tel'], delimiter=',', names=True); off = json.load(open(P['clock']))['offset_s']
        od = read_table(P['odom']); chk = {int(r['frame']): int(r['flag']) for r in csv.DictReader(open(P['check']))}
        maps = frame_mappings(trk, tel, off, od, chk, 48, 2.0, 2590.0)
        tw, th = float(trk['width']), float(trk['height']); sc = WORK_W / tw
        pts = [(i, s) for i, s in enumerate(S) if s['image_source'] == P['source']]
        cxy = np.array([s['xy_yaw'][:2] for _, s in pts]); cyaw = np.array([s['xy_yaw'][2] for _, s in pts])
        tok_xy = np.stack(np.meshgrid((np.arange(NT) + 0.5) * PS * RES - HALF, HALF - (np.arange(NT) + 0.5) * PS * RES), -1)  # (NT,NT,2) rel. to rp
        print(f'{rec}: {len(maps)} frames with a mapping, {len(pts)} patches in this frame', flush=True)
        cap = cv2.VideoCapture(str(P['video'])); want = sorted(maps); ws = set(want); pos = want[0]; cap.set(cv2.CAP_PROP_POS_FRAMES, pos); n = 0
        while pos <= want[-1]:
            if not cap.grab():
                break
            if pos in ws:
                ok_, img = cap.retrieve(); img = cv2.resize(img, (WORK_W, int(round(th * sc))), interpolation=cv2.INTER_AREA)
                M, c0, Rri, s_, rp = maps[pos]
                it = torch.from_numpy(img[..., ::-1].copy()).to(DEV).permute(2, 0, 1)[None].float().div(255)
                gimg, ok = grid_image(it, M, c0, Rri, rp, sc, tw, th)
                x = ((gimg[None] - MEAN) / STD); x = x * ok[None, None].float()          # outside the frame -> mean colour
                if MASK_R > 0:                                                              # control: blank the robot
                    rr_ = (torch.arange(NPX, device=DEV) + 0.5) * RES - HALF
                    x = x * (torch.hypot(rr_[None, :], rr_[:, None]) > MASK_R)[None, None].float()
                T = fwd(x)[0].float().reshape(NT, NT, -1)                                   # (NT, NT, 384)
                tv = Fnn.avg_pool2d(ok[None, None].float(), PS)[0, 0] > 0.9                  # token valid
                d = np.hypot(*(cxy - rp).T); near = np.flatnonzero((d >= DMIN) & (d <= DMAX))
                Tn = T.cpu().numpy(); tvn = tv.cpu().numpy()
                for k in near:
                    rxy = tok_xy - (cxy[k] - rp); c, s = np.cos(-cyaw[k]), np.sin(-cyaw[k])
                    u = rxy[..., 0] * c - rxy[..., 1] * s; v = rxy[..., 0] * s + rxy[..., 1] * c
                    m = (np.abs(u) <= 0.75) & (np.abs(v) <= 0.75) & tvn
                    if m.sum() >= 4:
                        pid = pts[k][1]['patch_id']; a = acc.setdefault(pid, [np.zeros(Tn.shape[-1]), 0])
                        a[0] += Tn[m].mean(0); a[1] += 1
                        ring = (np.maximum(np.abs(u), np.abs(v)) > 0.75) & (np.maximum(np.abs(u), np.abs(v)) <= 2.25) & tvn
                        if ring.sum() >= 8:                                                  # control: surroundings only
                            b = acc_ring.setdefault(pid, [np.zeros(Tn.shape[-1]), 0]); b[0] += Tn[ring].mean(0); b[1] += 1
                if n % 25 == 0 and MASK_R == 0:
                    np.savez_compressed(SCR / f'{rec}_{pos:06d}.npz', tokens=Tn.astype(np.float16), valid=tvn, rp=rp, img=(gimg.permute(1, 2, 0).cpu().numpy() * 255).astype(np.uint8)[::2, ::2],
                                        pos=pos, t=float(tel['t_drone_s'][pos] + off))
                    keep[f'{rec}_{pos:06d}'] = rp
                n += 1
                if n % 100 == 0:
                    print(f'  {rec} {n}/{len(want)} frames, {len(acc)} patches with features, {time.time() - t0:.0f} s', flush=True)
            pos += 1
        cap.release()
    ids = sorted(acc); feat = np.array([acc[i][0] / acc[i][1] for i in ids]); nv = np.array([acc[i][1] for i in ids])
    rid = [i for i in ids if i in acc_ring]
    np.savez_compressed(OUT / FEAT_NAME, patch_id=np.array(ids), whole=feat.astype(np.float32), n_frames=nv,
                        ring_id=np.array(rid), ring=np.array([acc_ring[i][0] / acc_ring[i][1] for i in rid], np.float32))
    if '--features-only' in sys.argv:
        print('features written', OUT / FEAT_NAME); sys.exit(0)
    return dict(zip(ids, feat)), dict(zip(ids, nv))


def crop_features(S, ids):
    fwd_c = dinov2(); out = {}
    for i in range(0, len(ids), 128):
        b = ids[i:i + 128]
        x = torch.from_numpy(np.stack([np.asarray(Image.open(D / S[j]['image']).convert('RGB')) for j in b])).to(DEV).permute(0, 3, 1, 2).float().div(255)
        x = (Fnn.interpolate(x, size=(224, 224), mode='bilinear', align_corners=False, antialias=True) - MEAN) / STD
        f = fwd_c(x).float().mean(1).cpu().numpy()
        for j, v in zip(b, f):
            out[S[j]['patch_id']] = v
    return out


def ridge_fit(X, y, alphas=10.0 ** np.arange(-1, 4.5, 0.5), k=5, seed=0):
    mu, sd = X.mean(0), X.std(0) + 1e-9; Z = (X - mu) / sd
    def fit(Z, y, a):
        A = np.c_[np.ones(len(Z)), Z]; return np.linalg.solve(A.T @ A + np.diag([0] + [a] * Z.shape[1]), A.T @ y)
    fold = np.random.default_rng(seed).permutation(len(y)) % k; best = None
    for a in alphas:
        e = 0.0
        for f in range(k):
            w = fit(Z[fold != f], y[fold != f], a); e += np.sum((np.c_[np.ones((fold == f).sum()), Z[fold == f]] @ w - y[fold == f]) ** 2)
        if best is None or e < best[0]:
            best = (e, a)
    w = fit(Z, y, best[1]); return lambda Xn: np.c_[np.ones(len(Xn)), (Xn - mu) / sd] @ w, best[1]


def mlp_head(Xtr, ytr, Xte, seeds=(0, 1, 2), epochs=100, lr=5e-5, bs=256):
    """POST-HOC secondary: the paper-protocol head (384-256-64-1, sigmoid, min-max labels, Adam 5e-5, batch 256,
    100 epochs, best of a 10 % validation split), on frozen standardised features; seeds averaged."""
    mu, sd = Xtr.mean(0), Xtr.std(0) + 1e-9; lo, hi = ytr.min(), ytr.max(); preds = []
    for sd_ in seeds:
        g = torch.Generator().manual_seed(sd_); torch.manual_seed(sd_)
        perm = torch.randperm(len(Xtr), generator=g).numpy(); nv = max(1, len(Xtr) // 10); va, tr = perm[:nv], perm[nv:]
        X = torch.tensor((Xtr - mu) / sd, dtype=torch.float32, device=DEV); Y = torch.tensor((ytr - lo) / (hi - lo + 1e-12), dtype=torch.float32, device=DEV)
        net = torch.nn.Sequential(torch.nn.Linear(X.shape[1], 256), torch.nn.ReLU(), torch.nn.Linear(256, 64), torch.nn.ReLU(), torch.nn.Linear(64, 1), torch.nn.Sigmoid()).to(DEV)
        opt = torch.optim.Adam(net.parameters(), lr=lr); best = (np.inf, None)
        for _ in range(epochs):
            net.train(); o = torch.from_numpy(np.random.default_rng(sd_ + _).permutation(tr)).to(DEV)
            for i in range(0, len(o), bs):
                b = o[i:i + bs]; opt.zero_grad(); loss = ((net(X[b])[:, 0] - Y[b]) ** 2).mean(); loss.backward(); opt.step()
            net.eval()
            with torch.no_grad():
                v = float(((net(X[va])[:, 0] - Y[va]) ** 2).mean())
            if v < best[0]:
                best = (v, {k: t.clone() for k, t in net.state_dict().items()})
        net.load_state_dict(best[1]); net.eval()
        with torch.no_grad():
            preds.append(net(torch.tensor((Xte - mu) / sd, dtype=torch.float32, device=DEV))[:, 0].cpu().numpy() * (hi - lo) + lo)
    return np.mean(preds, 0)


def boot(y, pb, pa, cl, nb=5000, seed=0):
    rng = np.random.default_rng(seed); uc = np.unique(cl); mem = {c: np.flatnonzero(cl == c) for c in uc}
    rm = lambda p, ix: np.sqrt(np.mean((p[ix] - y[ix]) ** 2)); d = []
    for _ in range(nb):
        ix = np.concatenate([mem[c] for c in rng.choice(uc, len(uc))]); d.append(rm(pb, ix) - rm(pa, ix))
    al = np.arange(len(y)); ci = [float(np.percentile(d, 2.5)), float(np.percentile(d, 97.5))]
    return dict(point=float(rm(pb, al) - rm(pa, al)), ci=ci, verdict='PASS' if ci[1] < 0 else ('FAIL' if ci[0] > 0 else 'INCONCLUSIVE'))


def spear(a, b):
    r = lambda v: np.argsort(np.argsort(v)); return float(np.corrcoef(r(a), r(b))[0, 1]) if len(a) > 5 and np.ptp(a) > 0 and np.ptp(b) > 0 else float('nan')


def main():
    t0 = time.time(); OUT.mkdir(parents=True, exist_ok=True)
    S = json.load(open(D / 'dataset.json'))['samples']; pidx = {s['patch_id']: i for i, s in enumerate(S)}
    if '--reuse' in sys.argv and (OUT / 'features.npz').exists():
        z = np.load(OUT / 'features.npz'); whole = dict(zip(z['patch_id'], z['whole'])); nfr = dict(zip(z['patch_id'], z['n_frames']))
    else:
        whole, nfr = stage1(S)
    ids = [pidx[p] for p in whole]; crop = crop_features(S, ids)
    keep = np.array(sorted(ids)); Sk = [S[i] for i in keep]
    surfs = sorted({s['terrain'] for s in Sk}); A = np.array([[s['terrain'] == u for u in surfs] for s in Sk], float)
    B = np.array([crop[s['patch_id']] for s in Sk]); C = np.array([whole[s['patch_id']] for s in Sk]); cl = np.array([s['site_id'] for s in Sk])
    ter = np.array([s['terrain'] for s in Sk])
    from collections import Counter
    L = ['# Addendum L — whole-frame DINOv2 features vs 1.5 m crops (REAL Jackal, session-3 drone video)', '',
         f'{len(Sk)} of {len(S)} steady patches got a whole-frame feature (median {int(np.median(list(nfr.values())))} frames each). '
         f"By recording: {dict(Counter(s['recording'] for s in Sk))}.", '',
         'A = surface type only; B = DINOv2 on the 1.5 m crop (current method); C = DINOv2 on the whole frame (new).',
         'Same ridge for all (alpha by inner CV). Δ < 0 = first is better. PASS = whole 95 % CI < 0.', '']
    folds = {'J1': json.load(open(D / 'folds_s3_blocks5.json')), 'J2': json.load(open(D / 'folds_cross_day.json'))}
    res = {}
    for J, FD in folds.items():
        for metric in ('Mz', 'Momega'):
            y = np.array([s[metric] for s in Sk]); P = {k: np.full(len(Sk), np.nan) for k in 'ABC'}; al = {k: [] for k in 'ABC'}
            for fd in FD:
                te = np.array([s[fd['field']] in set(fd['test']) for s in Sk]); tr = np.array([s[fd['field']] in set(fd['train']) for s in Sk])
                if tr.sum() < 30 or te.sum() == 0:
                    continue
                for k, X in (('A', A), ('B', B), ('C', C)):
                    f, a = ridge_fit(X[tr], y[tr]); P[k][te] = f(X[te]); al[k].append(float(a))
            ok = np.isfinite(P['A']) & np.isfinite(P['B']) & np.isfinite(P['C'])
            yy, cc = y[ok], cl[ok]; R = {k: float(np.sqrt(np.mean((P[k][ok] - yy) ** 2))) for k in 'ABC'}
            const = float(np.sqrt(np.mean((yy - yy.mean()) ** 2)))
            r = dict(n=int(ok.sum()), rmse=R, rmse_overall_mean=const, alphas=al, C_minus_B=boot(yy, P['C'][ok], P['B'][ok], cc),
                     C_minus_A=boot(yy, P['C'][ok], P['A'][ok], cc), B_minus_A=boot(yy, P['B'][ok], P['A'][ok], cc),
                     within_surface_spearman={k: {u: spear(P[k][ok][ter[ok] == u], yy[ter[ok] == u]) for u in surfs if (ter[ok] == u).sum() >= 20} for k in 'BC'})
            res[f'{J}|{metric}'] = r
            fm = (lambda v: f'{v:.4f}') if metric == 'Momega' else (lambda v: f'{v:.3f}')
            L += [f'## {J} — {metric} (n = {r["n"]})', '', '| comparison | RMSE first | RMSE second | Δ [95 % CI] | verdict |', '|---|---|---|---|---|']
            for key, a_, b_ in (('C_minus_B', 'C', 'B'), ('C_minus_A', 'C', 'A'), ('B_minus_A', 'B', 'A')):
                d = r[key]; L.append(f"| {a_} vs {b_} | {fm(R[a_])} | {fm(R[b_])} | {fm(d['point'])} [{fm(d['ci'][0])}, {fm(d['ci'][1])}] | {d['verdict']} |")
            ws = r['within_surface_spearman']
            L += ['', 'Within-surface ranking (Spearman): ' + '; '.join(f"{k}: " + ', '.join(f'{u} {v:.2f}' for u, v in ws[k].items() if np.isfinite(v)) for k in 'BC'), '']
    L += ['## POST-HOC secondary (not preregistered): the paper-protocol neural head instead of ridge', '',
          'Same samples and folds; B and C features into the 384-256-64-1 sigmoid head, 3 seeds. A stays the surface ridge.', '',
          '| test | target | RMSE A surface | RMSE B crop + head | RMSE C whole + head | C − B [95 % CI] | verdict | C − A [95 % CI] | verdict |', '|---|---|---|---|---|---|---|---|---|']
    for J, FD in folds.items():
        for metric in ('Mz', 'Momega'):
            y = np.array([s[metric] for s in Sk]); P = {k: np.full(len(Sk), np.nan) for k in 'ABC'}
            for fd in FD:
                te = np.array([s[fd['field']] in set(fd['test']) for s in Sk]); tr = np.array([s[fd['field']] in set(fd['train']) for s in Sk])
                if tr.sum() < 30 or te.sum() == 0:
                    continue
                f, _ = ridge_fit(A[tr], y[tr]); P['A'][te] = f(A[te]); P['B'][te] = mlp_head(B[tr], y[tr], B[te]); P['C'][te] = mlp_head(C[tr], y[tr], C[te])
            ok = np.isfinite(P['A']) & np.isfinite(P['B']) & np.isfinite(P['C']); yy, cc = y[ok], cl[ok]
            R = {k: float(np.sqrt(np.mean((P[k][ok] - yy) ** 2))) for k in 'ABC'}; cb, ca = boot(yy, P['C'][ok], P['B'][ok], cc), boot(yy, P['C'][ok], P['A'][ok], cc)
            res[f'posthoc_head|{J}|{metric}'] = dict(rmse=R, C_minus_B=cb, C_minus_A=ca)
            fm = (lambda v: f'{v:.4f}') if metric == 'Momega' else (lambda v: f'{v:.3f}')
            L.append(f"| {J} | {metric} | {fm(R['A'])} | {fm(R['B'])} | {fm(R['C'])} | {fm(cb['point'])} [{fm(cb['ci'][0])}, {fm(cb['ci'][1])}] | {cb['verdict']} | "
                     f"{fm(ca['point'])} [{fm(ca['ci'][0])}, {fm(ca['ci'][1])}] | {ca['verdict']} |")
    L.append('')
    v1, v2 = res['J1|Mz']['C_minus_B']['verdict'], res['J2|Mz']['C_minus_B']['verdict']
    w1, w2 = res['J1|Mz']['C_minus_A']['verdict'], res['J2|Mz']['C_minus_A']['verdict']
    L += [f'**Preregistered verdict (Mz):** whole frame vs crop: J1 {v1}, J2 {v2}; whole frame vs surface type: J1 {w1}, J2 {w2}.', '']
    json.dump(res, open(OUT / 'results.json', 'w'), indent=1, default=float)
    L += deploy_figure(Sk, C, A, keep, folds['J1'][0], surfs)
    L += ['', f'Run time {time.time() - t0:.0f} s on {torch.cuda.get_device_name(0)}.']
    (OUT / 'RESULTS.md').write_text('\n'.join(L) + '\n'); print('\n'.join(L))


def pooled_windows(p):
    """Saved frame -> (window features (NT,NT,C) averaged over 4 x 4 squares ~1.4 m, mask of windows fully in frame, z)."""
    z = np.load(p); T = z['tokens'].astype(np.float32); tv = z['valid']
    Tt = torch.from_numpy(T * tv[..., None]).permute(2, 0, 1)[None]; Vt = torch.from_numpy(tv.astype(np.float32))[None, None]
    cnt = Fnn.avg_pool2d(Vt, 4, 1); Tp = Fnn.avg_pool2d(Tt, 4, 1) / cnt.clamp(min=1e-6)
    Tp = Fnn.pad(Tp, (1, 2, 1, 2), mode='replicate'); full = Fnn.pad((cnt > 0.999).float(), (1, 2, 1, 2))[0, 0].numpy() > 0.5
    return Tp[0].permute(1, 2, 0).numpy(), full, z


def deploy_figure(Sk, C, A, keep, fd, surfs):
    """Held-out block view. Squares are averaged over 4 x 4 windows (~1.4 m, the training scale). Unknown = a window
    whose nearest training-patch feature is farther than the 95th percentile of the same distance for single-frame
    windows within 2.5 m of the robot in TRAINING-block frames (same pipeline on both sides; fixes the first version,
    which compared single squares with multi-frame patch means and marked everything unknown)."""
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    from ml.costmap.costmap import dijkstra
    tr = np.array([s[fd['field']] in set(fd['train']) for s in Sk]); te_blocks = set(fd['test'])
    y = np.array([s['Mz'] for s in Sk])
    mu, sd = C[tr].mean(0), C[tr].std(0) + 1e-9; G = torch.from_numpy((C[tr] - mu) / sd).to(DEV).float()
    nnd = lambda X: torch.cdist(torch.from_numpy((X - mu) / sd).to(DEV).float(), G).min(1).values.cpu().numpy()
    def near(src, rp, which):
        q = np.array([Sk[i]['xy_yaw'][:2] for i in range(len(Sk)) if Sk[i]['image_source'] == src and (Sk[i][fd['field']] in te_blocks) == which])
        return len(q) and np.min(np.hypot(*(q - rp).T)) < 3
    rel = (np.arange(NT) + 0.5) * PS * RES - HALF; RR = np.hypot(rel[None, :], rel[:, None])
    tr_frames, te_frames = [], []
    for p in sorted(SCR.glob('*.npz')):
        rp = np.load(p)['rp']; src = REC[p.name[:4]]['source']
        (te_frames if near(src, rp, True) else tr_frames if near(src, rp, False) else []).append(p)
    cal = []
    for p in tr_frames:
        Tw, full, z = pooled_windows(p); m = full & (RR < 2.5) & (RR > 1.0)
        if m.any():
            cal.append(nnd(Tw[m]))
    thr = float(np.percentile(np.concatenate(cal), 95)) if cal else np.inf
    L = ['## Deployment view (held-out block, J1 fold 0; paper-protocol head trained on the other blocks)', '',
         f'Unknown threshold from {len(tr_frames)} training-block frames: {thr:.1f}.']
    if not te_frames:
        return L + ['No saved frame lies on a held-out block.']
    pick = [te_frames[i] for i in np.linspace(0, len(te_frames) - 1, min(3, len(te_frames))).astype(int)]
    for p in pick:
        Tw, full, z = pooled_windows(p); rp = z['rp']
        flat = Tw[full]; pred = np.full((NT, NT), np.nan); pred[full] = mlp_head(C[tr], y[tr], flat)
        dist = np.full((NT, NT), np.inf); dist[full] = nnd(flat)
        known = full & (dist <= thr) & (RR > 0.6)
        cost = np.where(known, np.clip(pred, 0.05, None), np.nan)
        rec = p.name[:4]; od = read_table(REC[rec]['odom']); t = float(z['t'])
        g = lambda xy: (int(np.clip((HALF - (xy[1] - rp[1])) / (PS * RES), 0, NT - 1)), int(np.clip((xy[0] - rp[0] + HALF) / (PS * RES), 0, NT - 1)))
        drove = np.c_[np.interp(np.linspace(t, t + 15, 60), od['t'], od['x']), np.interp(np.linspace(t, t + 15, 60), od['t'], od['y'])]
        inside = [q for q in drove if known[g(q)]]                                             # goal: last point of the actual
        start = g(rp); goal = g(inside[-1]) if inside else g(drove[-1])                       # future path still inside the frame
        fill = float(np.nanmedian(cost)) if np.isfinite(cost).any() else 1.0
        cost[start] = cost[start] if np.isfinite(cost[start]) else fill
        cost[goal] = cost[goal] if np.isfinite(cost[goal]) else fill                      # endpoints are where the robot was
        drove = np.c_[np.interp(np.linspace(t, t + 15, 60), od['t'], od['x']), np.interp(np.linspace(t, t + 15, 60), od['t'], od['y'])]
        fig, ax = plt.subplots(1, 3, figsize=(21, 7.5), constrained_layout=True)
        ys_, xs_ = np.nonzero(full); r0, r1 = max(ys_.min() - 2, 0), min(ys_.max() + 3, NT); c0_, c1_ = max(xs_.min() - 2, 0), min(xs_.max() + 3, NT)
        lim = lambda a_: (a_.set_xlim(c0_ * PS * RES - HALF, c1_ * PS * RES - HALF), a_.set_ylim(HALF - r1 * PS * RES, HALF - r0 * PS * RES))
        ext = [-HALF, HALF, -HALF, HALF]
        ax[0].imshow(z['img'], extent=ext); ax[0].set_title(f'Drone frame, north-up ({rec}, frame {int(z["pos"])})')
        im = ax[1].imshow(np.where(known, pred, np.nan), extent=ext, cmap='viridis', vmin=np.nanpercentile(y, 5), vmax=np.nanpercentile(y, 95))
        ax[1].imshow(np.where(full & ~known, 1.0, np.nan), extent=ext, cmap='Greys', vmin=0, vmax=1.6, alpha=0.8)
        fig.colorbar(im, ax=ax[1], fraction=0.046, label='predicted vibration Mz'); ax[1].set_title('Predicted Mz per 35 cm square (grey = unknown)')
        ax[2].imshow(z['img'], extent=ext)
        cxy = lambda rc: ((rc[1] + 0.5) * PS * RES - HALF, HALF - (rc[0] + 0.5) * PS * RES)
        for name, w, col, ls in (('shortest', 1, '#222222', '--'), ('least vibration', 0, '#d62728', '-')):
            try:
                c2 = np.where(np.isfinite(cost), cost if w == 0 else 1.0, np.nan)
                path, _ = dijkstra(c2, start, goal, PS * RES, 0.0)
                xy_ = np.array([cxy(rc) for rc in path]); ax[2].plot(xy_[:, 0], xy_[:, 1], color=col, lw=3, ls=ls, label=name)
            except Exception as e:
                L.append(f'- {p.name}: {name} route not found ({type(e).__name__}: {str(e)[:80]})')
        ax[2].plot(drove[:, 0] - rp[0], drove[:, 1] - rp[1], color='#1f77b4', lw=2, label='robot, next 15 s (actual)')
        ax[2].legend(loc='lower left', fontsize=9); ax[2].set_title('Routes inside the frame')
        for a_ in ax:
            lim(a_); a_.set_xlabel('east of robot (m)'); a_.set_ylabel('north of robot (m)')
        out = OUT / f'deploy_{p.stem}.png'; fig.savefig(out, dpi=80); plt.close(fig)
        L.append(f'- `{out.name}`: {known.sum() / max(full.sum(), 1):.0%} of in-frame squares known.')
    return L

if __name__ == '__main__':
    main()
