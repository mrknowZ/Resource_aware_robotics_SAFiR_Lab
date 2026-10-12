"""Offline, calibrated planar patch generation. No ROS or simulator dependency."""
import argparse
import csv
import hashlib
import json
import math
from pathlib import Path

import numpy as np
from PIL import Image

from ml.data_readiness.audit import sha256
from ml.terrain_costs.labels import compute_momega, compute_mp_sim, compute_mz, gaussian_smooth_1d


def finite_array(value, shape=None):
    a = np.asarray(value, dtype=float)
    if not np.isfinite(a).all() or (shape is not None and a.shape != shape):
        raise ValueError('nonfinite data or invalid shape')
    return a


def time_series(values, columns):
    a = finite_array(values)
    if a.ndim != 2 or a.shape[1] != columns or len(a) < 2 or np.any(np.diff(a[:, 0]) <= 0):
        raise ValueError('series requires strictly increasing timestamps and expected columns')
    return a


def interpolate_pose(poses, t, max_gap):
    """Linear XY, shortest-arc yaw; reject extrapolation and oversized brackets."""
    if not math.isfinite(t) or t < poses[0, 0] or t > poses[-1, 0]:
        raise ValueError('pose extrapolation forbidden')
    j = int(np.searchsorted(poses[:, 0], t))
    if j < len(poses) and poses[j, 0] == t:
        return poses[j, 1:4].copy()
    if j == 0 or poses[j, 0] - poses[j - 1, 0] > max_gap:
        raise ValueError('pose bracket exceeds maximum gap')
    a, b = poses[j - 1], poses[j]
    w = (t - a[0]) / (b[0] - a[0])
    yaw_delta = math.atan2(math.sin(b[3] - a[3]), math.cos(b[3] - a[3]))
    return np.array([*(a[1:3] + w * (b[1:3] - a[1:3])), a[3] + w * yaw_delta])


def aligned_patch(image, world_to_pixel, xy_yaw, patch_m, pixels):
    """Bilinear sample rectified RGB image on z=0. Top=forward; left=robot left."""
    h = finite_array(world_to_pixel, (3, 3))
    pose = finite_array(xy_yaw, (3,))
    if abs(np.linalg.det(h)) < 1e-12 or patch_m <= 0 or pixels < 2:
        raise ValueError('invalid homography or patch dimensions')
    axis = (np.arange(pixels) + 0.5) / pixels * patch_m - patch_m / 2
    right, down = np.meshgrid(axis, axis)
    forward, left = -down, -right
    c, s = np.cos(pose[2]), np.sin(pose[2])
    x = pose[0] + c * forward - s * left
    y = pose[1] + s * forward + c * left
    q = h @ np.stack([x.ravel(), y.ravel(), np.ones(x.size)])
    # Reject a horizon crossing; do not hide invalid projection with padding.
    if np.any(np.abs(q[2]) < 1e-10) or (q[2].min() < 0 < q[2].max()):
        raise ValueError('projection crosses horizon')
    u, v = q[0] / q[2], q[1] / q[2]
    im = np.asarray(image.convert('RGB'), dtype=float)
    if u.min() < 0 or v.min() < 0 or u.max() >= im.shape[1] - 1 or v.max() >= im.shape[0] - 1:
        raise ValueError('patch outside calibrated image support')
    ix, iy = u.astype(int), v.astype(int)
    dx, dy = (u - ix)[:, None], (v - iy)[:, None]
    rgb = ((1-dx)*(1-dy)*im[iy, ix] + dx*(1-dy)*im[iy, ix+1]
           + (1-dx)*dy*im[iy+1, ix] + dx*dy*im[iy+1, ix+1])
    return Image.fromarray(np.uint8(np.clip(rgb.reshape(pixels, pixels, 3), 0, 255)))


def window_labels(imu, t, alpha, band, jitter_fraction, min_samples):
    if alpha <= 0 or not np.isfinite(alpha):
        raise ValueError('invalid travel window')
    lo, hi = t-alpha, t+alpha
    if imu[0, 0] > lo or imu[-1, 0] < hi:
        raise ValueError('incomplete IMU window')
    segment = imu[(imu[:, 0] >= lo) & (imu[:, 0] <= hi)]
    if len(segment) < min_samples:
        raise ValueError('insufficient IMU samples')
    dt = np.diff(segment[:, 0]); median = np.median(dt)
    if np.any(dt <= 0) or np.max(np.abs(dt / median - 1)) > jitter_fraction:
        raise ValueError('irregular or gapped IMU sampling; no implicit resampling')
    fs = 1 / median
    if not 0 < band[0] < band[1] < fs / 2:
        raise ValueError('label band exceeds sampling support')
    if segment[0, 0]-lo > median*(1+jitter_fraction) or hi-segment[-1, 0] > median*(1+jitter_fraction):
        raise ValueError('uncovered IMU boundary')
    # At least two low-band cycles and two PSD bins in band are required.
    if 2 * alpha * band[0] < 2:
        raise ValueError('window too short for two low-band cycles')
    mz = compute_mz(segment[:, 1], segment[:, 0], fs, alpha,
                    freq_band=tuple(band), smooth=False, min_window_samples=min_samples)
    mw = compute_momega(segment[:, 2], segment[:, 3], segment[:, 0], alpha,
                        smooth=False, min_window_samples=min_samples)
    if not np.isfinite([mz, mw]).all():
        raise ValueError('invalid labels')
    return {'Mz': float(mz), 'Momega': float(mw), 'sample_rate_hz': float(fs)}


def validate_splits(rows):
    """Conservative site holdout: same site, run, image or physical patch cannot cross splits."""
    from ml.data_readiness.boundaries import validate_samples
    validate_samples(rows)
    seen = {key: {} for key in ['site_id', 'run_id', 'patch_id', 'source_image_sha256']}
    domains = set()
    for row in rows:
        split = row['split']; domains.add(row['domain'])
        if split not in {'train', 'val', 'test'}:
            raise ValueError('unknown split')
        for key in seen:
            ident = row[key]
            if ident in seen[key] and seen[key][ident] != split:
                raise ValueError(f'{key} crosses split boundary')
            seen[key][ident] = split
    if len(domains) != 1:
        raise ValueError('build/evaluate real and synthetic domains separately')


def read_csv(path, fields):
    with path.open() as f:
        return time_series([[float(row[k]) for k in fields] for row in csv.DictReader(f)], len(fields))


def build(config_path, output):
    config_path, output = Path(config_path).resolve(), Path(output)
    cfg = json.loads(config_path.read_text()); base = config_path.parent
    if cfg['schema_version'] != 1:
        raise ValueError('unsupported schema')
    numeric_positive = ['patch_size_m', 'spacing_m', 'max_pose_gap_s', 'max_image_gap_s',
                        'min_speed_m_s', 'max_speed_m_s', 'max_yaw_rate_rad_s']
    for key in numeric_positive:
        if not math.isfinite(cfg[key]) or cfg[key] <= 0:
            raise ValueError(f'{key} must be finite and positive')
    if not math.isfinite(cfg['max_speed_variation_fraction']) or not 0 <= cfg['max_speed_variation_fraction'] < 1:
        raise ValueError('invalid speed-variation tolerance')
    if cfg['min_speed_m_s'] >= cfg['max_speed_m_s'] or not 0 <= cfg['max_imu_jitter_fraction'] < 1:
        raise ValueError('invalid speed/jitter limits')
    band = finite_array(cfg['label_band_hz'], (2,))
    if not 0 < band[0] < band[1]:
        raise ValueError('invalid label band')
    if cfg['image_pixels'] < 2 or cfg['min_imu_samples'] < 16 or cfg['smoothing_sigma_points'] < 0:
        raise ValueError('invalid image/label settings')
    # Aerial view selection. The method images terrain the UGV is ABOUT TO cross,
    # so the frame must predate the label: at the label instant the robot is
    # standing on the patch and occludes the very ground being labelled. Picking
    # the nearest frame in time -- what this did until 2026-09-21 -- put the robot
    # inside 15 of 15 patches once the patches were correctly registered. See
    # results/20260921_corrected_geometry_capture/RESULTS.md.
    # Image extent may exceed the labelled patch: at this tile resolution a 64x64
    # crop of exactly 2 m is a nearly featureless blur, so the network is given a
    # wider view CENTRED ON THE SAME GROUND while the label keeps using
    # patch_size_m. Widening the image does not widen the label.
    context_m = float(cfg.get('image_context_m', cfg['patch_size_m']))
    if not math.isfinite(context_m) or context_m < cfg['patch_size_m']:
        raise ValueError('image_context_m must be finite and >= patch_size_m')
    min_lead = float(cfg.get('min_image_lead_s', 0.0))
    max_lead = float(cfg.get('max_image_lead_s', cfg['max_image_gap_s']))
    clearance = float(cfg.get('min_robot_clearance_m', 0.0))
    if not (math.isfinite(min_lead) and math.isfinite(max_lead) and math.isfinite(clearance)):
        raise ValueError('image-lead settings must be finite')
    if min_lead < 0 or clearance < 0 or max_lead <= min_lead:
        raise ValueError('require 0 <= min_image_lead_s < max_image_lead_s and '
                         'min_robot_clearance_m >= 0')
    # Optional (2026-10-02, paper-completion W2). Defaults reproduce every earlier build exactly.
    # min_label_window_s: label window 2*alpha = max(patch/speed, this). A DEVIATION from the paper's
    #   window = patch/speed, used only by datasets that say so (the 1 Hz band edge needs >= 2 s).
    # multi_view: also cut the patch from EVERY valid candidate frame -> sample['views'] (the paper pools
    #   all views of a patch and samples one per step). The single-view 'image' field is unchanged.
    # camera_distance_range_m: [lo, hi] horizontal camera->patch-centre distance a view must have; needs
    #   frames carrying camera_center_enu_m (front camera). Recorded per view as camera_distance_m.
    min_window = float(cfg.get('min_label_window_s', 0.0))
    multi_view = bool(cfg.get('multi_view', False))
    cam_range = cfg.get('camera_distance_range_m')
    if not math.isfinite(min_window) or min_window < 0:
        raise ValueError('min_label_window_s must be finite and >= 0')
    if cam_range is not None:
        cam_range = [float(v) for v in cam_range]
        if len(cam_range) != 2 or not 0 <= cam_range[0] < cam_range[1]:
            raise ValueError('camera_distance_range_m must be [lo, hi] with 0 <= lo < hi')
    if len({run['run_id'] for run in cfg['runs']}) != len(cfg['runs']):
        raise ValueError('duplicate run IDs')
    # Validate site assignment before emitting anything.
    run_rows = [dict(run, patch_id=run['run_id'], source_image_sha256=run['run_id']) for run in cfg['runs']]
    validate_splits(run_rows)
    output.mkdir(parents=True, exist_ok=False)
    (output/'patches').mkdir()
    rows, rejected, inputs = [], [], {str(config_path): sha256(config_path)}
    for run in cfg['runs']:
        if run['domain'] not in {'real', 'synthetic', 'fixture'}:
            raise ValueError('unknown data domain')
        manifest_path = (base/run['manifest']).resolve()
        inputs[str(manifest_path)] = sha256(manifest_path)
        m = json.loads(manifest_path.read_text()); parent = manifest_path.parent
        if m['schema_version'] != 1 or m['coordinate_convention'] != 'ENU_m_yaw_rad_z0_plane':
            raise ValueError('requires explicit supported coordinate convention')
        if m['imu_units'] != 'm/s^2,rad/s' or m['imu_axes'] != 'base_FLU' or not m['imu_alignment_verified']:
            raise ValueError('IMU units/axes/alignment not validated')
        if not m['calibration_verified'] or not m['rectified_images'] or not m['clock_mapping_verified']:
            raise ValueError('unverified calibration, rectification or clock mapping')
        if not m['calibration_reference'] or not m['pose_reference'] or not m['clock_reference']:
            raise ValueError('missing provenance references')
        for key in ['calibration_reference', 'pose_reference', 'clock_reference']:
            ref = (parent/m[key]).resolve(); inputs[str(ref)] = sha256(ref)
        poses_path, imu_path = parent/m['poses_csv'], parent/m['imu_csv']
        poses = read_csv(poses_path, ['t', 'x', 'y', 'yaw'])
        imu = read_csv(imu_path, ['t', 'az', 'wx', 'wy'])
        for p in [poses_path, imu_path]: inputs[str(p.resolve())] = sha256(p)
        # Optional Husky control log (t, throttle, speed; same clock as poses.csv) -> Mp_sim proxy.
        control = None
        if m.get('control_csv'):
            control_path = parent/m['control_csv']
            control = read_csv(control_path, ['t', 'throttle', 'speed'])
            inputs[str(control_path.resolve())] = sha256(control_path)
        clock = m['image_clock']; scale, offset = float(clock['scale']), float(clock['offset_s'])
        if not np.isfinite([scale, offset]).all() or scale <= 0:
            raise ValueError('invalid affine clock mapping')
        images = sorted(m['images'], key=lambda im: im['t'])
        if not images or not np.isfinite([im['t'] for im in images]).all():
            raise ValueError('missing or invalid imagery')
        corrected = np.array([scale*im['t'] + offset for im in images])
        run_start = len(rows); distance = 0.; last_distance = -cfg['spacing_m']; segment_id = 0
        for i in range(1, len(poses)):
            prev, now = poses[i-1], poses[i]
            delta = now[0]-prev[0]; travel = float(np.linalg.norm(now[1:3]-prev[1:3])); distance += travel
            if distance-last_distance < cfg['spacing_m']:
                continue
            last_distance = distance; t = now[0]
            try:
                speed = travel/delta
                yaw_rate = abs(math.atan2(math.sin(now[3]-prev[3]), math.cos(now[3]-prev[3]))/delta)
                if delta > cfg['max_pose_gap_s'] or not cfg['min_speed_m_s'] <= speed <= cfg['max_speed_m_s'] or yaw_rate > cfg['max_yaw_rate_rad_s']:
                    raise ValueError('stationary, turning, speed outlier or pose gap')
                alpha = max(cfg['patch_size_m']/(2*speed), min_window/2)
                # Check motion throughout the label window, not just the center sample.
                if t-alpha < poses[0, 0] or t+alpha > poses[-1, 0]:
                    raise ValueError('incomplete pose travel window')
                keep = (poses[1:, 0] >= t-alpha) & (poses[:-1, 0] <= t+alpha)
                d = np.diff(poses[:, 0])[keep]
                velocities = np.linalg.norm(np.diff(poses[:, 1:3], axis=0)[keep], axis=1)/d
                yaw_d = np.diff(np.unwrap(poses[:, 3]))[keep]/d
                if (d > cfg['max_pose_gap_s']).any() or (velocities < cfg['min_speed_m_s']).any() or (velocities > cfg['max_speed_m_s']).any() or (np.abs(yaw_d) > cfg['max_yaw_rate_rad_s']).any():
                    raise ValueError('invalid motion inside label window')
                if np.max(np.abs(velocities/speed-1)) > cfg['max_speed_variation_fraction']:
                    raise ValueError('speed variation exceeds window assumption')
                pose = interpolate_pose(poses, t, cfg['max_pose_gap_s'])
                labels = window_labels(imu, t, alpha, band, cfg['max_imu_jitter_fraction'], cfg['min_imu_samples'])
                if control is not None:
                    mp = compute_mp_sim(control[:, 1], control[:, 2], control[:, 0], alpha,
                                        query_times=[t], smooth=False)[0]
                    if np.isfinite(mp):
                        labels['Mp_sim'] = float(mp)
                    else:   # absent, never zero-filled; the sample keeps its Mz/Momega
                        labels['Mp_sim_absent'] = 'control log does not cover the label window (or has a gap)'
                # Candidate views: frames that PRECEDE the label by an allowed lead
                # and in which the robot is clear of the patch it will later cross.
                candidates = []
                for k, t_img in enumerate(corrected):
                    lead = t - t_img
                    if not min_lead <= lead <= max_lead:
                        continue
                    try:
                        # The camera timestamp must also be covered by the pose timeline.
                        robot = interpolate_pose(poses, t_img, cfg['max_pose_gap_s'])
                    except ValueError:
                        continue
                    gap = float(np.linalg.norm(robot[:2] - pose[:2]))
                    if gap < clearance:
                        continue
                    cam_dist = None
                    if 'camera_center_enu_m' in images[k]:
                        cc = images[k]['camera_center_enu_m']
                        cam_dist = float(math.hypot(pose[0] - cc[0], pose[1] - cc[1]))
                    if cam_range is not None:
                        if cam_dist is None:
                            raise ValueError('camera_distance_range_m needs frames with camera_center_enu_m')
                        if not cam_range[0] <= cam_dist <= cam_range[1]:
                            continue
                    # Prefer the view whose patch sits nearest the nadir point: that
                    # is where ground resolution is best and where an error in the
                    # flat-ground assumption or in airframe tilt displaces it least.
                    h = finite_array(images[k]['world_to_pixel'], (3, 3))
                    # interpolate_pose returns x,y,yaw, matching aligned_patch.
                    q = h @ np.array([pose[0], pose[1], 1.0])
                    if abs(q[2]) < 1e-10:
                        continue
                    centre = np.array(images[k]['image_size_px'], dtype=float) / 2.0
                    off = float(np.linalg.norm(np.array([q[0]/q[2], q[1]/q[2]]) - centre))
                    candidates.append((off, k, lead, gap, cam_dist))
                if not candidates:
                    raise ValueError('image association: no aerial view precedes this label within the lead window with the robot clear of the patch')
                candidates.sort()
                patch = image = None
                for off, k, lead, gap, cam_dist in candidates:
                    cand = images[k]
                    path = (parent/cand['path']).resolve()
                    with Image.open(path) as im:
                        if list(im.size) != cand['image_size_px']:
                            raise ValueError('image dimensions disagree with calibration')
                        try:
                            patch = aligned_patch(im, cand['world_to_pixel'], pose,
                                                  context_m, cfg['image_pixels'])
                        except ValueError:
                            # Patch falls outside this frame's support; try the next.
                            continue
                    image, j, image_lead_s, robot_clearance_m, best_cam_dist = cand, k, lead, gap, cam_dist
                    break
                if patch is None:
                    raise ValueError('image association: patch outside the support of every candidate aerial view')
                path = (parent/image['path']).resolve()
                digest = inputs.setdefault(str(path), sha256(path))
                ident = hashlib.sha256(f"{run['domain']}:{run['site_id']}:{run['run_id']}:{t:.9f}".encode()).hexdigest()[:24]
                target = Path('patches')/(ident+'.png'); patch.save(output/target)
                extra = {}
                if best_cam_dist is not None:
                    extra['camera_distance_m'] = best_cam_dist
                if multi_view:
                    # Every valid candidate view (time order); the best view reuses the single-view file.
                    views = []
                    for off, k, lead, gap, cam_dist in sorted(candidates, key=lambda c: corrected[c[1]]):
                        if k == j:
                            vt, vdig = target, digest
                        else:
                            cand = images[k]; vpath = (parent/cand['path']).resolve()
                            with Image.open(vpath) as im:
                                if list(im.size) != cand['image_size_px']:
                                    continue
                                try:
                                    vp = aligned_patch(im, cand['world_to_pixel'], pose, context_m, cfg['image_pixels'])
                                except ValueError:
                                    continue
                            vdig = inputs.setdefault(str(vpath), sha256(vpath))
                            vt = Path('patches')/f'{ident}_f{k:04d}.png'; vp.save(output/vt)
                        view = {'image': str(vt), 'image_time_mapped': float(corrected[k]),
                                'image_lead_s': float(lead), 'robot_clearance_m': float(gap),
                                'centre_offset_px': float(off), 'source_image_sha256': vdig,
                                'patch_sha256': sha256(output/vt), 'best': k == j}
                        if cam_dist is not None:
                            view['camera_distance_m'] = cam_dist
                        views.append(view)
                    extra['views'] = views
                rows.append({**{k: run[k] for k in ['domain', 'site_id', 'run_id', 'split', 'platform', 'terrain']},
                             'patch_id': ident, 'image': str(target), 'source_image_sha256': digest,
                             'patch_sha256': sha256(output/target), 't': float(t),
                             'image_time_mapped': float(corrected[j]), 'xy_yaw': pose.tolist(),
                             'patch_size_m': cfg['patch_size_m'],
                             'image_context_m': context_m, 'alpha_s': alpha,
                             'image_lead_s': float(image_lead_s),
                             'robot_clearance_m': float(robot_clearance_m),
                             'speed_m_s': speed, 'label_band_hz': band.tolist(),
                             'label_window_s': 2*alpha,
                             'segment_id': segment_id, **extra, **labels})
            except ValueError as e:
                segment_id += 1
                rejected.append({'run_id': run['run_id'], 't': float(t), 'reason': str(e)})
        # Smooth only contiguous accepted points in the same run, never across rejected gaps.
        accepted = rows[run_start:]
        for seg in sorted({r['segment_id'] for r in accepted}):
            group = [r for r in accepted if r['segment_id'] == seg]
            for label in ['Mz', 'Momega']:
                values = gaussian_smooth_1d([r[label] for r in group], cfg['smoothing_sigma_points'])
                for row, value in zip(group, values): row[label] = float(value)
            # Mp_sim: same smoothing, over maximal consecutive runs of the segment that HAVE a value
            # (a sample whose window the control log does not cover stays without Mp_sim).
            sub = []
            for r in group + [None]:
                if r is not None and 'Mp_sim' in r:
                    sub.append(r); continue
                if sub:
                    values = gaussian_smooth_1d([x['Mp_sim'] for x in sub], cfg['smoothing_sigma_points'])
                    for row, value in zip(sub, values): row['Mp_sim'] = float(value)
                sub = []
    if rows:
        validate_splits(rows)
    report = {'schema_version': 1, 'status': 'generated' if rows else 'no_valid_samples',
              'domain': cfg['runs'][0]['domain'], 'config': cfg, 'inputs_sha256': inputs,
              'samples': rows, 'rejected': rejected,
              'split_counts': {s: sum(r['split']==s for r in rows) for s in ['train','val','test']},
              'adaptations': ['site holdout', 'single aerial view preceding the label, robot clear of the patch, nearest nadir', 'planar precomputed homography',
                              'mean Momega over travel window', 'two-low-band-cycle window minimum'],
              'units': {'Mz': 'log1p acceleration band power', 'Momega': 'rad/s',
                        'Mp_sim': 'throttle*m (commanded tractive-energy PROXY from the control log; not measured Mp)'},
              'n_with_Mp_sim': sum('Mp_sim' in r for r in rows)}
    if min_window > 0:
        report['adaptations'].append(f'DEVIATION: label window = max(patch/speed, {min_window:g} s)')
    if multi_view:
        report['adaptations'].append('multi-view: every valid candidate view cut, listed in sample["views"]')
    (output/'dataset.json').write_text(json.dumps(report, indent=2, allow_nan=False)+'\n')
    return report


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('config', type=Path); p.add_argument('output', type=Path)
    args = p.parse_args()
    report = build(args.config, args.output)
    print(json.dumps({'status': report['status'], 'split_counts': report['split_counts']}))
    if not report['samples']:
        raise SystemExit(2)


if __name__ == '__main__': main()
