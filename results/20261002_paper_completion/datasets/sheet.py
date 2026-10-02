"""Contact sheet + dark-blob scan of any datasets/<name> (no imports needed); W2 check tool.
usage: python3 sheet.py NAME OUTDIR [--views] [--metric Mz]
Writes OUTDIR/sheet_<name>.jpg (sorted by run, t; label under each tile) and darkscan_<name>.json
(dark-blob fraction per patch = share of pixels darker than median - 6 MAD; the Husky is a large dark box)."""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
REPO = Path('/home/holetown/resource_aware_exploration')
name, out = sys.argv[1], Path(sys.argv[2]); views = '--views' in sys.argv
metric = sys.argv[sys.argv.index('--metric') + 1] if '--metric' in sys.argv else 'Mz'
d = json.loads((REPO / 'datasets' / name / 'dataset/dataset.json').read_text())
S = sorted(d['samples'], key=lambda s: (s['run_id'], s['t']))
items = [(s, v['image']) for s in S for v in s['views']] if views else [(s, s['image']) for s in S]
def dark(img):
    g = np.asarray(img.convert('L'), dtype=float); med = np.median(g); mad = np.median(np.abs(g - med)) + 1e-6
    return float(np.mean(g < med - 6 * mad)), float(np.mean(g < 40))
t, cols, lab = 48, 40, 11
rows = -(-len(items) // cols)
sheet = Image.new('RGB', (cols * t, rows * (t + lab)), 'white'); dr = ImageDraw.Draw(sheet)
scan = []
for i, (s, im) in enumerate(items):
    img = Image.open(REPO / 'datasets' / name / 'dataset' / im).convert('RGB')
    f6, f40 = dark(img); scan.append({'patch_id': s['patch_id'], 'image': im, 'dark_6mad': f6, 'very_dark_lt40': f40})
    r, c = divmod(i, cols); sheet.paste(img.resize((t, t)), (c * t, r * (t + lab)))
    lv = s.get(metric); dr.text((c * t + 1, r * (t + lab) + t), f"{s['run_id'][-2:]} {lv:.2f}" if lv is not None else f"{s['run_id'][-2:]} -", fill='black')
out.mkdir(parents=True, exist_ok=True)
sheet.save(out / f'sheet_{name}{"_views" if views else ""}.jpg', quality=70)
v = np.array([x['very_dark_lt40'] for x in scan])
top = sorted(scan, key=lambda x: -x['very_dark_lt40'])[:30]
(out / f'darkscan_{name}{"_views" if views else ""}.json').write_text(json.dumps({'n': len(scan), 'n_very_dark_gt_5pct': int((v > 0.05).sum()),
    'top30': top}, indent=1))
print(name, 'tiles', len(scan), 'patches with >5% pixels darker than 40:', int((v > 0.05).sum()), 'max', float(v.max()))
