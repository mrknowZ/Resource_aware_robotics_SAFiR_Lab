#!/usr/bin/env bash
# Obstacle-aware drive plans on the held-out track cost maps of all three models (seed 0), same settings as
# results/20260930_costmap_drive_test/plan_dinov2_s0 (DINOv2 re-run reproduces it: planned 42.18 m).
# Global planner = Dijkstra on the 0.25 m cost map, cost = length * (0.1 + predicted Mz); obstacles from the drone
# survey depth (inflated 1.5 m), fence zone and unmapped cells blocked.
set -euo pipefail
cd "$(dirname "$0")/../../.."
FR=$(python3 -c "import json;print(' '.join(json.load(open('results/20260930_costmap_drive_test/plan_dinov2_s0/drive_plan.json'))['frames']))")
for m in resnet18 dinov2 dinov3; do
  .venv-terrain/bin/python scripts/plan_drive_paths.py --costmap-dir results/20260930_costmap_heldout/seed0/$m \
    --frames $FR --out results/20261005_week08_presentation/plans/${m}_s0 --start 9 11.5 --goal 9 45
done
.venv-terrain/bin/python - <<'PY'
from PIL import Image, ImageDraw, ImageFont
P = 'results/20261005_week08_presentation/plans'
ims = [Image.open(f'{P}/{m}_s0/drive_plan.png').convert('RGB') for m in ('resnet18', 'dinov2', 'dinov3')]
w, h = ims[0].size
out = Image.new('RGB', (3 * w + 40, h + 60), 'white')
f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 30)
d = ImageDraw.Draw(out)
for i, (im, name) in enumerate(zip(ims, ('ResNet18', 'DINOv2', 'DINOv3'))):
    out.paste(im, (i * (w + 20), 60))
    tw = d.textlength(name, font=f); d.text((i * (w + 20) + (w - tw) / 2, 12), name, fill='black', font=f)
out.save(f'{P}/plans_3models_obstacles.png'); print('wrote', f'{P}/plans_3models_obstacles.png')
PY
