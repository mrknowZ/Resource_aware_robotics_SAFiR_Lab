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

Several videos: give --views/--labels/--telemetry/--video-sha256 once per video, in the same order.

Usage: build_drone_patch_dataset.py --views DIR/views.json --labels CSV --telemetry CSV --video-sha256 HEX --out DIR
       [--block-m 15] [--surfaces JSON]
"""

if __package__:
    from .output_safety import guard_outputs, add_overwrite_argument, consume_overwrite_flag
else:
    try:
        from output_safety import guard_outputs, add_overwrite_argument, consume_overwrite_flag
    except ModuleNotFoundError:  # importlib file-based loading from repository tests
        from scripts.field.output_safety import guard_outputs, add_overwrite_argument, consume_overwrite_flag
import argparse
import csv
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

if __package__:
    from .label_times import image_center_time
else:
    try:
        from label_times import image_center_time
    except ModuleNotFoundError:
        from scripts.field.label_times import image_center_time

LABELS = ('Mz', 'Mz_1_15', 'Momega', 'E_batt_J', 'E_batt_drive_J', 'E_motor_J', 'T_s', 'v_wheel', 'v_ref',
          'dV_wheel', 'roll_max_deg', 'pitch_max_deg', 'pitch_mean_deg', 'dheading_deg')


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--views', required=True, nargs='+'); ap.add_argument('--labels', required=True, nargs='+')
    ap.add_argument('--video-sha256', required=True, nargs='+'); ap.add_argument('--out', required=True, type=Path)
    ap.add_argument('--block-m', type=float, default=15.0); ap.add_argument('--surfaces', default=None)
    ap.add_argument('--drop-turning', action='store_true')
    ap.add_argument('--telemetry', required=True, nargs='+', help='drone_telemetry.csv: frames with gimbal pitch > --max-gimbal-pitch are not downward')
    ap.add_argument('--max-gimbal-pitch', type=float, default=-60.0)
    ap.add_argument('--exclude-views', default=None, help="JSON with 'excluded': [{'image': ...}] (e.g. a person in view)")
    ap.add_argument('--exclude-patches', default=None, help='JSON {patch_id: reason} from verification (never relabelled)')
    ap.add_argument('--surface-override', default=None, help='JSON {patch_id: surface} (visual review: boundary patches -> transition)')
    ap.add_argument('--sharpest', action='store_true', help='canonical image = sharpest kept view; views below '
                    '--blur-ratio x the median sharpness of their surface are dropped as blurred')
    ap.add_argument('--blur-ratio', type=float, default=0.4)
    add_overwrite_argument(ap); a = ap.parse_args(); guard_outputs([a.out / 'dataset.json'], overwrite=a.overwrite)
    if not len(a.views) == len(a.labels) == len(a.telemetry) == len(a.video_sha256):
        raise SystemExit('--views, --labels, --telemetry and --video-sha256 need one entry per video')
    surf = json.load(open(a.surfaces)) if a.surfaces else {}
    excl = {x['image'] for x in json.load(open(a.exclude_views))['excluded']} if a.exclude_views else set()
    xpatch = json.load(open(a.exclude_patches)) if a.exclude_patches else {}
    sover = json.load(open(a.surface_override)) if a.surface_override else {}
    rejected = Counter(); cand = []; patch_m = None
    for vi, (vpath, lpath, tpath, vsha) in enumerate(zip(a.views, a.labels, a.telemetry, a.video_sha256)):
        V = json.load(open(vpath)); pm = float(V['settings']['patch_m'])
        if patch_m not in (None, pm):
            raise SystemExit('videos cut with different patch sizes')
        patch_m = pm; pixels = int(V['settings']['pixels']); clearance = V['settings']['clearance']
        lab = {f"{r['session']}_{r['run']}_{int(r['unit']):05d}": r for r in csv.DictReader(open(lpath))}
        half_diag = patch_m / 2 * np.sqrt(2)
        gp = np.genfromtxt(tpath, delimiter=',', names=True)['gimbal_pitch_deg']
        down = lambda f, gp=gp: gp[int(f)] <= a.max_gimbal_pitch   # level camera at take-off/landing: false detections
        for p in V['patches']:
            if p['status'] != 'ok':
                rejected[p['status']] += 1; continue
            L = lab[p['patch_id']]
            if p['patch_id'] in xpatch:
                rejected['verification: ' + xpatch[p['patch_id']].split(':')[0]] += 1; continue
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
            views = [dict(v, video=vi) for v in p['views'] if 'image' in v and down(v['view_frame'])]
            if not views:
                rejected['no_downward_view'] += 1; continue
            n0 = len(views); views = [v for v in views if v['image'] not in excl]
            rejected['views_excluded_listed'] += n0 - len(views)
            if not views:
                rejected['all_views_excluded'] += 1; continue
            # blocks are per recording: each bag has its own odometry frame, so R1 and R2 blocks never merge
            cand.append(dict(p=p, L=L, block=f"{L['session']}_B{int(bx):+03d}{int(by):+03d}", views=views, vsha=vsha))
    if a.sharpest:                                   # sharpness of every candidate view (Laplacian variance)
        import cv2
        for c in cand:
            for v in c['views']:
                g = cv2.cvtColor(cv2.imread(str(a.out / v['image'])), cv2.COLOR_BGR2GRAY).astype(float)
                v['sharpness'] = float(cv2.Laplacian(g, cv2.CV_64F).var())

    def surface_of(c):
        if c['p']['patch_id'] in sover:
            return sover[c['p']['patch_id']]
        t = image_center_time(c['L']); name = ''
        for t0, t1, nm in surf.get(c['L']['run'], []):
            if t0 <= t <= t1:
                name = nm
        return name or 'unannotated'
    if a.sharpest:
        med = defaultdict(list)
        for c in cand:
            med[surface_of(c)] += [v['sharpness'] for v in c['views']]
        med = {k: float(np.median(v)) for k, v in med.items()}
        keep = []
        for c in cand:
            n0 = len(c['views']); c['views'] = [v for v in c['views'] if v['sharpness'] >= a.blur_ratio * med[surface_of(c)]]
            rejected['views_blurred'] += n0 - len(c['views'])
            if c['views']:
                keep.append(c)
            else:
                rejected['all_views_blurred'] += 1
        cand = keep
    # frame → block ownership
    use = defaultdict(Counter)
    for c in cand:
        for v in c['views']:
            use[(v['video'], v['view_frame'])][c['block']] += 1
    owner = {f: cnt.most_common(1)[0][0] for f, cnt in use.items()}
    samples = []; dropped_views = 0
    for c in cand:
        views = [v for v in c['views'] if owner[(v['video'], v['view_frame'])] == c['block']]
        dropped_views += len(c['views']) - len(views)
        if not views:
            rejected['frames_owned_by_other_block'] += 1; continue
        if a.sharpest:
            views.sort(key=lambda v: -v['sharpness'])
        else:
            views.sort(key=lambda v: (not v.get('best', False), v['lead_s'] < 0, v['centre_offset_px']))
        for k, v in enumerate(views):
            v['best'] = k == 0
            v['source_image_sha256'] = hashlib.sha256(f"{c['vsha']}:{v['view_frame']}".encode()).hexdigest()
            v['patch_sha256'] = sha(a.out / v['image'])
        b = views[0]; L = c['L']; p = c['p']; vid = b['video']
        t = image_center_time(L)
        surface = surface_of(c)
        s = dict(domain='real', site_id=c['block'], run_id=c['block'], split='train', platform='Jackal_j100_0751',
                 terrain=surface, stretch=L['run'], patch_id=p['patch_id'], image=b['image'],
                 source_image_sha256=b['source_image_sha256'], patch_sha256=b['patch_sha256'], t=t,
                 image_time_mapped=t - b['lead_s'], image_lead_s=b['lead_s'], xy_yaw=[float(L['x']), float(L['y']), float(L['yaw'])],
                 patch_size_m=patch_m, image_context_m=patch_m, robot_clearance_m=b['robot_dist_m'],
                 check_err_m=b['check_err_m'], gsd_mm=b['gsd_mm'], speed_m_s=float(L['v_wheel']),
                 label_band_hz=[1.0, 20.0], label_window_s=float(L['T_s']), flag_turning=int(L['flag_turning']),
                 flag_slow=int(L['flag_slow']), anchor_frame=p['anchor_frame'], fit_rms_m=p['fit_rms_m'],
                 video_sha256=c['vsha'],
                 views=[{k: v[k] for k in ('image', 'view_frame', 'lead_s', 'robot_dist_m', 'check_err_m', 'centre_offset_px',
                                          'gsd_mm', 'inliers', 'source_image_sha256', 'patch_sha256', 'best', 'video') if k in v} | ({'sharpness': round(v['sharpness'], 1)} if 'sharpness' in v else {}) for v in views])
        for k in LABELS:
            if L.get(k, '') != '':
                s[k] = float(L[k])
        samples.append(s)
    blocks = Counter(s['run_id'] for s in samples)
    out = dict(schema_version=1, status='generated', domain='real',
               config=dict(schema_version=1, patch_size_m=patch_m, spacing_m=0.3, image_pixels=pixels,
                           label_band_hz=[1.0, 20.0], min_robot_clearance_m=clearance,
                           block_m=a.block_m, multi_view=True, drop_turning=a.drop_turning,
                           runs=[dict(run_id=b, site_id=b, domain='real', platform='Jackal_j100_0751') for b in sorted(blocks)]),
               inputs_sha256={**{f: sha(f) for f in a.views + a.labels + a.telemetry}, 'videos': a.video_sha256} |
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
