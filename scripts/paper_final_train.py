#!/usr/bin/env python3
"""Train ONE final paper-protocol model on all of a dataset (90/10 train/val) and save a loadable checkpoint (W6).

  paper_final_train.py DATASET_JSON [...] --out DIR --metric Mz --model resnet18|dinov2|dinov3
        [--seed 0] [--epochs 100] [--views-field views]

Same protocol as scripts/paper_protocol_cv.py (it reuses its loader, image store, training loop and GPU guard): ResNet18
fine-tuned or frozen DINOv2/DINOv3 + 3-layer sigmoid head, batch 256, Adam lr 5e-5, 256 px (DINO 224 px), labels min-max
normalised on the TRAINING split, one view sampled per step, best-validation checkpoint over a fixed epoch budget.
Split: grouped 90/10 by --group-field (patch_id) with the fold-seed hash of paper_protocol_cv.py. There is NO held-out
test set: the validation predictions written here select the checkpoint and are not an independent error estimate
(the error estimates are the CV results in results/20261002_paper_completion/).

Output (fresh DIR): model.pt  {'format': 'paper_protocol_cv/v1', 'model', 'metric', 'state_dict' (resnet18: full net;
DINO: head only), 'normalization': {min, max, constant}, 'pixels', 'feature_mu'/'feature_sd' (DINO), 'dino_meta'},
protocol.json, val_predictions.json (canonical image path, target, prediction), history.json.
Load it with scripts/build_costmap.py (Predictor detects the format).
"""
import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import paper_protocol_cv as ppc  # noqa: E402


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('datasets', nargs='+', type=Path)
    ap.add_argument('--out', type=Path, required=True)
    ap.add_argument('--metric', required=True)
    ap.add_argument('--model', required=True, choices=ppc.MODEL_NAMES)
    ap.add_argument('--seed', type=int, default=0)
    ap.add_argument('--epochs', type=int, default=100)
    ap.add_argument('--batch-size', type=int, default=256)
    ap.add_argument('--lr', type=float, default=5e-5)
    ap.add_argument('--pixels', type=int, default=256)
    ap.add_argument('--dino-pixels', type=int, default=224)
    ap.add_argument('--fold-seed', type=int, default=0)
    ap.add_argument('--val-fraction', type=float, default=0.1)
    ap.add_argument('--group-field', default='patch_id')
    ap.add_argument('--views-field', default=None)
    ap.add_argument('--resnet-weights', type=Path, default=ppc.ROOT / 'models/pretrained/resnet18_imagenet1k_v1.pth')
    ap.add_argument('--device', default='cuda')
    ap.add_argument('--allow-fixture', action='store_true')
    ap.add_argument('--no-yield', action='store_true')
    ap.add_argument('--note', default='')
    args = ap.parse_args(argv)
    ppc._YIELD['enabled'] = not args.no_yield
    torch.backends.cudnn.benchmark = False
    torch.backends.cudnn.deterministic = True
    torch.use_deterministic_algorithms(True, warn_only=True)
    device = torch.device(args.device)
    t0 = time.time()
    samples, meta = ppc.load_samples(args.datasets, args.metric, args.views_field, args.allow_fixture)
    work = args.out.resolve()
    work.mkdir(parents=True, exist_ok=False)
    keys = sorted({str(s[args.group_field]) for s in samples})
    val_keys = ppc._val_split(keys, args.fold_seed, 'final', args.val_fraction)
    rows = {'train': [s for s in samples if str(s[args.group_field]) not in val_keys],
            'val': [s for s in samples if str(s[args.group_field]) in val_keys]}
    store = ppc.ImageStore(0.0)
    for s in samples:
        s['_ci'] = store.add(s['_image'], s['_sha'])
        s['_vi'] = [store.add(p, h) for p, h in s['_views']]
    imgs = store.stack(device)
    ytr = np.array([float(s[args.metric]) for s in rows['train']])
    lo, hi, const = float(ytr.min()), float(ytr.max()), float(ytr.mean())
    if hi <= lo:
        raise ValueError('zero-variance training labels')
    norm = lambda v: (np.asarray(v, float) - lo) / (hi - lo)  # noqa: E731
    labels_n = {'train': norm([float(s[args.metric]) for s in rows['train']]),
                'val': norm([float(s[args.metric]) for s in rows['val']])}
    labels_n['test'] = labels_n['val']
    fold_rows = {sp: [(s['_ci'], s['_vi']) for s in rows[sp]] for sp in rows}
    fold_rows['test'] = fold_rows['val']
    feats, dmeta = None, None
    if args.model != 'resnet18':
        ppc.wait_for_gpu() if not args.no_yield else None
        fwd, net, dmeta = ppc.dino_extractor(args.model, device)
        chunks = [fwd(ppc.to_model_input(imgs[i:i + 256], args.dino_pixels)) for i in range(0, len(imgs), 256)]
        allf = torch.cat(chunks)
        del net
        tr_idx = sorted({i for s in rows['train'] for i in (s['_vi'] or [s['_ci']])})
        ft = allf[torch.tensor(tr_idx, device=device)]
        feats = {'all': allf, 'mu': ft.mean(0, keepdim=True), 'sd': ft.std(0, keepdim=True).clamp_min(1e-6)}
    keep = {}
    pn, hist, best_ep, best_val = ppc.train_one(args.model, fold_rows, labels_n, imgs, feats, args, args.seed, device,
                                                None, None, keep_state=keep)
    pred = pn * (hi - lo) + lo
    target = np.array([float(s[args.metric]) for s in rows['val']])
    ckpt = {'format': 'paper_protocol_cv/v1', 'model': args.model, 'metric': args.metric,
            'state_dict': keep['state_dict'], 'normalization': {'min': lo, 'max': hi, 'constant': const},
            'pixels': args.pixels if args.model == 'resnet18' else args.dino_pixels,
            'input': 'RGB [0,1] -> float16 -> antialiased bilinear resize -> ImageNet mean/std (paper_protocol_cv.to_model_input)',
            'dino_meta': dmeta, 'seed': args.seed, 'best_epoch': best_ep}
    if feats is not None:
        ckpt['feature_mu'] = feats['mu'].cpu(); ckpt['feature_sd'] = feats['sd'].cpu()
    torch.save(ckpt, work / 'model.pt')
    commit, dirty = ppc.git_state()
    prot = {k: (str(v) if isinstance(v, Path) else v) for k, v in vars(args).items()}
    prot.update({'git_commit': commit, 'git_dirty_tracked': dirty, 'datasets': meta, 'n_samples': len(samples),
                 'n_train': len(rows['train']), 'n_val': len(rows['val']), 'n_unique_images': len(store.tensors),
                 'normalization': ckpt['normalization'], 'best_epoch': best_ep, 'best_val_rmse_norm': best_val,
                 'val_rmse': float(np.sqrt(np.mean((pred - target) ** 2))),
                 'val_rmse_constant': float(np.sqrt(np.mean((const - target) ** 2))),
                 'val_note': 'validation selects the checkpoint: NOT an independent test error',
                 'source_sha256': ppc.sha256_file(__file__), 'ppc_source_sha256': ppc.sha256_file(ppc.__file__),
                 'resnet_weights_sha256': ppc.sha256_file(args.resnet_weights) if args.model == 'resnet18' else None,
                 'dino_meta': dmeta, 'wall_s': time.time() - t0, 'gpu_yield_wait_s': ppc._YIELD['waited_s'],
                 'checkpoint_sha256': ppc.sha256_file(work / 'model.pt')})
    (work / 'protocol.json').write_text(json.dumps(prot, indent=2))
    (work / 'history.json').write_text(json.dumps(hist))
    (work / 'val_predictions.json').write_text(json.dumps(
        [{'patch_id': s['patch_id'], 'image': str(s['_image']), 'target': float(t), 'pred': float(p)}
         for s, t, p in zip(rows['val'], target, pred)], indent=1))
    print(json.dumps({k: prot[k] for k in ('n_train', 'n_val', 'best_epoch', 'val_rmse', 'val_rmse_constant')}))


if __name__ == '__main__':
    main()
