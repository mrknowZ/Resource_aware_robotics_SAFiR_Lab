#!/usr/bin/env python3
"""Assemble a REAL drone-patch dataset (dataset.json, schema 1, domain "real") from cut_drone_patches.py views and
build_trajectory_labels.py labels, in the format the trainers and scripts/loro_cv.py read.

Groups for cross-validation (`run_id` = `site_id`): square spatial blocks of --block-m in the odometry frame.
 - A patch whose square (half-diagonal 0.75·√2 m for 1.5 m) crosses a block edge is dropped: a buffer, so no
   physical ground is shared between blocks.
 - A video frame may only feed one block (validate_splits: source image cannot cross splits): each frame goes to
   the block with the most views from it; views from it in other blocks are dropped.
 - Loops that revisit a place land in the same block, so held-out ground was never seen in training.
`source_image_sha256` = SHA-256 of "<video sha256>:<frame number>" (identity of the source frame).
Optional --surfaces JSON maps run (stretch) → list of [t_start, t_end, surface] on the robot clock (eyeballed from the
drone video; used only for reporting and the surface-oracle baseline, never as model input).

Usage: build_drone_patch_dataset.py --views DIR/views.json --labels CSV --telemetry CSV --video-sha256 HEX --out DIR
       [--block-m 15] [--surfaces JSON]
"""
import argparse
import csv
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

LABELS = ('Mz', 'Mz_1_15', 'Momega', 'E_batt_J', 'E_batt_drive_J', 'E_motor_J', 'T_s', 'v_wheel', 'v_ref',
          'dV_wheel', 'roll_max_deg', 'pitch_max_deg', 'pitch_mean_deg', 'dheading_deg')


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--views', required=True); ap.add_argument('--labels', required=True)
    ap.add_argument('--video-sha256', required=True); ap.add_argument('--out', required=True, type=Path)
    ap.add_argument('--block-m', type=float, default=15.0); ap.add_argument('--surfaces', default=None)
    ap.add_argument('--drop-turning', action='store_true')
    ap.add_argument('--telemetry', required=True, help='drone_telemetry.csv: frames with gimbal pitch > --max-gimbal-pitch are not downward')
    ap.add_argument('--max-gimbal-pitch', type=float, default=-60.0)
    ap.add_argument('--exclude-views', default=None, help="JSON with 'excluded': [{'image': ...}] (e.g. a person in view)")
    a = ap.parse_args()
    V = json.load(open(a.views)); patch_m = float(V['settings']['patch_m'])
    lab = {f"{r['session']}_{r['run']}_{int(r['unit']):05d}": r for r in csv.DictReader(open(a.labels))}
    surf = json.load(open(a.surfaces)) if a.surfaces else {}
    excl = {x['image'] for x in json.load(open(a.exclude_views))['excluded']} if a.exclude_views else set()
    half_diag = patch_m / 2 * np.sqrt(2)
    gp = np.genfromtxt(a.telemetry, delimiter=',', names=True)['gimbal_pitch_deg']
    down = lambda f: gp[int(f)] <= a.max_gimbal_pitch      # level camera at take-off/landing: detections there are false
    rejected = Counter(); cand = []
    for p in V['patches']:
        if p['status'] != 'ok':
            rejected[p['status']] += 1; continue
        L = lab[p['patch_id']]
        if not down(p['anchor_frame']):
            rejected['anchor_not_downward'] += 1; continue
        if a.drop_turning and int(L['flag_turning']):
            rejected['turning'] += 1; continue
        x, y = float(L['x']), float(L['y'])
        bx, by = np.floor(x / a.block_m), np.floor(y / a.block_m)
        fx, fy = x / a.block_m - bx, y / a.block_m - by
        m = half_diag / a.block_m
        if min(fx, 1 - fx, fy, 1 - fy) < m:
            rejected['block_edge_buffer'] += 1; continue
        views = [v for v in p['views'] if 'image' in v and down(v['view_frame'])]
        if not views:
            rejected['no_downward_view'] += 1; continue
        n0 = len(views); views = [v for v in views if v['image'] not in excl]
        rejected['views_excluded_listed'] += n0 - len(views)
        if not views:
            rejected['all_views_excluded'] += 1; continue
        cand.append(dict(p=p, L=L, block=f'B{int(bx):+03d}{int(by):+03d}', views=views))
    # frame → block ownership
    use = defaultdict(Counter)
    for c in cand:
        for v in c['views']:
            use[v['view_frame']][c['block']] += 1
    owner = {f: cnt.most_common(1)[0][0] for f, cnt in use.items()}
    samples = []; dropped_views = 0
    for c in cand:
        views = [v for v in c['views'] if owner[v['view_frame']] == c['block']]
        dropped_views += len(c['views']) - len(views)
        if not views:
            rejected['frames_owned_by_other_block'] += 1; continue
        views.sort(key=lambda v: (not v.get('best', False), v['lead_s'] < 0, v['centre_offset_px']))
        for k, v in enumerate(views):
            v['best'] = k == 0
            v['source_image_sha256'] = hashlib.sha256(f"{a.video_sha256}:{v['view_frame']}".encode()).hexdigest()
            v['patch_sha256'] = sha(a.out / v['image'])
        b = views[0]; L = c['L']; p = c['p']
        t = (float(L['t_start']) + float(L['t_end'])) / 2
        surface = ''
        for t0, t1, name in surf.get(L['run'], []):
            if t0 <= t <= t1:
                surface = name
        s = dict(domain='real', site_id=c['block'], run_id=c['block'], split='train', platform='Jackal_j100_0751',
                 terrain=surface or 'unannotated', stretch=L['run'], patch_id=p['patch_id'], image=b['image'],
                 source_image_sha256=b['source_image_sha256'], patch_sha256=b['patch_sha256'], t=t,
                 image_time_mapped=t - b['lead_s'], image_lead_s=b['lead_s'], xy_yaw=[float(L['x']), float(L['y']), float(L['yaw'])],
                 patch_size_m=patch_m, image_context_m=patch_m, robot_clearance_m=b['robot_dist_m'],
                 check_err_m=b['check_err_m'], gsd_mm=b['gsd_mm'], speed_m_s=float(L['v_wheel']),
                 label_band_hz=[1.0, 20.0], label_window_s=float(L['T_s']), flag_turning=int(L['flag_turning']),
                 flag_slow=int(L['flag_slow']), anchor_frame=p['anchor_frame'], fit_rms_m=p['fit_rms_m'],
                 views=[{k: v[k] for k in ('image', 'view_frame', 'lead_s', 'robot_dist_m', 'check_err_m', 'centre_offset_px',
                                          'gsd_mm', 'inliers', 'source_image_sha256', 'patch_sha256', 'best')} for v in views])
        for k in LABELS:
            if L.get(k, '') != '':
                s[k] = float(L[k])
        samples.append(s)
    blocks = Counter(s['run_id'] for s in samples)
    out = dict(schema_version=1, status='generated', domain='real',
               config=dict(schema_version=1, patch_size_m=patch_m, spacing_m=0.3, image_pixels=int(V['settings']['pixels']),
                           label_band_hz=[1.0, 20.0], min_robot_clearance_m=V['settings']['clearance'],
                           block_m=a.block_m, multi_view=True, drop_turning=a.drop_turning,
                           runs=[dict(run_id=b, site_id=b, domain='real', platform='Jackal_j100_0751') for b in sorted(blocks)]),
               inputs_sha256={a.views: sha(a.views), a.labels: sha(a.labels), 'video': a.video_sha256} |
                             ({a.surfaces: sha(a.surfaces)} if a.surfaces else {}) |
                             ({a.exclude_views: sha(a.exclude_views)} if a.exclude_views else {}),
               samples=samples, rejected=dict(rejected), dropped_views_frame_ownership=dropped_views,
               split_counts=dict(train=len(samples), val=0, test=0),
               adaptations=['real Jackal j100_0751 session 3 (2026-10-07), DJI Mini 5 Pro video; blocks = spatial holdout',
                            'labels: build_trajectory_labels.py per 1.5 m patch over the traversal window (not a fixed 2 s window)'],
               units=dict(Mz='log1p acceleration band power 1-20 Hz (50 Hz IMU)', Momega='rad/s',
                          E_batt_drive_J='J, battery V*I minus idle power, measured', E_motor_J='J, V_batt*(I_L+I_R), measured'),
               blocks=dict(blocks))
    (a.out / 'dataset.json').write_text(json.dumps(out, indent=1))
    print(json.dumps(dict(samples=len(samples), blocks=len(blocks), per_block=dict(sorted(blocks.items())),
                          rejected=dict(rejected), dropped_views=dropped_views), indent=1))


if __name__ == '__main__':
    main()
