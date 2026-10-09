#!/usr/bin/env python3
"""ResNet18 as used in this project (scripts/paper_protocol_cv.py + ml/traversability/baseline.py::model), drawn layer
by layer. Shapes and parameter counts are measured from the model itself (printed below), not typed in by hand.
Input example: a real 64x64 drone patch (coarse rock) from datasets/20261003_gimbal_pair_drone_ACD.
Output: resnet18/resnet18_layers.png
Run: .venv-terrain/bin/python results/20261005_week08_presentation/make_resnet18_diagram.py"""
import json
import statistics
import sys
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
import torch  # noqa: E402
from matplotlib.patches import FancyArrowPatch, Rectangle  # noqa: E402
from PIL import Image  # noqa: E402

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO))
from ml.traversability.baseline import model  # noqa: E402

OUT = REPO / 'results/20261005_week08_presentation/resnet18'; OUT.mkdir(exist_ok=True)
NAVY, GOLD, BODY, HEAD = '#0e1e35', '#c5a344', '#c9cbe8', '#f1e3b8'

# ---- measure the real network (ImageNet ResNet18 + 512-256-64-1 sigmoid head) at the 256 px input used in training
net = model(None).eval()
npar = lambda m: sum(p.numel() for p in m.parameters())
x = torch.zeros(1, 3, 256, 256); shapes = {}
with torch.no_grad():
    for name in ('conv1', 'bn1', 'relu', 'maxpool', 'layer1', 'layer2', 'layer3', 'layer4', 'avgpool'):
        x = getattr(net, name)(x); shapes[name] = tuple(x.shape[1:])
print(shapes, 'total', npar(net), 'head', npar(net.fc))

# ---- input example: a coarse-rock drone patch close to the surface median Mz
D = REPO / 'datasets/20261003_gimbal_pair_drone_ACD'
rows = json.load(open(D / 'dataset/dataset.json'))['samples']
lab = json.load(open(D / 'surface_labels.json'))['labels']
rock = [r for r in rows if lab.get(r['patch_id'], {}).get('surface') == 'coarse_rock']
med = statistics.median(r['Mz'] for r in rock)
ex = min(rock, key=lambda r: abs(r['Mz'] - med))
patch = Image.open(D / 'dataset' / ex['image']).convert('RGB')

fig = plt.figure(figsize=(18, 6.6)); ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 180); ax.set_ylim(0, 66); ax.axis('off')


def block(x, w, h, colour, title, sub, y0=38, depth=1.6):
    """Box with a small 3-D offset; height ~ spatial size, width ~ channels."""
    yb = y0 - h / 2
    ax.add_patch(Rectangle((x + depth, yb + depth), w, h, fc=colour, ec=NAVY, lw=1.2, alpha=0.55))
    ax.add_patch(Rectangle((x, yb), w, h, fc=colour, ec=NAVY, lw=1.6))
    ax.text(x + w / 2, y0 + h / 2 + depth + 1.6, title, ha='center', va='bottom', fontsize=11.5, weight='bold', color=NAVY)
    ax.text(x + w / 2, yb - 1.4, sub, ha='center', va='top', fontsize=10, color='#333333', linespacing=1.35)
    return x + w + depth


def arrow(x0, x1, y=38):
    ax.add_patch(FancyArrowPatch((x0 + 0.4, y), (x1 - 0.4, y), arrowstyle='-|>', mutation_scale=16, lw=1.8, color=NAVY))


# input patch (as stored, 64x64 px = 1.5 m) and the 256 px tensor
ax.imshow(patch, extent=(0.5, 12.5, 32, 44)); ax.add_patch(Rectangle((0.5, 32), 12, 12, fill=False, ec=NAVY, lw=1.6))
ax.text(6.5, 46, 'Drone patch', ha='center', fontsize=11.5, weight='bold', color=NAVY)
ax.text(6.5, 30.6, '1.5 m × 1.5 m\n64 × 64 px\n(coarse rock)', ha='center', va='top', fontsize=10)
arrow(13.2, 20.5)
ax.text(16.8, 40, 'resize\n256 px\n+ ImageNet\nnormalise', ha='center', va='bottom', fontsize=8.2, color='#444444')

H = lambda s: 4 + 18 * (s / 128) ** 0.6          # box height from spatial size
G = 6.2                                          # gap between boxes (arrow length)
xe = 21
stages = [('conv1', 4.0, BODY, 'conv1', '7×7, stride 2\n{} × {} × {}'),
          ('maxpool', 4.0, BODY, 'max pool', '3×3, stride 2\n{} × {} × {}')]
stages += [(f'layer{k}', 4.5 + k, BODY, f'block {k}', '2 residual\nunits, 3×3\n{} × {} × {}') for k in (1, 2, 3, 4)]
for i, (nm, w, col, t, sub) in enumerate(stages):
    c, h_, w_ = shapes[nm]
    xe = block(xe if i == 0 else xe + G, w, H(h_), col, t, sub.format(c, h_, w_)); arrow(xe, xe + G)
xe = block(xe + G, 3.0, 22, BODY, 'avg pool', f'global\n{shapes["avgpool"][0]}\nnumbers'); backbone_end = xe; arrow(xe, xe + G)
for k, (t, s_) in enumerate((('FC 256', '512→256\nReLU'), ('FC 64', '256→64\nReLU'), ('FC 1', '64→1\nsigmoid'))):
    xe = block(xe + G, 3.0, 22 - 6 * k, HEAD, t, s_); arrow(xe, xe + G)
head_end = xe
ax.add_patch(Rectangle((xe + G, 33), 17, 10, fc='white', ec=GOLD, lw=2.2))
ax.text(xe + G + 8.5, 38, 'predicted Mz', ha='center', va='center', fontsize=13, weight='bold', color=NAVY)
ax.text(xe + G + 8.5, 31.3, f'0 to 1, scaled back to\nlabel units (train min/max)\nthis patch measured: {ex["Mz"]:.2f}',
        ha='center', va='top', fontsize=9.5)

# brackets: backbone vs head
ax.annotate('', xy=(20, 60), xytext=(backbone_end, 60), arrowprops=dict(arrowstyle='-', lw=1.5, color=NAVY))
ax.text((20 + backbone_end) / 2, 61.3, f'ResNet18 backbone: ImageNet start, fully fine tuned ({(npar(net) - npar(net.fc)) / 1e6:.1f} M weights)', ha='center', fontsize=12, weight='bold', color=NAVY)
ax.annotate('', xy=(backbone_end + 1.5, 60), xytext=(head_end, 60), arrowprops=dict(arrowstyle='-', lw=1.5, color=GOLD))
ax.text((backbone_end + 1.5 + head_end) / 2, 61.3, f'Head ({npar(net.fc) / 1e3:.0f} k)', ha='center', fontsize=12, weight='bold', color='#8a6d1d')

# training loop strip
ax.add_patch(Rectangle((2, 2), 176, 12.5, fc='#f4f4f4', ec='#bbbbbb', lw=1))
ax.text(4, 11.2, 'Training (our runs):', fontsize=11.5, weight='bold', color=NAVY)
ax.text(4, 6.2, 'label = robot IMU (Mz or Mω), min max scaled with training data only   →   loss = MSE(prediction, label)   →   '
        'backprop updates ALL layers\nAdam, lr 5e-5, batch 256, 100 epochs, best validation checkpoint, 3 seeds, one network per label; '
        'a random view of the patch each step', fontsize=10, va='center', linespacing=1.5)
fig.savefig(OUT / 'resnet18_layers.png', dpi=170, facecolor='white')
print('wrote', OUT / 'resnet18_layers.png', 'example patch', ex['patch_id'], ex['Mz'])
