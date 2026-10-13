#!/usr/bin/env python3
"""Front-camera (D435 BEV) dataset for ONE session without drone video (PROTOCOL.md Addendum H / H1). REAL data.

1. patches = motion-stretch labels (kind == 'motion'; named passes duplicate them) minus driving artefacts
   (verify_label_windows.py flag_stop / flag_accel / flag_cmd, Addendum B rule i);
2. front views cut with cut_front_camera_patches.py and the given mount calibration (views 1–10 m stored);
3. dataset.json (schema 1, domain real): canonical image = nearest view ≤ --max-dist, views = all views ≤ --max-dist;
   samples with no view ≤ --max-dist are listed in `rejected`. site_id = run_id = <session>_<run>_<10 m stretch>
   (bootstrap clusters); `session` and `terrain` (one surface for the session) are added.
Usage: build_front_session_dataset.py --session s1 --surface asphalt --labels CSV --readings CSV --tables DIR --media DIR
       --calib JSON --out DIR [--max-dist 5]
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
import subprocess
import sys
from pathlib import Path

if __package__:
    from .label_times import image_center_time
else:
    try:
        from label_times import image_center_time
    except ModuleNotFoundError:
        from scripts.field.label_times import image_center_time

HERE = Path(__file__).resolve().parent
LABELS = ('Mz', 'Mz_1_15', 'Momega', 'E_batt_J', 'E_batt_drive_J', 'E_motor_J', 'T_s', 'v_wheel', 'v_ref', 'dV_wheel',
          'roll_max_deg', 'pitch_max_deg', 'pitch_mean_deg', 'dheading_deg')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for k in ('session', 'surface', 'labels', 'readings', 'tables', 'media', 'calib'):
        ap.add_argument('--' + k, required=True)
    ap.add_argument('--out', required=True, type=Path); ap.add_argument('--max-dist', type=float, default=5.0)
    add_overwrite_argument(ap); a = ap.parse_args(); guard_outputs([a.out], overwrite=a.overwrite); a.out.mkdir(parents=True, exist_ok=True)
    R = {r['patch_id']: r for r in csv.DictReader(open(a.readings))}
    L = []; rej = {}
    for r in csv.DictReader(open(a.labels)):
        pid = f"{r['session']}_{r['run']}_{int(r['unit']):05d}"
        if r['kind'] != 'motion':
            continue
        q = R[pid]; why = [k[5:] for k in ('flag_stop', 'flag_accel', 'flag_cmd') if q[k] == '1']
        if why:
            rej[pid] = 'driving: ' + '+'.join(why); continue
        L.append((pid, r))
    stub = a.out / 'stub_dataset.json'
    json.dump(dict(samples=[dict(patch_id=p) for p, _ in L]), open(stub, 'w'))
    subprocess.run([sys.executable, str(HERE / 'cut_front_camera_patches.py'), '--dataset', str(stub), '--labels', a.labels,
                    '--tables', a.tables, '--media', a.media, '--calib', a.calib, '--out', str(a.out), '--frame-step', '1',
                    '--max-views', '6'] + (['--overwrite'] if a.overwrite else []), check=True)
    FV = json.load(open(a.out / 'front_views.json'))['views']; S = []
    for pid, r in L:
        vs = sorted([v for v in FV.get(pid, []) if v['distance_m'] <= a.max_dist], key=lambda v: v['distance_m'])
        if not vs:
            rej[pid] = f'no front view <= {a.max_dist} m'; continue
        views = [dict(image=v['image'], distance_m=v['distance_m'], frame=v['frame'],
                      patch_sha256=hashlib.sha256((a.out / v['image']).read_bytes()).hexdigest(),
                      source_image_sha256=hashlib.sha256(f"d435:{a.session}:{v['frame']}".encode()).hexdigest()) for v in vs]
        blk = f"{a.session}_{r['run']}_{int(float(r['s0_m']) // 10):03d}"
        s = dict(domain='real', session=a.session, site_id=blk, run_id=blk, split='train', platform='Jackal_j100_0751', terrain=a.surface,
                 stretch=r['run'], patch_id=pid, image=views[0]['image'], patch_sha256=views[0]['patch_sha256'],
                 source_image_sha256=views[0]['source_image_sha256'], camera_distance_m=views[0]['distance_m'], views=views,
                 xy_yaw=[float(r['x']), float(r['y']), float(r['yaw'])], t=image_center_time(r),
                 patch_size_m=1.5, label_band_hz=[1.0, 20.0], flag_turning=int(r['flag_turning']), view_source='ugv_front_d435_bev')
        for k in LABELS:
            if r.get(k, '') != '':
                s[k] = float(r[k])
        S.append(s)
    out = dict(schema_version=1, status='generated', domain='real', samples=S, rejected=rej,
               config=dict(patch_size_m=1.5, max_view_dist_m=a.max_dist, session=a.session, surface=a.surface, calib=a.calib),
               split_counts=dict(train=len(S), val=0, test=0),
               adaptations=[f'front-camera only, session {a.session} ({a.surface}); motion-stretch patches; Addendum H/H1'])
    (a.out / 'dataset.json').write_text(json.dumps(out, indent=1)); stub.unlink()
    print(json.dumps(dict(session=a.session, samples=len(S), rejected=len(rej), clusters=len({s['run_id'] for s in S}))))


if __name__ == '__main__':
    main()
