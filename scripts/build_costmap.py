#!/usr/bin/env python3
"""Build a predicted-roughness cost map from nadir drone frames with a trained patch model,
plan a Dijkstra path over it, and score map and path against a known strip layout.

Method (Fortin et al., arXiv 2409.18253, Sec. III-D/IV-C): an overlapping grid of patches
is cut from each frame, each patch is predicted by the trained model, and every map cell
takes the mean of all patch predictions whose footprint covers it. Patches are cut with the
same function as the training dataset (ml.aerial_features.pipeline.aligned_patch, 64 px
for 5 m) and predicted facing north and facing south, because training runs drove both ways;
the two are averaged. Patches whose centre is closer than --clearance to the parked robot
are skipped, as in training (min_robot_clearance_m).

Inputs : frames (<name>.png + <name>.json from the survey: drone_husky_frame_ned, yaw_deg,
         m_per_px), a checkpoint from loro_cv.py / split_cv.py OR from scripts/paper_final_train.py
         (format 'paper_protocol_cv/v1', detected automatically; use --patch-m 1.5 for the paper-config models,
         sigmoid output de-normalised with the stored training min/max), the strip layout, and the
         measured per-surface label (median) for scoring.
Outputs: <out>/<model>/ costmap.npz, patches.json, plans.json, map_scores.json, figures.
Interpreter: /home/holetown/ros2_env/bin/python3 (torch); plots need matplotlib, so run the
figure step with --figures-only under .venv-terrain.

Example:
  python3 scripts/build_costmap.py --model dinov2 \
    --checkpoint results/.../fold_0_seed0_to_heldout/dinov2_s0_tr/best.pt \
    --frames results/20260926_test_track_heldout/frames/heldout_N{19,29,39}_E{5,8}_20m.png \
    --layout results/20260926_test_track_heldout/layout.json \
    --truth-dataset datasets/20260926_positive_control_heldout_wingates_clean \
    --out results/20260930_costmap_heldout
"""
import argparse
import json
import math
import statistics
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))  # paper_protocol_cv (paper-format checkpoints)
from ml.aerial_features.pipeline import aligned_patch  # noqa: E402
from ml.costmap.costmap import (Grid, dijkstra, fuse_footprints, ground_footprint,  # noqa: E402
                                nadir_world_to_pixel, patch_inside, path_label_fractions,
                                path_profile, straight_path)
from ml.data_readiness.audit import sha256  # noqa: E402

HEADINGS = {'north': math.pi / 2, 'south': -math.pi / 2}


def load_frames(paths):
    frames = []
    for p in paths:
        p = Path(p); meta = json.loads(p.with_suffix('.json').read_text())
        img = Image.open(p).convert('RGB')
        n, e = meta['drone_husky_frame_ned'][:2]
        h = nadir_world_to_pixel((e, n), math.radians(meta['yaw_deg']), meta['m_per_px'], *img.size)
        frames.append({'name': p.stem, 'path': str(p), 'sha256': sha256(p), 'image': img, 'H': h,
                       'size': img.size, 'robot_xy': (meta['husky_ned'][1], meta['husky_ned'][0]),
                       'meta': {k: meta[k] for k in ('drone_husky_frame_ned', 'yaw_deg', 'tilt_deg', 'm_per_px')}})
    return frames


class Predictor:
    """Loads one trained checkpoint and predicts de-normalized labels for 64 px patches,
    with the same preprocessing its training used."""

    def __init__(self, model, checkpoint, device):
        import torch
        self.torch, self.device, self.model = torch, device, model
        saved = torch.load(checkpoint, map_location='cpu', weights_only=True)
        if str(saved.get('format', '')).startswith('paper_protocol_cv/'):
            self._init_paper(saved, checkpoint); return
        self.paper = False; cfg = saved['config']
        self.cfg, self.norm, self.pixels = cfg, cfg['normalization'], cfg['pixels']
        if model == 'resnet18':
            from ml.traversability.baseline import model as resnet
            net = resnet(); net.load_state_dict(saved['state_dict'])
        elif model == 'dinov2':
            from ml.dinov2.regressor import DEFAULT_REPO_PATH, DEFAULT_WEIGHTS_PATH, build_model
            if sha256(DEFAULT_WEIGHTS_PATH) != cfg['weights_sha256_actual']:
                raise ValueError('DINOv2 weights changed since training')
            net = build_model(DEFAULT_REPO_PATH, DEFAULT_WEIGHTS_PATH); net.head.load_state_dict(saved['head_state_dict'])
            from ml.dinov2.features import preprocess; self.pre = preprocess
        elif model == 'dinov3':
            from ml.dinov3.regressor import build_model
            net = build_model(cfg['backbone']); net.head.load_state_dict(saved['head_state_dict'])
            from ml.dinov3.features import preprocess; self.pre = preprocess
        else:
            raise ValueError(model)
        self.net = net.to(device).eval()

    def _init_paper(self, saved, checkpoint):
        """Checkpoint from scripts/paper_final_train.py (paper protocol, W6 2026-10-02): sigmoid output on labels
        min-max normalised with the TRAINING split; inputs exactly as paper_protocol_cv.py (RGB/255 -> float16 ->
        antialiased bilinear resize -> ImageNet mean/std); DINO = frozen backbone, pooled features standardised with the
        stored training mean/sd, then the head."""
        import paper_protocol_cv as ppc
        if saved['model'] != self.model:
            raise ValueError(f'checkpoint is a {saved["model"]} model, --model says {self.model}')
        self.paper, self.ppc, self.pixels = True, ppc, saved['pixels']
        self.norm = saved['normalization']
        self.cfg = {'metric': saved['metric'], 'normalization': self.norm, 'pixels': self.pixels, 'seed': saved.get('seed'),
                    'format': saved['format'], 'dataset_sha256': None, 'git_commit': None}
        prot = Path(checkpoint).with_name('protocol.json')
        if prot.exists():
            pj = json.loads(prot.read_text())
            self.cfg.update({'dataset_sha256': [d['sha256'] for d in pj.get('datasets', [])], 'git_commit': pj.get('git_commit')})
        if self.model == 'resnet18':
            from ml.traversability.baseline import model as resnet
            net = resnet(); net.load_state_dict(saved['state_dict']); self.net = net.to(self.device).eval()
            self.features = None
        else:
            fwd, _, meta = ppc.dino_extractor(self.model, self.device)
            if self.model == 'dinov2' and meta['weights_sha256'] != (saved.get('dino_meta') or {}).get('weights_sha256'):
                raise ValueError('DINOv2 weights changed since training')
            h = ppc.head(saved['feature_mu'].shape[1]); h.load_state_dict(saved['state_dict'])
            self.net = h.to(self.device).eval(); self.features = fwd
            self.mu, self.sd = saved['feature_mu'].to(self.device), saved['feature_sd'].to(self.device)

    def _paper_batch(self, patches):
        torch = self.torch
        x = torch.stack([torch.from_numpy((np.asarray(p.convert('RGB'), dtype=np.float32) / 255.0).transpose(2, 0, 1).copy())
                         .to(torch.float16) for p in patches]).to(self.device)
        x = self.ppc.to_model_input(x, self.pixels)
        with torch.no_grad():
            if self.features is None:
                return self.net(x).squeeze(1).cpu().numpy().astype(np.float64)
            return self.net((self.features(x) - self.mu) / self.sd).squeeze(1).cpu().numpy().astype(np.float64)

    def tensor(self, patch):
        a = np.asarray(patch.resize((self.pixels, self.pixels), Image.BILINEAR))
        if self.model == 'resnet18':
            a = a.astype(np.float32); a = (a - a.min()) / max(float(a.max() - a.min()), 1.)
            return self.torch.from_numpy(a.transpose(2, 0, 1).copy())
        return self.pre(a.astype(np.uint8), self.pixels)

    def __call__(self, patches, batch=64):
        if self.paper:
            out = np.concatenate([self._paper_batch(patches[i:i + batch]) for i in range(0, len(patches), batch)])
            return out * (self.norm['max'] - self.norm['min']) + self.norm['min']
        out = []
        with self.torch.no_grad():
            for i in range(0, len(patches), batch):
                x = self.torch.stack([self.tensor(p) for p in patches[i:i + batch]]).to(self.device)
                out.extend(self.net(x).cpu().numpy().ravel().tolist())
        return np.array(out) * (self.norm['max'] - self.norm['min']) + self.norm['min']


def surface_map(grid, layout):
    lab = np.full(grid.shape, 'outside', dtype=object)
    gx, gy = grid.centres()
    lo_n = min(min(p[0] for p in s['polygon_ne_m']) for s in layout['strips'])
    hi_n = max(max(p[0] for p in s['polygon_ne_m']) for s in layout['strips'])
    lo_e = min(min(p[1] for p in s['polygon_ne_m']) for s in layout['strips'])
    hi_e = max(max(p[1] for p in s['polygon_ne_m']) for s in layout['strips'])
    # Field layouts (scripts/make_field_spec.py: round blobs, no smooth strip): the bare ground between blobs IS the
    # smooth surface (build_test_track fills 'smooth' with nothing), so it is labelled 'smooth', not 'gap'.
    field = not any(s['surface'] == 'smooth' for s in layout['strips'])
    lab[(gy >= lo_n) & (gy <= hi_n) & (gx >= lo_e) & (gx <= hi_e)] = 'smooth' if field else 'gap'
    for s in layout['strips']:
        poly = s['polygon_ne_m']; n = [p[0] for p in poly]; e = [p[1] for p in poly]
        if len(poly) == 4:   # axis-aligned strip rectangle: bounding box, as before
            lab[(gy >= min(n)) & (gy <= max(n)) & (gx >= min(e)) & (gx <= max(e))] = s['surface']
        else:                # blob polygon: point-in-polygon
            lab[_inside_polygon(gy, gx, poly)] = s['surface']
    return lab


def _inside_polygon(gy, gx, poly):
    """Even-odd ray test of grid points (gy = N, gx = E) against polygon [[n, e], ...]."""
    inside = np.zeros(np.shape(gy), dtype=bool)
    for (n1, e1), (n2, e2) in zip(poly, poly[1:] + poly[:1]):
        crosses = (n1 > gy) != (n2 > gy)
        with np.errstate(divide='ignore', invalid='ignore'):
            e_at = e1 + (gy - n1) * (e2 - e1) / (n2 - n1)
        inside ^= crosses & (gx < e_at)
    return inside


def truth_medians(dataset_dir, metric):
    d = Path(dataset_dir); data = json.loads((d/'dataset/dataset.json').read_text())
    lab = json.loads((d/'surface_labels.json').read_text()); m = lab.get('labels', lab)
    groups = {}
    for s in data['samples']:
        v = m.get(s['patch_id']); v = v.get('surface') if isinstance(v, dict) else v
        if v: groups.setdefault(v, []).append(s[metric])
    return {k: {'n': len(v), 'median': statistics.median(v), 'mean': statistics.fmean(v)} for k, v in groups.items()}


def run(a):
    frames = load_frames(a.frames)
    robot = frames[0]['robot_xy']
    if any(np.hypot(*(np.subtract(f['robot_xy'], robot))) > 0.05 for f in frames):
        raise ValueError('robot moved between frames; clearance mask needs per-frame handling')
    # map bounds = union of frame footprints
    fp = np.vstack([ground_footprint(f['H'], *f['size']) for f in frames])
    x0, y0 = np.floor(fp.min(0)); x1, y1 = np.ceil(fp.max(0))
    grid = Grid(x0, y0, x1, y1, a.cell)
    # patch centres on a regular stride; keep those inside >= 1 frame and clear of the robot
    cx = np.arange(x0 + a.patch_m / 2, x1 - a.patch_m / 2 + 1e-9, a.stride)
    cy = np.arange(y0 + a.patch_m / 2, y1 - a.patch_m / 2 + 1e-9, a.stride)
    jobs, skipped_robot = [], 0
    for y in cy:
        for x in cx:
            if math.hypot(x - robot[0], y - robot[1]) < a.clearance:
                skipped_robot += 1; continue
            for fi, f in enumerate(frames):
                if patch_inside(f['H'], *f['size'], (x, y), a.patch_m):
                    for hn, yaw in HEADINGS.items():
                        jobs.append((float(x), float(y), fi, hn, aligned_patch(f['image'], f['H'], (x, y, yaw), a.patch_m, a.patch_pixels)))
    pred = Predictor(a.model, a.checkpoint, a.device)
    values = pred([j[4] for j in jobs])
    # per centre: mean over frames and headings
    per = {}
    for (x, y, fi, hn, _), v in zip(jobs, values):
        per.setdefault((x, y), []).append({'frame': frames[fi]['name'], 'heading': hn, 'pred': float(v)})
    centres = list(per); cvals = [statistics.fmean(r['pred'] for r in per[c]) for c in centres]
    mean, count = fuse_footprints(grid, centres, cvals, a.patch_m)
    out = Path(a.out)/a.model; out.mkdir(parents=True, exist_ok=False)
    if a.save_patches:
        (out/'patch_examples').mkdir()
        for k, (x, y, fi, hn, im) in enumerate(jobs[::max(1, len(jobs)//40)]):
            im.save(out/'patch_examples'/f'{k:03d}_E{x:.0f}_N{y:.0f}_{hn}.png')
    lab = surface_map(grid, json.loads(Path(a.layout).read_text()))
    np.savez_compressed(out/'costmap.npz', mean=mean, count=count, surface=lab.astype(str),
                        grid=np.array([grid.x0, grid.y0, grid.cell, grid.rows, grid.cols]))
    # orientation check: north vs south predictions at the same centre and frame
    pairs = {}
    for (x, y, fi, hn, _), v in zip(jobs, values):
        pairs.setdefault((x, y, fi), {})[hn] = float(v)
    ns = np.array([[p['north'], p['south']] for p in pairs.values() if len(p) == 2])
    (out/'patches.json').write_text(json.dumps({
        'model': a.model, 'checkpoint': str(a.checkpoint), 'checkpoint_sha256': sha256(a.checkpoint),
        'train_config': {k: pred.cfg.get(k) for k in ('metric', 'dataset_sha256', 'seed', 'pixels', 'normalization', 'git_commit')},
        'frames': [{'name': f['name'], 'path': f['path'], 'sha256': f['sha256'], **f['meta']} for f in frames],
        'robot_xy_en': robot, 'clearance_m': a.clearance, 'patch_m': a.patch_m, 'patch_pixels': a.patch_pixels,
        'stride_m': a.stride, 'cell_m': a.cell, 'n_centres': len(centres), 'n_patches': len(jobs),
        'skipped_near_robot': skipped_robot,
        'north_vs_south': {'n': len(ns), 'mean_abs_diff': float(np.mean(np.abs(ns[:, 0] - ns[:, 1]))),
                           'corr': float(np.corrcoef(ns.T)[0, 1])},
        'centres': [{'x_e': c[0], 'y_n': c[1], 'mean': v, 'views': per[c]} for c, v in zip(centres, cvals)]}, indent=1))
    # map scores against the measured labels
    truth = truth_medians(a.truth_dataset, pred.cfg['metric'])
    scores = {'metric': pred.cfg['metric'], 'truth_source': str(a.truth_dataset), 'truth': truth, 'regions': {}}
    for region in sorted(set(lab.ravel())):
        m = (lab == region) & np.isfinite(mean)
        if m.any():
            scores['regions'][region] = {'cells': int(m.sum()), 'pred_mean': float(mean[m].mean()),
                                         'pred_p10': float(np.percentile(mean[m], 10)), 'pred_p90': float(np.percentile(mean[m], 90)),
                                         'measured_median': truth.get(region, {}).get('median')}
    strips = [s for s in ('smooth', 'fine_gravel', 'coarse_rock') if s in scores['regions']]
    err = np.concatenate([mean[(lab == s) & np.isfinite(mean)] - truth[s]['median'] for s in strips])
    scores['strip_cells_rmse_vs_measured_median'] = float(np.sqrt(np.mean(err ** 2)))
    const = pred.norm['constant']
    cerr = np.concatenate([np.full(int(((lab == s) & np.isfinite(mean)).sum()), const) - truth[s]['median'] for s in strips])
    scores['constant_rmse_vs_measured_median'] = float(np.sqrt(np.mean(cerr ** 2)))
    scores['strip_order_correct'] = bool(scores['regions']['smooth']['pred_mean'] < scores['regions']['fine_gravel']['pred_mean']
                                         < scores['regions']['coarse_rock']['pred_mean'])
    (out/'map_scores.json').write_text(json.dumps(scores, indent=1))
    # plans: straight vs Dijkstra for several distance weights
    start, goal = grid.cell_of(a.start), grid.cell_of(a.goal)
    truth_map = np.full(grid.shape, np.nan)
    for s in strips: truth_map[lab == s] = truth[s]['median']
    plans = {'start_xy_en': a.start, 'goal_xy_en': a.goal, 'cost': f'predicted {pred.cfg["metric"]} (Dijkstra edge = length * (w + mean cell cost))',
             'note': "measured truth exists only on the three strips; 'outside' and 'gap' were never driven", 'paths': {}}
    candidates = {'straight': straight_path(start, goal)}
    for w in a.distance_weights:
        candidates[f'dijkstra_w{w:g}'] = dijkstra(mean, start, goal, grid.cell, w)[0]
    for name, path in candidates.items():
        if any(not np.isfinite(mean[p]) for p in path):
            plans['paths'][name] = {'error': 'crosses unmapped cells'}; continue
        rec = {'predicted': path_profile(path, mean, grid.cell), 'length_by_region_m': path_label_fractions(path, lab, grid.cell),
               'xy_en': [grid.xy_of(p) for p in path]}
        on_strips = {k: v for k, v in rec['length_by_region_m'].items() if k in strips}
        rec['measured_integral_on_strips'] = float(sum(v * truth[k]['median'] for k, v in on_strips.items()))
        plans['paths'][name] = rec
    (out/'plans.json').write_text(json.dumps(plans, indent=1))
    print(json.dumps({'model': a.model, 'centres': len(centres), 'patches': len(jobs),
                      'regions': {k: round(v['pred_mean'], 3) for k, v in scores['regions'].items()},
                      'map_rmse': round(scores['strip_cells_rmse_vs_measured_median'], 3),
                      'constant_rmse': round(scores['constant_rmse_vs_measured_median'], 3),
                      'order_ok': scores['strip_order_correct'],
                      'north_vs_south': json.loads((out/'patches.json').read_text())['north_vs_south'],
                      'paths': {k: (round(v['predicted']['length_m'], 1), {r: round(l, 1) for r, l in v['length_by_region_m'].items()},
                                    round(v['measured_integral_on_strips'], 2)) for k, v in plans['paths'].items() if 'error' not in v}}, indent=1))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--model', required=True, choices=['resnet18', 'dinov2', 'dinov3'])
    p.add_argument('--checkpoint', required=True, type=Path)
    p.add_argument('--frames', required=True, nargs='+', type=Path)
    p.add_argument('--layout', required=True, type=Path)
    p.add_argument('--truth-dataset', required=True, type=Path, help='dataset dir with dataset/dataset.json and surface_labels.json')
    p.add_argument('--out', required=True, type=Path)
    p.add_argument('--patch-m', type=float, default=5.0); p.add_argument('--patch-pixels', type=int, default=64)
    p.add_argument('--stride', type=float, default=1.0, help='patch-centre spacing (m)')
    p.add_argument('--cell', type=float, default=0.25, help='map cell size (m)')
    p.add_argument('--clearance', type=float, default=5.0, help='skip patch centres this close to the robot (m)')
    p.add_argument('--start', type=float, nargs=2, default=[8., 9.], metavar=('E', 'N'))
    p.add_argument('--goal', type=float, nargs=2, default=[8., 49.], metavar=('E', 'N'))
    p.add_argument('--distance-weights', type=float, nargs='+', default=[0.02, 0.1, 0.5, 2.0])
    p.add_argument('--device', default='cuda'); p.add_argument('--save-patches', action='store_true')
    run(p.parse_args())


if __name__ == '__main__':
    main()
