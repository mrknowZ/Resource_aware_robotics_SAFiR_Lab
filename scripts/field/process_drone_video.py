#!/usr/bin/env python3
"""Process a drone NADIR video of a marked lane (field session 3) into robot-clock true speed, slip and aerial
patches. Offline; no ROS, no GPU, never talks to a robot. Library: drone_lane.py. Protocol:
results/20261006_field_session3_prep/SESSION3_PROTOCOL.md.

Steps (each writes a NEW folder or file, create-only; nothing is overwritten):
  track    video -> per-frame marker detection, homography image->lane (+ reprojection / leave-one-out error),
           robot plate position (parallax-corrected) in the lane frame            -> OUT/frames.csv, OUT/meta.json
  sync     sync events (phone UTC shot / logged times) + drone track vs wheel odometry speed step
           -> clock video->robot (offset, rate, residuals, xcorr peak)            -> clock.json
  speed    frames + clock + cmd_vel + odom -> v_true, dV = v_ref - v_true, slip per sample, per 1.5 m patch
           (every 0.3 m) and per 2.5 m segment                                     -> OUT/*.csv
  patches  clean still (no robot) + layout + track -> 1.5 m aerial patches along the driven path (same sampler
           as the simulation: ml/aerial_features/pipeline.py aligned_patch)      -> OUT/patches/*.png, index.csv
  srt      DJI-style .SRT telemetry -> CSV (altitude / wall-clock check; UNTESTED on real files)

--domain is mandatory: 'real' for field footage, 'fixture' for scripts/field/drone_fixture.py output. The domain
is copied into every output and a mismatch between steps is refused.

STATUS: tested only on labelled synthetic fixtures (scripts/field/tests/test_drone_lane.py). No real drone video
exists yet; thresholds and the SRT parser need checking on the first real clip.
"""
import argparse
import hashlib
import json
import math
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parents[1]))
import drone_lane as dl  # noqa: E402

FRAME_KEYS = ['frame', 't_video', 'n_det', 'n_inliers', 'status', 'rms_px', 'rms_m', 'loo_rms_m', 'reg_ok',
              'robot_u', 'robot_v', 'x_apparent', 'y_apparent', 'x', 'y'] + [f'h{i}' for i in range(9)]


def now():
    return datetime.now(timezone.utc).isoformat()


def sha256(path, limit=None):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def new_dir(p):
    p = Path(p)
    p.mkdir(parents=True, exist_ok=False)  # refuse an existing folder: never overwrite evidence
    return p


def read_meta_domain(folder):
    m = json.loads((Path(folder) / 'meta.json').read_text())
    return m['domain'], m


def check_domain(expected, got, what):
    if expected != got:
        raise SystemExit(f'domain mismatch: --domain {expected} but {what} is {got}')


# ------------------------------------------------------------------------------------------------ track
def cmd_track(a):
    out = new_dir(a.out)
    ids, lay = dl.load_layout(a.layout)
    key = ids.index('KEY') if 'KEY' in ids else None
    rows = []; prev = None; size = None; H_last = None
    for i, t, bgr in dl.iter_video(a.video, stride=a.stride, max_frames=a.max_frames):
        size = (bgr.shape[1], bgr.shape[0])
        blobs = dl.detect_blobs(bgr, min_area_px=a.marker_area[0], max_area_px=a.marker_area[1])
        det = np.array([[b['u'], b['v']] for b in blobs]).reshape(-1, 2)
        reg = dl.register_frame(det, lay, px_per_m=a.px_per_m, key_index=key, H_prior=H_last)
        r = dict(frame=i, t_video=round(t, 6), n_det=len(det), n_inliers=reg['n_inliers'], status=reg['status'],
                 rms_px=reg['rms_px'], rms_m=reg['rms_m'], loo_rms_m=reg['loo_rms_m'])
        ok = reg['status'] in ('ok', 'ok_prior') and reg['rms_m'] is not None and reg['rms_m'] <= a.max_rms_m
        r['reg_ok'] = int(ok)
        if ok:
            H_last = reg['H']
        rb = dl.detect_robot(bgr, min_area_px=a.robot_area[0], max_area_px=a.robot_area[1], predicted_px=prev,
                             max_jump_px=a.max_jump_px if prev is not None else None)
        r.update(robot_u=None, robot_v=None, x_apparent=None, y_apparent=None, x=None, y=None)
        if rb is not None:
            prev = (rb['u'], rb['v']); r['robot_u'] = round(rb['u'], 3); r['robot_v'] = round(rb['v'], 3)
            if ok:
                app = dl.apply_h(reg['H'], [[rb['u'], rb['v']]])[0]
                cor = dl.parallax_correct(app, reg['H'], size, a.altitude_m, a.plate_height_m)
                r.update(x_apparent=round(app[0], 5), y_apparent=round(app[1], 5), x=round(cor[0], 5),
                         y=round(cor[1], 5))
        H = reg['H'] if reg['H'] is not None else np.full((3, 3), np.nan)
        r.update({f'h{k}': float(v) for k, v in enumerate(np.ravel(H))})
        rows.append(r)
    if not rows:
        raise SystemExit('no frames decoded')
    dl.write_csv(out / 'frames.csv', rows)
    okr = [r for r in rows if r['reg_ok']]
    tracked = [r for r in rows if r['x'] is not None]
    meta = dict(domain=a.domain, created_utc=now(), step='track', video=str(a.video),
                video_sha256=sha256(a.video) if a.hash else None, layout=str(a.layout), image_wh=size,
                altitude_m=a.altitude_m, plate_height_m=a.plate_height_m, stride=a.stride, px_per_m=a.px_per_m,
                marker_area_px=a.marker_area, robot_area_px=a.robot_area, max_rms_m=a.max_rms_m,
                n_frames=len(rows), n_registered=len(okr), n_tracked=len(tracked),
                rms_m_median=float(np.median([r['rms_m'] for r in okr])) if okr else None,
                loo_rms_m_median=(float(np.median([r['loo_rms_m'] for r in okr if r['loo_rms_m'] is not None]))
                                  if any(r['loo_rms_m'] is not None for r in okr) else None),
                assumptions=['planar lane (homography)', 'nadir gimbal for the parallax correction (C = image centre)',
                             'altitude_m is height above the LANE ground, not take-off point, unless equal'])
    dl.write_json(out / 'meta.json', meta)
    print(json.dumps({k: meta[k] for k in ('domain', 'n_frames', 'n_registered', 'n_tracked', 'rms_m_median',
                                           'loo_rms_m_median')}))


# ------------------------------------------------------------------------------------------------- sync
def load_track(folder):
    t = dl.read_table(Path(folder) / 'frames.csv')
    m = np.isfinite(t['x']) & (t['reg_ok'] == 1)
    return t['t_video'][m], np.c_[t['x'][m], t['y'][m]]


def load_events(path):
    ev = dl.read_table(path)
    tv = ev['t_video']
    if 't_robot' in ev:
        tr = ev['t_robot']
    elif 'utc' in ev and 'robot_minus_utc_s' in ev:
        tr = ev['utc'] + ev['robot_minus_utc_s']
    else:
        raise SystemExit('sync events need t_robot, or utc + robot_minus_utc_s')
    return tv, tr, ev.get('refine', np.ones(len(tv)))


def cmd_sync(a):
    if Path(a.out).exists():
        raise SystemExit(f'{a.out} exists; refusing to overwrite')
    dom, _ = read_meta_domain(a.frames)
    check_domain(a.domain, dom, 'the track')
    tv, tr, refine = load_events(a.events)
    coarse = dl.fit_clock(tv, tr, max_rate_dev=a.max_rate_dev)
    ttv, xy = load_track(a.frames)
    v = dl.local_linear_velocity(ttv, xy, window_s=a.window_s)
    sp = np.hypot(v[:, 0], v[:, 1])
    od = dl.read_table(a.odom)
    vo = np.abs(od[a.odom_col])
    refined = []; details = []
    for k in range(len(tv)):
        tr_k = tr[k]
        if refine[k] and np.isfinite(refine[k]):
            m = np.isfinite(sp) & (np.abs(ttv - tv[k]) <= a.refine_window_s)
            if m.sum() > 20:
                ta = dl.to_robot(coarse, ttv[m])
                mo = np.abs(od['t'] - tr[k]) <= a.refine_window_s + a.max_lag_s
                d = dict(event=k)
                try:  # primary: half-level crossings of the start/stop steps of the sync manoeuvre
                    d['step_lag_s'], d['step_lags_s'] = dl.step_lag(ta, sp[m], od['t'][mo], vo[mo],
                                                                    max_lag_s=a.max_lag_s)
                except ValueError as e:
                    d['step_error'] = str(e)
                try:  # check: cross-correlation of the speed profiles
                    d['xcorr_lag_s'], d['xcorr_r'] = dl.xcorr_lag(ta, sp[m], od['t'][mo], vo[mo],
                                                                  max_lag_s=a.max_lag_s)
                except ValueError as e:
                    d['xcorr_error'] = str(e)
                if 'step_lag_s' in d:
                    d['used'] = 'step'; lag = d['step_lag_s']
                elif d.get('xcorr_r', 0) >= a.min_r:
                    d['used'] = 'xcorr'; lag = d['xcorr_lag_s']
                else:
                    d['used'] = 'coarse only'; lag = None
                if 'step_lag_s' in d and 'xcorr_lag_s' in d:
                    d['step_minus_xcorr_s'] = d['step_lag_s'] - d['xcorr_lag_s']
                if lag is not None:
                    tr_k = dl.to_robot(coarse, tv[k]) + lag
                details.append(d)
        refined.append(float(tr_k))
    fine = dl.fit_clock(tv, refined, max_rate_dev=a.max_rate_dev)
    res = dict(domain=a.domain, created_utc=now(), step='sync', frames=str(a.frames), events=str(a.events),
               odom=str(a.odom), coarse=coarse, refined=fine, refinement=details,
               clock=fine, note='t_robot = offset + rate * t_video')
    dl.write_json(a.out, res)
    print(json.dumps(dict(offset=fine['offset'], rate=fine['rate'], refinement=details)))


# ------------------------------------------------------------------------------------------------ speed
def cmd_speed(a):
    out = new_dir(a.out)
    dom, tmeta = read_meta_domain(a.frames)
    check_domain(a.domain, dom, 'the track')
    clk = json.loads(Path(a.clock).read_text())
    check_domain(a.domain, clk['domain'], 'the clock')
    tv, xy = load_track(a.frames)
    trob = dl.to_robot(clk['clock'], tv)
    if a.t_start is not None:
        m = (trob >= a.t_start) & (trob <= a.t_end); trob, xy = trob[m], xy[m]
    vxy = dl.local_linear_velocity(trob, xy, window_s=a.window_s)
    cmd = dl.read_table(a.cmd); od = dl.read_table(a.odom)
    tc = cmd['t'] if 't' in cmd else cmd['t_bag']
    rows = dl.speed_table(trob, xy, vxy, tc, cmd[a.cmd_col], od['t'], od[a.odom_col])
    dl.write_csv(out / 'speed_samples.csv', rows)
    moving = [r for r in rows if math.isfinite(r['v_true']) and r['v_ref'] > a.min_vref]
    patches = dl.units_along_path(moving, 1.5, 0.3)
    segs = dl.units_along_path(moving, 2.5, 2.5)
    dl.write_csv(out / 'speed_patch_1p5m.csv', patches)
    dl.write_csv(out / 'speed_segment_2p5m.csv', segs)
    meta = dict(domain=a.domain, created_utc=now(), step='speed', frames=str(a.frames), clock=str(a.clock),
                cmd=str(a.cmd), odom=str(a.odom), window_s=a.window_s, min_vref=a.min_vref,
                n_samples=len(rows), n_moving=len(moving), n_patches=len(patches), n_segments=len(segs),
                definitions=dict(v_true='drone-track ground speed (plate, parallax-corrected)',
                                 dV='v_ref - v_true (supervisor speed loss)',
                                 slip='(v_wheel - v_true) / v_wheel  (what wheel odometry cannot see)'),
                track_rms_m_median=tmeta.get('rms_m_median'))
    dl.write_json(out / 'meta.json', meta)
    print(json.dumps({k: meta[k] for k in ('domain', 'n_moving', 'n_patches', 'n_segments')}))


# ---------------------------------------------------------------------------------------------- patches
def cmd_patches(a):
    import cv2
    from PIL import Image
    from ml.aerial_features.pipeline import aligned_patch
    out = new_dir(a.out); (out / 'patches').mkdir()
    ids, lay = dl.load_layout(a.layout)
    bgr = cv2.imread(str(a.still))
    if bgr is None:
        raise SystemExit(f'cannot read {a.still}')
    blobs = dl.detect_blobs(bgr, min_area_px=a.marker_area[0], max_area_px=a.marker_area[1])
    reg = dl.register_frame(np.array([[b['u'], b['v']] for b in blobs]).reshape(-1, 2), lay, px_per_m=a.px_per_m,
                            key_index=ids.index('KEY') if 'KEY' in ids else None)
    if reg['status'] != 'ok' or reg['rms_m'] > a.max_rms_m:
        raise SystemExit(f"still not registered: {reg['status']} rms_m={reg['rms_m']} {reg.get('reason', '')}")
    w2p = np.linalg.inv(reg['H']); w2p /= w2p[2, 2]
    tr = dl.read_table(a.track)
    xy = np.c_[tr['x'], tr['y']]; xy = xy[np.isfinite(xy).all(1)]
    poses = dl.path_poses(xy, step_m=a.step_m)
    img = Image.fromarray(cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB))
    rows = []
    for k, (s, x, y, yaw) in enumerate(poses):
        r = dict(patch_id=f'{a.lane_id}_{k:04d}', lane_id=a.lane_id, s_m=round(s, 3), x=round(x, 4), y=round(y, 4),
                 yaw=round(yaw, 5), patch_m=a.patch_m, pixels=a.pixels, file='', marker_fraction=None,
                 status='ok', still_rms_m=round(reg['rms_m'], 5))
        try:
            p = aligned_patch(img, w2p, (x, y, yaw), a.patch_m, a.pixels)
        except ValueError as e:
            r['status'] = f'rejected: {e}'; rows.append(r); continue
        r['marker_fraction'] = round(dl.marker_fraction(p), 5)
        if r['marker_fraction'] > a.max_marker_fraction:
            r['status'] = 'flag: marker in patch'
        fn = f"patches/{r['patch_id']}.png"; p.save(out / fn); r['file'] = fn
        rows.append(r)
    dl.write_csv(out / 'index.csv', rows)
    meta = dict(domain=a.domain, created_utc=now(), step='patches', still=str(a.still),
                still_sha256=sha256(a.still), layout=str(a.layout), track=str(a.track), lane_id=a.lane_id,
                patch_m=a.patch_m, pixels=a.pixels, step_m=a.step_m, still_registration=dict(
                    n_inliers=reg['n_inliers'], rms_px=reg['rms_px'], rms_m=reg['rms_m'], loo_rms_m=reg['loo_rms_m']),
                world_to_pixel=w2p.tolist(), n_patches=sum(r['status'] == 'ok' for r in rows),
                convention='aligned_patch: top = robot forward, left = robot left; lane frame x along, y left')
    dl.write_json(out / 'meta.json', meta)
    print(json.dumps({k: meta[k] for k in ('domain', 'n_patches', 'still_registration')}))


def cmd_srt(a):
    rows = dl.parse_dji_srt(Path(a.srt).read_text(errors='replace'))
    if not rows:
        raise SystemExit('no SRT cues parsed (format not recognised; this parser is untested on real files)')
    dl.write_csv(a.out, rows)
    alt = [r['rel_alt'] for r in rows if 'rel_alt' in r]
    print(json.dumps(dict(n=len(rows), rel_alt_min=min(alt) if alt else None, rel_alt_max=max(alt) if alt else None)))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)

    def common(p):
        p.add_argument('--domain', required=True, choices=['real', 'fixture'])

    p = sub.add_parser('track'); common(p)
    p.add_argument('video'); p.add_argument('--layout', required=True); p.add_argument('--out', required=True)
    p.add_argument('--altitude-m', type=float, required=True, help='drone height above the lane ground')
    p.add_argument('--plate-height-m', type=float, required=True, help='robot top plate height above ground')
    p.add_argument('--stride', type=int, default=1); p.add_argument('--max-frames', type=int)
    p.add_argument('--px-per-m', type=float, help='optional scale prior (f_px / altitude)')
    p.add_argument('--marker-area', type=int, nargs=2, default=[20, 5000], metavar=('MIN', 'MAX'))
    p.add_argument('--robot-area', type=int, nargs=2, default=[100, 200000], metavar=('MIN', 'MAX'))
    p.add_argument('--max-jump-px', type=float, default=80.0)
    p.add_argument('--max-rms-m', type=float, default=0.05, help='frames above this registration RMS are not used')
    p.add_argument('--no-hash', dest='hash', action='store_false')
    p.set_defaults(func=cmd_track)

    p = sub.add_parser('sync'); common(p)
    p.add_argument('--frames', required=True, help='track output folder'); p.add_argument('--events', required=True)
    p.add_argument('--odom', required=True); p.add_argument('--odom-col', default='vx')
    p.add_argument('--out', required=True); p.add_argument('--window-s', type=float, default=0.3)
    p.add_argument('--refine-window-s', type=float, default=8.0); p.add_argument('--max-lag-s', type=float, default=2.0)
    p.add_argument('--min-r', type=float, default=0.9); p.add_argument('--max-rate-dev', type=float, default=1e-3)
    p.set_defaults(func=cmd_sync)

    p = sub.add_parser('speed'); common(p)
    p.add_argument('--frames', required=True); p.add_argument('--clock', required=True)
    p.add_argument('--cmd', required=True); p.add_argument('--cmd-col', default='linear.x')
    p.add_argument('--odom', required=True); p.add_argument('--odom-col', default='vx')
    p.add_argument('--out', required=True); p.add_argument('--window-s', type=float, default=0.5)
    p.add_argument('--min-vref', type=float, default=0.05)
    p.add_argument('--t-start', type=float); p.add_argument('--t-end', type=float)
    p.set_defaults(func=cmd_speed)

    p = sub.add_parser('patches'); common(p)
    p.add_argument('--still', required=True); p.add_argument('--layout', required=True)
    p.add_argument('--track', required=True, help='speed_samples.csv (x, y columns)')
    p.add_argument('--out', required=True); p.add_argument('--lane-id', default='lane')
    p.add_argument('--patch-m', type=float, default=1.5); p.add_argument('--pixels', type=int, default=224)
    p.add_argument('--step-m', type=float, default=0.3); p.add_argument('--px-per-m', type=float)
    p.add_argument('--marker-area', type=int, nargs=2, default=[20, 5000])
    p.add_argument('--max-rms-m', type=float, default=0.05)
    p.add_argument('--max-marker-fraction', type=float, default=0.002)
    p.set_defaults(func=cmd_patches)

    p = sub.add_parser('srt'); p.add_argument('srt'); p.add_argument('--out', required=True)
    p.set_defaults(func=cmd_srt)
    a = ap.parse_args()
    if getattr(a, 't_start', None) is not None and a.t_end is None:
        ap.error('--t-end is required with --t-start')
    a.func(a)


if __name__ == '__main__':
    main()
