"""H6 (per-seed spread) and H3/H4 (training histories) from the existing E3 blur runs. Read-only."""
import json, sys, glob
from pathlib import Path
import numpy as np
E3 = Path('/home/holetown/resource_aware_exploration/results/20261002_paper_completion/e3_blur')
out = {}
for ds in ['regionA_p15', 'regionA_p15_tiltreg']:
    print(f'=== {ds}')
    print('d  | per-seed RMSE (s0 s1 s2) | sd | mean best_ep | n best_ep>=90 | final trainMSE | min trainMSE | best val | val@100 | val slope last20 (per 10 ep)')
    out[ds] = {}
    for d in range(11):
        wd = E3 / ds / f'd{d:02d}'
        s = json.loads((wd / 'summary.json').read_text())
        ps = [x['rmse'] for x in s['models']['resnet18']['per_seed']]
        bes, ftr, mtr, bv, v100, slope, gap = [], [], [], [], [], [], []
        for m in sorted(wd.glob('fold_*/resnet18_s*_ev/metrics.json')):
            j = json.loads(m.read_text()); h = j['history']
            tr = np.array([e['train_mse_norm'] for e in h]); va = np.array([e['val_rmse_norm'] for e in h])
            bes.append(j['best_epoch']); ftr.append(tr[-1]); mtr.append(tr.min()); bv.append(va.min()); v100.append(va[-1])
            x = np.arange(len(va))[-20:]; slope.append(np.polyfit(x, va[-20:], 1)[0] * 10)
            gap.append(va.min() ** 2 - tr[j['best_epoch'] - 1])
        r = dict(per_seed=ps, sd=float(np.std(ps, ddof=1)), best_ep=float(np.mean(bes)), n_late=int(np.sum(np.array(bes) >= 90)),
                 n_runs=len(bes), final_train_mse=float(np.mean(ftr)), best_val=float(np.mean(bv)), val_last=float(np.mean(v100)),
                 slope=float(np.mean(slope)), val_mse_minus_train_mse_at_best=float(np.mean(gap)))
        out[ds][d] = r
        print(f'{d:2d} | {" ".join(f"{p:.4f}" for p in ps)} | {r["sd"]:.4f} | {r["best_ep"]:.1f} | {r["n_late"]}/{len(bes)} | '
              f'{r["final_train_mse"]:.5f} | {np.mean(mtr):.5f} | {r["best_val"]:.4f} | {r["val_last"]:.4f} | {r["slope"]:+.5f} | gap {r["val_mse_minus_train_mse_at_best"]:.4f}')
Path(sys.argv[1]).write_text(json.dumps(out, indent=1))
