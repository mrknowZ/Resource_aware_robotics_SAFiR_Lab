#!/usr/bin/env python3
"""Contact sheet and robot-in-patch check for a positive-control dataset (workstream E).

Reads ``datasets/<name>/dataset/dataset.json`` and ``surface_labels.json`` (from
``scripts/positive_control_pipeline.py``). Writes, into ``--out``:

  contact_<name>.jpg     every patch, one block per surface, run id + Mz under each
  robot_check_<name>.json  per-sample geometric robot clearance (robot position at the
                         source image's time vs the 5 m patch square) and a dark-blob
                         statistic, with the flagged samples listed

The geometric check re-derives, independently of the dataset builder, whether the
Husky could lie inside the patch in the frame the patch was cut from: robot position
at ``image_time_mapped`` interpolated from the run's imported ``poses.csv``; the
patch is the 5 m square centred on ``xy_yaw`` and rotated by its yaw; the Husky is
approximated by a 0.99 x 0.67 m box (Clearpath Husky footprint) -> flagged if any
part of it can be within the patch (distance from patch centre < half-diagonal +
robot half-diagonal). The dark-blob statistic is informational only (rocks cast
dark shadows, so it is not specific to the robot).

Plots use matplotlib: run with ``.venv-terrain/bin/python``.
"""

if __package__:
    from .field.output_safety import guard_outputs, add_overwrite_argument
else:
    try:
        from field.output_safety import guard_outputs, add_overwrite_argument
    except ModuleNotFoundError:  # file-based test imports from the repository root
        from scripts.field.output_safety import guard_outputs, add_overwrite_argument
import argparse
import csv
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

REPO = Path(__file__).resolve().parent.parent
ORDER = ['smooth', 'fine_gravel', 'coarse_rock', 'boundary', 'none']
HUSKY_HALF_DIAG = 0.5 * float(np.hypot(0.99, 0.67))


def load_poses(ds_dir, run):
    rows = list(csv.DictReader(open(ds_dir / 'imports' / run / 'poses.csv')))
    return np.array([[float(r['t']), float(r['x']), float(r['y'])] for r in rows])


def dark_blob_fraction(img):
    g = np.asarray(img.convert('L'), dtype=float)
    med = np.median(g)
    mad = np.median(np.abs(g - med)) + 1e-6
    return float(np.mean(g < med - 6 * mad))


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('name', help='datasets/<name>')
    ap.add_argument('--out', type=Path, required=True)
    ap.add_argument('--cols', type=int, default=20)
    ap.add_argument('--tile', type=int, default=64)
    add_overwrite_argument(ap)
    a = ap.parse_args()
    guard_outputs([a.out], overwrite=a.overwrite)

    ds_dir = REPO / 'datasets' / a.name
    data = json.loads((ds_dir / 'dataset' / 'dataset.json').read_text())
    labels = json.loads((ds_dir / 'surface_labels.json').read_text())['labels']
    samples = sorted(data['samples'], key=lambda s: (s['run_id'], s['t']))
    a.out.mkdir(parents=True, exist_ok=True)

    poses = {}
    checks, flagged = [], []
    for s in samples:
        run = s['run_id']
        if run not in poses:
            poses[run] = load_poses(ds_dir, run)
        p = poses[run]
        rx = float(np.interp(s['image_time_mapped'], p[:, 0], p[:, 1]))
        ry = float(np.interp(s['image_time_mapped'], p[:, 0], p[:, 2]))
        dist = float(np.hypot(rx - s['xy_yaw'][0], ry - s['xy_yaw'][1]))
        limit = s['patch_size_m'] / np.sqrt(2) + HUSKY_HALF_DIAG
        img = Image.open(ds_dir / 'dataset' / s['image'])
        rec = {'patch_id': s['patch_id'], 'run_id': run, 'surface': labels[s['patch_id']]['surface'],
               'robot_to_patch_centre_m': dist, 'recorded_robot_clearance_m': s['robot_clearance_m'],
               'can_overlap_patch': bool(dist < limit), 'dark_fraction': dark_blob_fraction(img)}
        checks.append(rec)
        if rec['can_overlap_patch']:
            flagged.append(rec['patch_id'])
    d = np.array([c['robot_to_patch_centre_m'] for c in checks])
    rc = {'dataset': a.name, 'n': len(checks), 'overlap_limit_m': float(s['patch_size_m'] / np.sqrt(2) + HUSKY_HALF_DIAG),
          'robot_to_patch_centre_m_min': float(d.min()), 'robot_to_patch_centre_m_median': float(np.median(d)),
          'n_can_overlap_patch': len(flagged), 'flagged': flagged,
          'max_abs_diff_vs_recorded_clearance_m': float(max(abs(c['robot_to_patch_centre_m'] - c['recorded_robot_clearance_m']) for c in checks)),
          'samples': checks}
    (a.out / f'robot_check_{a.name}.json').write_text(json.dumps(rc, indent=2))
    print(f'robot check: n={len(checks)} min robot-to-patch-centre {d.min():.2f} m '
          f'(overlap limit {rc["overlap_limit_m"]:.2f} m); flagged {len(flagged)}; '
          f'max |re-derived - recorded clearance| {rc["max_abs_diff_vs_recorded_clearance_m"]:.3f} m')

    # Contact sheet.
    t, cols, lab_h, head_h = a.tile, a.cols, 12, 18
    blocks = []
    for surf in ORDER:
        group = [s for s in samples if labels[s['patch_id']]['surface'] == surf]
        if group:
            blocks.append((surf, group))
    rows_total = sum(-(-len(g) // cols) for _, g in blocks)
    W = cols * t
    H = rows_total * (t + lab_h) + len(blocks) * head_h
    sheet = Image.new('RGB', (W, H), 'white')
    dr = ImageDraw.Draw(sheet)
    y = 0
    for surf, group in blocks:
        mz = np.array([s['Mz'] for s in group])
        dr.text((4, y + 3), f'{surf}: n={len(group)}  Mz mean {mz.mean():.3f}', fill='black')
        y += head_h
        for i, s in enumerate(group):
            r, c = divmod(i, cols)
            x0, y0 = c * t, y + r * (t + lab_h)
            sheet.paste(Image.open(ds_dir / 'dataset' / s['image']).convert('RGB').resize((t, t)), (x0, y0))
            dr.text((x0 + 1, y0 + t), f"{s['run_id'][-2:]} {s['Mz']:.2f}", fill='black')
        y += -(-len(group) // cols) * (t + lab_h)
    out = a.out / f'contact_{a.name}.jpg'
    sheet.save(out, quality=75)
    print(f'wrote {out} ({out.stat().st_size / 1024:.0f} KB), {a.out / f"robot_check_{a.name}.json"}')


if __name__ == '__main__':
    raise SystemExit(main())
