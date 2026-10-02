"""Epoch-count pilot (VALIDATION ONLY): fold k0 of the 5-fold split, ResNet18 paper protocol, 200 epochs, seed 0.
Test predictions of the pilot are discarded unread; only the validation curve is written."""
import json, sys, time
from pathlib import Path
import numpy as np, torch
ROOT = Path('/home/holetown/resource_aware_exploration'); sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT/'scripts'))
import paper_protocol_cv as ppc
out = Path(__file__).parent
res = {}
for view in ('drone', 'front'):
  for metric in ('Mz', 'Momega'):
    ds = ROOT/f'datasets/20261001_bev_pair_{view}_transfer/dataset/dataset.json'
    a = ppc.build_parser().parse_args([str(ds), '--out', '/dev/null', '--metric', metric, '--epochs', '200'])
    torch.backends.cudnn.deterministic = True
    s, _ = ppc.load_samples([ds], metric)
    f = ppc.make_kfold(s, 'patch_id', 5, 0, 0.1)[0]
    st = ppc.ImageStore(); 
    for x in s: x['_ci'] = st.add(x['_image'], x['_sha']); x['_vi'] = []
    imgs = st.stack('cuda'); bk = {x['patch_id']: x for x in s}
    rows = {sp: [bk[k] for k in f[f'{sp}_keys']] for sp in ('train','val','test')}
    y = np.array([x[metric] for x in rows['train']]); lo, hi = y.min(), y.max()
    ln = {sp: (np.array([x[metric] for x in rows[sp]]) - lo)/(hi-lo) for sp in rows}
    fr = {sp: [(x['_ci'], []) for x in rows[sp]] for sp in rows}
    t0 = time.time()
    _, hist, be, bv = ppc.train_one('resnet18', fr, ln, imgs, None, a, 0, torch.device('cuda'), None)
    const_val = float(np.sqrt(np.mean((ln['val'] - ln['train'].mean())**2)))
    res[f'{view}_{metric}'] = {'best_epoch': be, 'best_val_rmse_norm': bv, 'const_val_rmse_norm': const_val,
        'wall_s': time.time()-t0, 'val_curve': [round(h['val_rmse_norm'],4) for h in hist]}
    print(view, metric, 'best epoch', be, 'val', round(bv,4), 'const', round(const_val,4), 'wall', round(time.time()-t0), flush=True)
(out/'pilot_val_curves.json').write_text(json.dumps(res, indent=1))
