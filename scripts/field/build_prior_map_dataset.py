#!/usr/bin/env python3
"""Prior-map dataset v5: s3 drone-mosaic patches + robot labels from all three sessions. REAL data.

Images: datasets/20261011_prior_map_patches (cut_mosaic_patches.py; all from the 7 Oct s3 drone flight).
Labels: s3 = results/20261008_jackal_s3_drone_patches/labels_smooth05; s1/s2 = results/20261011_independent_sites/labels
(same builder, same smoothing). Cleaning:
  - driving artefacts (verify_label_windows flag_stop / flag_accel / flag_cmd) removed, all sessions;
  - s3: only patches in the eye-verified v4 dataset (people screen, robot check, blur, surface review; terrain from v4);
  - s1 = asphalt, s2 = grass (one surface per session; s1 has ~5 % paving, data audit).
Clusters (site_id = run_id): <session>_<stretch>_<10 m block>. Fields: session (s1/s2/s3), recording, terrain, labels.
Usage: build_prior_map_dataset.py --out datasets/20261011_prior_map_v5
"""

if __package__:
    from .output_safety import guard_outputs, add_overwrite_argument, consume_overwrite_flag
else:
    try:
        from output_safety import guard_outputs, add_overwrite_argument, consume_overwrite_flag
    except ModuleNotFoundError:  # importlib file-based loading from repository tests
        from scripts.field.output_safety import guard_outputs, add_overwrite_argument, consume_overwrite_flag
import argparse
import shutil
import csv
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
IMG = ROOT / 'datasets/20261011_prior_map_patches'
LAB = {'s1': ROOT / 'results/20261011_independent_sites/labels/s1_patch_1p5m.csv',
       's2': ROOT / 'results/20261011_independent_sites/labels/s2_patch_1p5m.csv',
       's3r1': ROOT / 'results/20261008_jackal_s3_drone_patches/labels_smooth05/s3r1_patch_1p5m.csv',
       's3r2': ROOT / 'results/20261008_jackal_s3_drone_patches/labels_smooth05/s3r2_patch_1p5m.csv'}
RD = {'s1': ROOT / 'results/20261011_independent_sites/labels/readings_s1.csv',
      's2': ROOT / 'results/20261011_independent_sites/labels/readings_s2.csv',
      's3r1': ROOT / 'results/20261009_s3_verification/readings_s3r1.csv',
      's3r2': ROOT / 'results/20261009_s3_verification/readings_s3r2.csv'}
LABELS = ('Mz', 'Mz_1_15', 'Momega', 'E_batt_J', 'E_batt_drive_J', 'E_motor_J', 'T_s', 'v_wheel', 'v_ref', 'dV_wheel',
          'roll_max_deg', 'pitch_max_deg', 'pitch_mean_deg', 'dheading_deg')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--out', required=True, type=Path); add_overwrite_argument(ap); a = ap.parse_args(); guard_outputs([a.out], overwrite=a.overwrite); a.out.mkdir(parents=True, exist_ok=True)
    P = json.load(open(IMG / 'mosaic_patches.json'))['patches']
    v4 = {s['patch_id']: s['terrain'] for s in json.load(open(ROOT / 'datasets/20261010_jackal_s3_drone_v4/dataset.json'))['samples']}
    S, rej = [], {}
    for rec, f in LAB.items():
        R = {r['patch_id']: r for r in csv.DictReader(open(RD[rec]))}
        for r in csv.DictReader(open(f)):
            if r['kind'] not in ('motion', 'pass') or (rec in ('s1', 's2') and r['kind'] != 'motion'):
                continue
            pid = f"{r['session']}_{r['run']}_{int(r['unit']):05d}"
            q = R.get(pid)
            if q and any(q[k] == '1' for k in ('flag_stop', 'flag_accel', 'flag_cmd')):
                rej[pid] = 'driving artefact'; continue
            if pid not in P:
                rej[pid] = 'no prior-map patch (outside mosaic or not registered)'; continue
            if rec.startswith('s3'):
                if pid not in v4:
                    rej[pid] = 's3 patch not in eye-verified v4'; continue
                terr = v4[pid]
            else:
                terr = 'asphalt' if rec == 's1' else 'grass'
            ses = rec[:2]; blk = f"{rec}_{r['run']}_{int(float(r['s0_m']) // 10):03d}"
            img = P[pid]['image']; (a.out / 'patches').mkdir(exist_ok=True); shutil.copy2(IMG / img, a.out / img)   # inside the dataset dir
            sha = hashlib.sha256((a.out / img).read_bytes()).hexdigest()
            s = dict(domain='real', session=ses, recording=rec, site_id=blk, run_id=blk, split='train', platform='Jackal_j100_0751',
                     terrain=terr, patch_id=pid, image=img, patch_sha256=sha, source_image_sha256=sha,
                     image_source=P[pid]['source'], registration=P[pid]['registration'], drive_date={'s1': '2026-09-26', 's2': '2026-10-04'}.get(ses, '2026-10-07'),
                     xy_yaw=P[pid]['pose'], patch_size_m=1.5, label_band_hz=[1.0, 20.0], flag_turning=int(r['flag_turning']))
            for k in LABELS:
                if r.get(k, '') != '':
                    s[k] = float(r[k])
            S.append(s)
    cnt = {}
    for s in S:
        cnt.setdefault(s['recording'], {}).setdefault(s['terrain'], 0); cnt[s['recording']][s['terrain']] += 1
    out = dict(schema_version=1, status='generated', domain='real', samples=S, rejected=rej, counts=cnt,
               config=dict(images=str(IMG), note='prior map: all images from the s3 drone flight (7 Oct); s1/s2 poses LiDAR-registered (~±1 m)'),
               split_counts=dict(train=len(S), val=0, test=0))
    (a.out / 'dataset.json').write_text(json.dumps(out, indent=1))
    folds = [dict(name='s3_to_s1s2', field='session', test=['s1', 's2'], train=['s3'])]
    (a.out / 'folds_cross_day.json').write_text(json.dumps(folds, indent=1))
    print(json.dumps(cnt, indent=1), len(S), 'samples;', len(rej), 'rejected')


if __name__ == '__main__':
    main()
