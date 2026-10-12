#!/usr/bin/env python3
"""Addendum K: do DINO token clusters (appearance groups) explain vibration WITHIN a surface? REAL data, GPU.

Preregistered in results/20261008_jackal_s3_drone_patches/PROTOCOL.md (Addendum K).
1. Frozen DINOv2 ViT-S/14 (primary) and DINOv3 ViT-S/16 patch tokens of every steady patch
   (datasets/20261011_prior_map_v6_steady, 128 px -> 224 px bilinear, ImageNet normalisation): 256 tokens per patch.
2. Per fold: k-means (cosine, GPU, 50 iterations, seed 0) on the TRAINING patches' tokens, k = 8 and 16;
   per patch the share of its tokens in each cluster.
3. Ridge (alpha 1, standardised, training fold): A = surface one-hot; B = surface one-hot + cluster shares.
4. J1 within s3 (5 folds, 40 m blocks), J2 cross-day s3 -> s1 + s2; Mz (primary), Momega.
   Cluster bootstrap over site_id (10 m stretches), 5000: PASS = 95 % CI of RMSE(B) - RMSE(A) entirely < 0.
5. Figure: coloured k = 8 cluster map of part of the s3 R1 mosaic + example squares per cluster.
Writes results/20261012_dino_token_clusters/{RESULTS.md, results.json, cluster_map.png, cluster_examples.png}.
"""
import json
import sys
import time
from pathlib import Path

import numpy as np
import torch
import torch.nn.functional as Fnn
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
D = ROOT / 'datasets/20261011_prior_map_v6_steady'; OUT = ROOT / 'results/20261012_dino_token_clusters'
MEAN = torch.tensor([0.485, 0.456, 0.406]).view(1, 3, 1, 1); STD = torch.tensor([0.229, 0.224, 0.225]).view(1, 3, 1, 1)
DEV = 'cuda'


def backbone(name):
    if name == 'resnet18':                                                       # Addendum N: frozen ImageNet ResNet18, layer3
        from torchvision.models import resnet18
        r = resnet18(weights=None); r.load_state_dict(torch.load(ROOT / 'models/pretrained/resnet18_imagenet1k_v1.pth', map_location='cpu', weights_only=True))
        body = torch.nn.Sequential(r.conv1, r.bn1, r.relu, r.maxpool, r.layer1, r.layer2, r.layer3).to(DEV).eval()
        def f_r(x):
            with torch.no_grad():
                return body(x).flatten(2).transpose(1, 2)
        return f_r
    if name == 'dinov2':
        from ml.dinov2 import features as fx
        net = fx.load_backbone(fx.DEFAULT_REPO_PATH, fx.DEFAULT_WEIGHTS_PATH)
    else:
        from ml.dinov3 import features as fx
        net = fx.load_backbone(fx.DEFAULT_MODEL)
    net = net.to(DEV).eval()
    return lambda x: fx.patch_tokens(net, x)


def tokens_of(fwd, imgs_u8, bs=128):
    out = []
    for i in range(0, len(imgs_u8), bs):
        x = torch.from_numpy(imgs_u8[i:i + bs]).permute(0, 3, 1, 2).float().div(255).to(DEV)
        x = Fnn.interpolate(x, size=(224, 224), mode='bilinear', align_corners=False, antialias=True)
        x = (x - MEAN.to(DEV)) / STD.to(DEV)
        t = fwd(x)
        out.append(Fnn.normalize(t.float(), dim=-1).half())
    return torch.cat(out)                                     # (N, T, C) on GPU


def kmeans(X, k, iters=50, seed=0):
    g = torch.Generator(device=X.device).manual_seed(seed)
    C = X[torch.randperm(len(X), generator=g, device=X.device)[:k]].clone()
    for _ in range(iters):
        a = (X @ C.T).argmax(1)
        for j in range(k):
            m = a == j
            C[j] = Fnn.normalize(X[m].mean(0), dim=0) if m.any() else X[torch.randint(len(X), (1,), generator=g, device=X.device)]
    return C


def shares(T, C):
    a = (T.float() @ C.T.float()).argmax(-1)                  # (N, T)
    return torch.stack([(a == j).float().mean(1) for j in range(len(C))], 1).cpu().numpy()


def ridge(Xtr, ytr, Xte, alpha=1.0):
    mu, sd = Xtr.mean(0), Xtr.std(0) + 1e-9; A = np.c_[np.ones(len(Xtr)), (Xtr - mu) / sd]
    w = np.linalg.solve(A.T @ A + np.diag([0] + [alpha] * Xtr.shape[1]), A.T @ ytr)
    return np.c_[np.ones(len(Xte)), (Xte - mu) / sd] @ w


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
    S = json.load(open(D / 'dataset.json'))['samples']
    imgs = np.stack([np.asarray(Image.open(D / s['image']).convert('RGB')) for s in S])
    ter = np.array([s['terrain'] for s in S]); surfs = sorted(set(ter)); OH = np.array([[t == u for u in surfs] for t in ter], float)
    cl = np.array([s['site_id'] for s in S]); idx = {s['patch_id']: i for i, s in enumerate(S)}
    folds = {'J1': json.load(open(D / 'folds_s3_blocks5.json')), 'J2': json.load(open(D / 'folds_cross_day.json'))}
    res = {}; L = ['# Addendum K — DINO token clusters vs vibration within a surface (REAL Jackal)', '',
                   'A = surface type only (ridge on surface one-hot). B = surface type + share of the patch\'s DINO squares in each',
                   'appearance cluster. Δ = RMSE(B) − RMSE(A); negative = clusters help. PASS = whole 95 % CI < 0.', '']
    TOK = {}
    for model in ('dinov2', 'dinov3', 'resnet18'):
        fwd = backbone(model); T = tokens_of(fwd, imgs); TOK[model] = T; del fwd; torch.cuda.empty_cache()
        print(model, 'tokens', tuple(T.shape), f'{time.time() - t0:.0f}s', flush=True)
        for k in (8, 16):
            for J, F in folds.items():
                for metric in ('Mz', 'Momega'):
                    y = np.array([s[metric] for s in S]); pa = np.full(len(S), np.nan); pb = pa.copy()
                    for fd in F:
                        te = np.array([s[fd['field']] in set(fd['test']) for s in S]); tr = np.array([s[fd['field']] in set(fd['train']) for s in S])
                        Ttr = T[torch.from_numpy(np.flatnonzero(tr)).to(DEV)].reshape(-1, T.shape[-1])
                        sub = Ttr[torch.randperm(len(Ttr), generator=torch.Generator(device=DEV).manual_seed(0), device=DEV)[:200000]].float()
                        C = kmeans(sub, k); Sh = shares(T, C)
                        pa[te] = ridge(OH[tr], y[tr], OH[te]); pb[te] = ridge(np.c_[OH[tr], Sh[tr]], y[tr], np.c_[OH[te], Sh[te]])
                    ok = np.isfinite(pa) & np.isfinite(pb)
                    b = boot(y[ok], pb[ok], pa[ok], cl[ok])
                    ws = {u: spear(pb[ok][ter[ok] == u], y[ok][ter[ok] == u]) for u in surfs if (ter[ok] == u).sum() >= 20}
                    wa = {u: spear(pa[ok][ter[ok] == u], y[ok][ter[ok] == u]) for u in surfs if (ter[ok] == u).sum() >= 20}
                    key = f'{model}|k{k}|{J}|{metric}'
                    res[key] = dict(n=int(ok.sum()), rmse_A=float(np.sqrt(np.mean((pa[ok] - y[ok]) ** 2))), rmse_B=float(np.sqrt(np.mean((pb[ok] - y[ok]) ** 2))),
                                    diff=b, within_surface_spearman_B=ws, within_surface_spearman_A=wa)
                    print(key, res[key]['rmse_A'], res[key]['rmse_B'], b['verdict'], flush=True)
    fm = lambda m, v: f'{v:.4f}' if m == 'Momega' else f'{v:.3f}'
    L += ['| backbone | k | test | target | n | RMSE surface only | RMSE + DINO clusters | Δ [95 % CI] | verdict | within-surface Spearman (+clusters) |',
          '|---|---|---|---|---|---|---|---|---|---|']
    for key, r in res.items():
        m, k, J, metric = key.split('|'); d = r['diff']
        ws = ', '.join(f'{u} {v:.2f}' for u, v in r['within_surface_spearman_B'].items() if np.isfinite(v))
        prim = ' **(primary)**' if (m, k, metric) == ('dinov2', 'k8', 'Mz') else ''
        L.append(f"| {m} | {k[1:]} | {J} | {metric}{prim} | {r['n']} | {fm(metric, r['rmse_A'])} | {fm(metric, r['rmse_B'])} | "
                 f"{fm(metric, d['point'])} [{fm(metric, d['ci'][0])}, {fm(metric, d['ci'][1])}] | {d['verdict']} | {ws} |")
    p1, p2 = res['dinov2|k8|J1|Mz']['diff']['verdict'], res['dinov2|k8|J2|Mz']['diff']['verdict']
    L += ['', f'**Preregistered verdict (DINOv2, k = 8, Mz): J1 {p1}, J2 {p2} → '
          + ('DINO appearance groups ADD within-surface skill.**' if p1 == p2 == 'PASS' else 'no proven within-surface skill from DINO groups; the surface-level conclusion stands.**')]
    json.dump(res, open(OUT / 'results.json', 'w'), indent=1)
    # ---- figure: coloured cluster map on part of the s3 R1 mosaic (k = 8 on all s3 tokens, unsupervised)
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    T = TOK['dinov2']; s3 = np.flatnonzero([s['recording'].startswith('s3') for s in S])
    Xs = T[torch.from_numpy(s3).to(DEV)].reshape(-1, T.shape[-1]).float()
    C = kmeans(Xs[torch.randperm(len(Xs), generator=torch.Generator(device=DEV).manual_seed(0), device=DEV)[:200000]], 8)
    Sh = shares(T, C)
    z = np.load(ROOT / 'results/20261010_s3_deployment/mosaic_r1.npz'); rgb, val = z['rgb'], z['valid']
    fwd = backbone('dinov2'); W = 60                               # 1.5 m windows at 2.5 cm/px
    rows, cols = np.nonzero(val[::W, ::W]); win = [(r * W, c * W) for r, c in zip(rows, cols) if r * W + W <= val.shape[0] and c * W + W <= val.shape[1] and val[r * W:r * W + W, c * W:c * W + W].mean() > 0.9]
    lab = np.full(val.shape, -1, np.int16)
    for i in range(0, len(win), 256):
        batch = np.stack([rgb[r:r + W, c:c + W] for r, c in win[i:i + 256]])
        a = (tokens_of(fwd, batch).float() @ C.T).argmax(-1).cpu().numpy().reshape(-1, 16, 16)
        for (r, c), g in zip(win[i:i + 256], a):
            lab[r:r + W, c:c + W] = np.kron(g, np.ones((4, 4), int))[:W, :W] if W <= 64 else g
    ys, xs = np.nonzero(lab >= 0); r0, r1, c0, c1 = ys.min(), ys.max(), xs.min(), xs.max()
    pal = np.array([[31, 119, 180], [255, 127, 14], [44, 160, 44], [214, 39, 40], [148, 103, 189], [140, 86, 75], [227, 119, 194], [127, 127, 127]], np.uint8)
    cm = np.where((lab >= 0)[..., None], pal[np.clip(lab, 0, 7)], 245).astype(np.uint8)
    fig, ax = plt.subplots(1, 2, figsize=(16, 9), constrained_layout=True)
    ax[0].imshow(rgb[r0:r1, c0:c1]); ax[0].set_title('Drone mosaic, session 3 R1 (2.5 cm/px)'); ax[0].axis('off')
    ax[1].imshow(cm[r0:r1, c0:c1]); ax[1].set_title('DINOv2 appearance groups (k = 8, each square ≈ 9 cm)'); ax[1].axis('off')
    fig.savefig(OUT / 'cluster_map.png', dpi=100); plt.close(fig)
    # cluster table: share by surface, mean Mz of patches dominated by it
    dom = Sh.argmax(1); ymz = np.array([s['Mz'] for s in S])
    fig, ax = plt.subplots(8, 6, figsize=(12, 16), constrained_layout=True)
    L += ['', '## The 8 appearance groups (DINOv2, fitted on session 3; for the figure)', '',
          '| group | colour | patches where it is the largest share | surfaces of those patches | mean Mz |', '|---|---|---|---|---|']
    names = ['blue', 'orange', 'green', 'red', 'purple', 'brown', 'pink', 'grey']
    for j in range(8):
        m = np.flatnonzero(dom == j)
        sc = {u: int((ter[m] == u).sum()) for u in surfs if (ter[m] == u).sum()}
        L.append(f"| {j} | {names[j]} | {len(m)} | {', '.join(f'{u} {v}' for u, v in sorted(sc.items(), key=lambda x: -x[1]))} | {ymz[m].mean() if len(m) else float('nan'):.3f} |")
        top = m[np.argsort(-Sh[m, j])][:6] if len(m) else []
        for c in range(6):
            a_ = ax[j, c]; a_.axis('off')
            if c < len(top):
                a_.imshow(imgs[top[c]]); a_.set_title(f"{ter[top[c]]} Mz {ymz[top[c]]:.2f}", fontsize=8)
        ax[j, 0].text(-0.15, 0.5, names[j], transform=ax[j, 0].transAxes, rotation=90, va='center', ha='right', fontsize=11, color=pal[j] / 255)
    fig.savefig(OUT / 'cluster_examples.png', dpi=80); plt.close(fig)
    L += ['', f'Run time {time.time() - t0:.0f} s on {torch.cuda.get_device_name(0)}. Figures: `cluster_map.png`, `cluster_examples.png`.']
    (OUT / 'RESULTS.md').write_text('\n'.join(L) + '\n'); print('\n'.join(L))


if __name__ == '__main__':
    main()
