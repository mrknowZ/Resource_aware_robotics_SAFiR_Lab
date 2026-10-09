#!/usr/bin/env python3
"""UGV image / patch / feature samples and the method flow-chart pieces for the Week-8 deck.
Simulation and real images are kept apart (ugv_samples/sim, ugv_samples/real). Sources:
  sim  : capture experiments/20261003_172851_pgD_run02_capture (gimballed drone, Location D), dataset pairs
         datasets/20261003_gimbal_pair_{drone,front}_ACD (same patch seen from drone and from the robot's camera)
  real : Jackal session 1 (asphalt) / session 2 (grass) front-camera frames, labels from
         results/20261004_jackal_s1_s2_labels/*_patch_1p5m.csv
  features: DINOv3 PCA maps made by scripts/dinov3_demo/run_pipeline.sh (folders dino_*)
Run: .venv-terrain/bin/python results/20261005_week08_presentation/make_ugv_samples.py"""
import csv
import json
import statistics
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

R = Path('results/20261005_week08_presentation/ugv_samples'); SIM, REAL = R / 'sim', R / 'real'
FLOW = R / 'flow'; FLOW.mkdir(parents=True, exist_ok=True)
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 11})
SURF = [('coarse_rock', 'Coarse rock'), ('fine_gravel', 'Fine gravel'), ('smooth', 'Smooth ground')]


def save(fig, path):
    fig.savefig(path, dpi=150, bbox_inches='tight', facecolor='white'); plt.close(fig); print('wrote', path)


# ---------- simulation: same patch from the drone and from the UGV camera ----------
def pairs():
    dd = json.load(open('datasets/20261003_gimbal_pair_drone_ACD/dataset/dataset.json'))['samples']
    fd = {s['patch_id']: s for s in json.load(open('datasets/20261003_gimbal_pair_front_ACD/dataset/dataset.json'))['samples']}
    lab = json.load(open('datasets/20261003_gimbal_pair_drone_ACD/surface_labels.json')); lab = lab.get('labels', lab)
    surf = lambda pid: (lab.get(pid) or {}).get('surface') if isinstance(lab.get(pid), dict) else lab.get(pid)
    out = {}
    for key, _ in SURF:
        S = sorted([s for s in dd if surf(s['patch_id']) == key and s['patch_id'] in fd], key=lambda s: s['Mz'])
        med = statistics.median(s['Mz'] for s in S)
        out[key] = (sorted(S, key=lambda s: abs(s['Mz'] - med))[:3], med, len(S))
    return out

P = pairs()
fig, axs = plt.subplots(3, 6, figsize=(12, 6.4))
for r, (key, name) in enumerate(SURF):
    S, med, n = P[key]
    for c, s in enumerate(S):
        for k, (root, view) in enumerate((('20261003_gimbal_pair_drone_ACD', 'UAV'), ('20261003_gimbal_pair_front_ACD', 'UGV'))):
            ax = axs[r, c * 2 + k]
            ax.imshow(Image.open(f'datasets/{root}/dataset/{s["image"]}'))   # same patch_id → same file name in both datasets
            ax.set_xticks([]); ax.set_yticks([])
            if r == 0: ax.set_title(f'{view} view', fontsize=10)
            if k == 0: ax.set_ylabel(f'{name}\nMz {s["Mz"]:.2f}' if c == 0 else f'Mz {s["Mz"]:.2f}', fontsize=10)
fig.suptitle('Simulation: the same 1.5 m patch from the drone (UAV) and from the robot camera (UGV), with its vibration label', fontsize=12)
save(fig, SIM / 'sim_patch_pairs_uav_vs_ugv.png')

# ---------- UGV camera → DINOv3 features (sim and real kept separate) ----------
def feature_fig(rows, title, path):
    fig, axs = plt.subplots(len(rows), 2, figsize=(10, 3.2 * len(rows)))
    axs = axs if len(rows) > 1 else [axs]
    for (img, dino, name), (a, b) in zip(rows, axs):
        a.imshow(Image.open(img)); a.set_title(name, fontsize=11)
        b.imshow(Image.open(dino / 'dinov3_pca.png').resize(Image.open(img).size, Image.NEAREST)); b.set_title('DINOv3 features (PCA colours)', fontsize=11)
        for ax in (a, b): ax.set_xticks([]); ax.set_yticks([])
    fig.suptitle(title, fontsize=12); save(fig, path)

feature_fig([(SIM / 'sim_front_camera_rock.png', SIM / 'dino_front_rock', 'Simulation: UGV front camera'),
             (SIM / 'sim_drone_view.png', SIM / 'dino_drone', 'Simulation: UAV view')],
            'Simulation: DINOv3 feature extraction (same colour = similar terrain)', SIM / 'sim_ugv_features.png')
feature_fig([(REAL / 'real_front_camera_grass.jpg', REAL / 'dino_front_grass', 'Real grass: UGV camera'),
             (REAL / 'real_front_camera_asphalt.jpg', REAL / 'dino_front_asphalt', 'Real asphalt: UGV camera')],
            'Real Jackal: feature extraction from the robot camera', REAL / 'real_ugv_features.png')

# ---------- real: ground crops from the front camera, with the patch labels ----------
def real_crops():
    out = []
    for sess, surf, media in (('s1_asphalt', 'Asphalt', None), ('s2_grass', 'Grass', 'datasets/field/20261004_jackal_outdoor_s2/media/color_jpg')):
        rows = [r for r in csv.DictReader(open(f'results/20261004_jackal_s1_s2_labels/{sess}_patch_1p5m.csv')) if r['kind'] == 'pass' and int(r['frame_best']) >= 0]
        out.append((surf, rows, media))
    return out

fig, axs = plt.subplots(2, 4, figsize=(12, 5.2))
import cv2  # noqa: E402
cap = cv2.VideoCapture('datasets/field/20260926_jackal_outdoor_s1/clean_v1/media/d435_color.mp4'); cap_n = [0]


def s1_frame(f):
    # random seeking fails past ~36 k frames in this MP4; sequential grab reaches all 82 036 (frames requested in order)
    while cap_n[0] < f:
        cap.grab(); cap_n[0] += 1
    ok, bgr = cap.read(); cap_n[0] += 1
    assert ok, f
    return Image.fromarray(bgr[:, :, ::-1])

for r, (surf, rows, media) in enumerate(real_crops()):
    pick = [rows[int(len(rows) * q)] for q in (0.15, 0.4, 0.65, 0.9)]
    for c, row in enumerate(pick):
        f = int(row['frame_best'])
        if media:
            im = Image.open(f'{media}/{f:06d}.jpg')
        else:   # session 1: frame from the clean_v1 MP4 (82 036 frames = rows of d435_color_frames.csv.gz)
            im = s1_frame(f)
        w, h = im.size
        axs[r, c].imshow(im.crop((int(0.25 * w), int(0.62 * h), int(0.75 * w), h)))   # lower half-width strip = ground just ahead (approximate: camera not calibrated)
        axs[r, c].set_xticks([]); axs[r, c].set_yticks([])
        axs[r, c].set_title(f'{surf} · Mz {float(row["Mz"]):.2f}', fontsize=10)
fig.suptitle('Real Jackal: ground just ahead in the UGV camera (lower image crop) and the vibration label of that pass', fontsize=12)
save(fig, REAL / 'real_ugv_ground_patches.png')

# ---------- flow-chart pieces (simulation) ----------
d = Image.open(SIM / 'sim_drone_view.png').convert('RGB'); W_ = d.size[0]
px_m = W_ / 23.09                      # 20 m altitude, 60° FOV → 23.1 m across
dr = ImageDraw.Draw(d)
cx, cy = int(0.50 * W_), int(0.60 * W_)   # just ahead of the robot; boxes are an illustration of the 1.5 m grid, not exact patch positions
for k in range(5):
    y0 = cy - int((k + 1) * 1.5 * px_m)
    dr.rectangle([cx - int(0.75 * px_m), y0, cx + int(0.75 * px_m), y0 + int(1.5 * px_m)], outline=(255, 255, 0), width=6)
d.resize((700, 700)).save(FLOW / '1_drone_view_patches.png'); print('wrote flow 1')

fig, axs = plt.subplots(3, 1, figsize=(2.6, 7.2))
for ax, (key, name) in zip(axs, SURF):
    s = P[key][0][0]; ax.imshow(Image.open(f'datasets/20261003_gimbal_pair_drone_ACD/dataset/{s["image"]}')); ax.set_xticks([]); ax.set_yticks([])
    ax.set_title(name, fontsize=12)
save(fig, FLOW / '2_patches.png')

fig, ax = plt.subplots(figsize=(3.4, 5.4))
vals = [P[k][1] for k, _ in SURF]; cols = ['#b03a2e', '#d4ac0d', '#2e7d5b']
ax.bar(['Rock', 'Gravel', 'Smooth'], vals, color=cols)
ax.tick_params(labelsize=13)
for i, v in enumerate(vals): ax.text(i, v + 0.03, f'{v:.2f}', ha='center', fontsize=15, fontweight='bold')
ax.set_ylabel('vibration Mz (median)', fontsize=13); ax.set_title('Robot feels\neach patch', fontsize=14)
for sp in ('top', 'right'): ax.spines[sp].set_visible(False)
save(fig, FLOW / '3_labels.png')

cm = Image.open('results/20260930_costmap_heldout/costmaps_heldout.png')
w, h = cm.size
cm.crop((int(0.236 * w), int(0.13 * h), int(0.455 * w), h)).save(FLOW / '4_traversability_costmap.png'); print('wrote flow 4')
