#!/usr/bin/env python3
"""Adapter: stage a HERCULES *scripted-drive* capture so the UNMODIFIED
``ml.aerial_features.hercules_import`` can read it.

Why this exists
---------------
``ml.aerial_features.hercules_import`` assumes the world ``z = 0`` plane IS the
ground the Husky drives on (module docstring, assumption 1: ``z_up = -z_ned``).
That holds for the HERCULES maps whose spawn plane sits at the AirSim origin.

It does NOT hold for captures recorded on ``/Game/CityMap`` by
``scripts/autonomous_avoid_capture.py``: there the drivable ground sits at
``z_ned = +ground_ned_z`` (recorded in the capture's ``metadata.json``, e.g.
193.3969 m for the 20260919 capture), so the importer computes a drone height
above the plane of ``-z_ned ~= -183 m`` and correctly aborts with
``invalid drone height above ground plane``.

This adapter applies exactly TWO pure translations to each vehicle's poses.

First it puts both vehicles in ONE frame. Capture scripts log
``simGetVehiclePose``, which is PER-VEHICLE-ORIGIN (``PawnSimApi::getPose()``
calls ``toLocalNed``, subtracting the vehicle's own spawn pivot --
``NedTransform.cpp:15-19``), so the Husky's and the drone's rows are NOT in the
same frame. Each vehicle's spawn translation from ``settings.json`` is added
back:

    p_global = p_logged + spawn_xyz(vehicle)

Second it levels the ground, subtracting the recorded plane from the NED
down-coordinate so that ``z = 0`` is the ground the importer assumes:

    z' = z_global - ground_ned_z_global

Nothing else is touched -- t, the quaternions, the IMU file and the RGB frames
are passed through byte-for-byte (symlinked), and every conversion, validation
and homography is then done by the real ``hercules_import.convert()``.

The first translation was MISSING until 2026-09-21. With Drone1 spawned at
(X=3, Z=-1.0) it made every aerial patch land 3 m from the ground its label was
measured on -- zero overlap in 167 of 167 samples -- and made the drone height
in the homography 1.0 m short, an 11% footprint scale error. Evidence and the
live fiducial test are in
``results/20260921_homography_alignment_check/RESULTS.md``. Any dataset built
before that date is misregistered and must be rebuilt.

It also runs a PREFLIGHT that reports the achieved IMU rate, its jitter, the
Nyquist limit against the requested label band, and the gyro variance. A
capture whose IMU cannot support the configured ``--label-band-hz`` is REFUSED
(exit 3) rather than imported into a manifest that would look usable. Nothing
here lowers, disables or reinterprets any guard in ``ml/`` -- if the preflight
says a capture cannot produce Mz, the answer is to re-record it, not to widen a
tolerance.

Offline only: imports no simulator client, opens no socket, launches nothing.
"""
from __future__ import annotations

import argparse
import json
import math
import hashlib
import shutil
import sys
from pathlib import Path

import numpy as np

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from ml.aerial_features.hercules_import import (  # noqa: E402
    convert,
    read_imu_txt,
    write_pipeline_config,
)

POSE_FILE = 'pose_world_frame.txt'


CONTROL_FILE = 'control.txt'
CONTROL_HEADER = '# t n e yaw_deg ref_n ref_e ref_yaw_deg v_ref speed throttle brake steering rpm xte new_collision'


def export_control_log(capture_dir: Path, husky: str, output_dir: Path) -> dict | None:
    """Copy t, throttle, speed of ``Husky1/control.txt`` (if the capture has one) to ``control.csv``.

    For the Mp_sim proxy (commanded tractive energy, ``ml.terrain_costs.compute_mp_sim``). The
    control log's t is ``getCarState().timestamp - t0_ns`` (scripts/drive_straight_capture.py), the
    same clock and origin as the vehicle pose log, so no shift is applied (checked per capture by
    scripts/verify_control_clock.py). Captures without the file return None: no Mp_sim, never zeros.
    """
    src = capture_dir / husky / CONTROL_FILE
    if not src.is_file():
        return None
    head = src.open().readline().strip()
    if head != CONTROL_HEADER:
        raise SystemExit(f'{src}: unexpected header {head!r}; refusing to guess the columns')
    cols = CONTROL_HEADER[2:].split()
    a = np.loadtxt(src, comments='#', ndmin=2)
    if a.shape[1] != len(cols) or len(a) < 2:
        raise SystemExit(f'{src}: expected {len(cols)} columns and >= 2 rows')
    t, spd, thr = a[:, 0], a[:, cols.index('speed')], a[:, cols.index('throttle')]
    if not np.isfinite(a).all() or np.any(np.diff(t) <= 0):
        raise SystemExit(f'{src}: non-finite values or non-increasing t')
    with (output_dir / 'control.csv').open('w') as f:
        f.write('t,throttle,speed\n')
        for row in zip(t, thr, spd):
            f.write('%.6f,%.6f,%.6f\n' % row)
    dt = np.diff(t)
    return {'source': str(src.resolve()), 'rows': int(len(t)), 't_first': float(t[0]), 't_last': float(t[-1]),
            'dt_median_s': float(np.median(dt)), 'dt_max_s': float(dt.max()),
            'throttle_negative_rows': int((thr < 0).sum())}


def read_ground_plane_z(capture_dir: Path, override: float | None) -> tuple[float, str]:
    if override is not None:
        return float(override), 'command line --ground-plane-z-ned'
    meta_path = capture_dir / 'metadata.json'
    if not meta_path.is_file():
        raise SystemExit(f'{meta_path} not found; pass --ground-plane-z-ned explicitly')
    meta = json.loads(meta_path.read_text())
    if 'ground_ned_z' not in meta:
        raise SystemExit(f'{meta_path} has no "ground_ned_z"; pass --ground-plane-z-ned explicitly')
    return float(meta['ground_ned_z']), f'{meta_path}:ground_ned_z'


# Never use today's live settings to interpret a historical capture.


def read_spawn_offsets(vehicles, settings_path: Path) -> dict:
    """Per-vehicle spawn translation in NED metres, from the AirSim settings.

    ``simGetVehiclePose`` -- which every capture script logs -- is
    PER-VEHICLE-ORIGIN: ``PawnSimApi::getPose()`` calls ``toLocalNed``, which
    subtracts the vehicle's own spawn pivot (``NedTransform.cpp:15-19``). So the
    Husky's and the drone's logged poses are in DIFFERENT frames, and adding
    each vehicle's spawn translation back is what puts them in the one shared
    world frame the homography assumes.

    Omitting this was a real defect: with Drone1 at spawn (X=3, Z=-1.0) every
    patch in the 2026-09-20 dataset was sampled 3 m from the labelled ground,
    with zero overlap in 167/167 samples, and the drone height used in the
    homography was 1.0 m short (an 11% footprint scale error). Measured in
    results/20260921_homography_alignment_check/RESULTS.md.
    """
    if not settings_path.is_file():
        raise SystemExit(f'{settings_path} not found; cannot resolve per-vehicle '
                         f'spawn offsets, which are required to put both vehicles '
                         f'in a common frame')
    veh = json.loads(settings_path.read_text()).get('Vehicles', {})
    out = {}
    for name in vehicles:
        if name not in veh:
            raise SystemExit(f'{settings_path}: no Vehicles.{name}; refusing to '
                             f'guess its spawn offset')
        v = veh[name]
        out[name] = tuple(float(v.get(ax, 0.0)) for ax in ('X', 'Y', 'Z'))
    return out


def rebase_pose_file(src: Path, dst: Path, ground_z: float,
                     spawn: tuple = (0.0, 0.0, 0.0)) -> int:
    """Copy ``t px py pz qw qx qy qz`` rows into the shared, ground-levelled frame.

    Two corrections, both pure translations that leave x/y/quaternion semantics
    intact: the vehicle's own ``spawn`` offset is added, putting the row in the
    global frame; then ``ground_z`` (already in the global frame) is subtracted
    from pz so the drivable ground sits at z=0, as
    ``ml.aerial_features.hercules_import`` assumption 1 requires.
    """
    rows = 0
    with src.open() as fin, dst.open('w') as fout:
        for lineno, line in enumerate(fin, 1):
            stripped = line.strip()
            if not stripped:
                continue
            parts = stripped.split()
            if len(parts) < 8:
                raise SystemExit(f'{src}:{lineno}: expected 8 fields, got {len(parts)}')
            parts[1] = f'{float(parts[1]) + spawn[0]:.6f}'
            parts[2] = f'{float(parts[2]) + spawn[1]:.6f}'
            parts[3] = f'{float(parts[3]) + spawn[2] - ground_z:.6f}'
            fout.write(' '.join(parts[:8]) + '\n')
            rows += 1
    if rows == 0:
        raise SystemExit(f'{src}: no data rows')
    return rows


def link_through(src: Path, dst: Path) -> None:
    if dst.exists() or dst.is_symlink():
        dst.unlink()
    dst.symlink_to(src.resolve())


def derive_imu_from_updates(raw: np.ndarray, rate_hz: float, max_gap_s: float = 0.05):
    """Rebuild the Husky IMU from its genuine updates onto a uniform grid.

    Why: the CPHusky's kinematics update once per RENDERED FRAME, so a 333 Hz
    IMU stream is mostly repeats (2026-09-24: 11.6% of samples carried a new
    value, ~42 real updates/s, update interval median 12.9 ms, p95 23.9 ms).
    With a real-time clock the sample times are also irregular, which
    window_labels rejects. Keep only rows whose value changed (the real
    samples), then linearly interpolate each channel onto a uniform grid at
    ``rate_hz``. Never interpolate across a gap longer than ``max_gap_s``:
    each gap-free stretch is resampled separately, so a window spanning a gap
    still fails the jitter check downstream. The source file is not modified.
    """
    t = raw[:, 0]
    changed = np.r_[True, np.any(np.diff(raw[:, 1:], axis=0) != 0, axis=1)]
    upd = raw[changed]
    if len(upd) < 4:
        raise SystemExit(f'only {len(upd)} genuine IMU updates -- nothing to resample')
    gaps = np.flatnonzero(np.diff(upd[:, 0]) > max_gap_s)
    bounds = np.r_[0, gaps + 1, len(upd)]
    step = 1.0 / rate_hz
    out = []
    for a, b in zip(bounds[:-1], bounds[1:]):
        seg = upd[a:b]
        if len(seg) < 2:
            continue
        grid = np.arange(seg[0, 0], seg[-1, 0] + 1e-9, step)
        out.append(np.column_stack([grid] + [np.interp(grid, seg[:, 0], seg[:, c])
                                             for c in range(1, raw.shape[1])]))
    res = np.vstack(out)
    info = {'raw_rows': int(len(raw)), 'genuine_updates': int(len(upd)),
            'update_fraction': float(changed.mean()),
            'updates_per_s': float(len(upd) / (t[-1] - t[0])),
            'update_interval_median_ms': float(np.median(np.diff(upd[:, 0])) * 1e3),
            'update_interval_p95_ms': float(np.percentile(np.diff(upd[:, 0]), 95) * 1e3),
            'resample_hz': rate_hz, 'max_gap_s': max_gap_s, 'gaps_not_bridged': int(len(gaps)),
            'resampled_rows': int(len(res))}
    return res, info


def motion_start_s(capture_dir: Path, husky: str, threshold_m: float = 0.05) -> float:
    """Time of the first Husky pose more than threshold_m (horizontal) from its first pose.

    2026-10-01: with the front-camera logger running, every capture had one 52-84 ms gap in the genuine IMU updates
    at the logger's start-up, ~0.15 s BEFORE the Husky moved; the whole-series jitter preflight then rejected the run.
    No label window can use pre-motion IMU data (the pipeline rejects windows without motion throughout), so
    --imu-from-motion drops the IMU rows before this time. Nothing is interpolated or invented."""
    from ml.aerial_features.hercules_import import read_pose_world_frame
    poses = read_pose_world_frame(capture_dir / husky / POSE_FILE)
    moved = np.hypot(poses[:, 1] - poses[0, 1], poses[:, 2] - poses[0, 2]) > threshold_m
    if not moved.any():
        raise SystemExit('the Husky never moved more than %.2f m; --imu-from-motion has no start' % threshold_m)
    return float(poses[np.argmax(moved), 0])


def trim_before(raw: np.ndarray, t0: float) -> np.ndarray:
    return raw[raw[:, 0] >= t0]


def stage(capture_dir: Path, staging_dir: Path, ground_z: float, husky: str, drone: str,
          image_subdir: str, settings_path: Path, imu_resample_hz: float = None, imu_from_motion: bool = False) -> dict:
    if staging_dir.exists():
        raise SystemExit(f'staging dir already exists (refusing to overwrite): {staging_dir}')
    spawn = read_spawn_offsets((husky, drone), settings_path)
    (staging_dir / husky).mkdir(parents=True)
    (staging_dir / drone).mkdir(parents=True)
    shutil.copyfile(settings_path, staging_dir / 'capture_settings.json')
    # ground_ned_z is recorded from the Husky's logged (vehicle-local) z, so it
    # must be lifted into the global frame by the Husky's own spawn offset
    # before it can be subtracted from globally-framed rows.
    ground_z_global = ground_z + spawn[husky][2]
    n_h = rebase_pose_file(capture_dir / husky / POSE_FILE, staging_dir / husky / POSE_FILE,
                           ground_z_global, spawn[husky])
    n_d = rebase_pose_file(capture_dir / drone / POSE_FILE, staging_dir / drone / POSE_FILE,
                           ground_z_global, spawn[drone])
    imu_info = None
    if imu_resample_hz:
        raw = read_imu_txt(capture_dir / husky / 'imu.txt')
        t_motion = motion_start_s(capture_dir, husky) if imu_from_motion else None
        if t_motion is not None:
            raw = trim_before(raw, t_motion)
        derived, imu_info = derive_imu_from_updates(raw, imu_resample_hz)
        imu_info['imu_from_motion_s'] = t_motion
        np.savetxt(staging_dir / husky / 'imu.txt', derived, fmt='%.9f')
        (staging_dir / husky / 'imu_derivation.json').write_text(json.dumps(imu_info, indent=2))
    else:
        link_through(capture_dir / husky / 'imu.txt', staging_dir / husky / 'imu.txt')
    link_through(capture_dir / drone / image_subdir, staging_dir / drone / image_subdir)
    (staging_dir / 'ground_plane_rebase.txt').write_text(
        'This directory is a STAGED VIEW of a HERCULES capture, not a capture.\n\n'
        f'source capture      : {capture_dir.resolve()}\n'
        f'ground_ned_z applied: {ground_z!r} m\n'
        f'spawn offsets applied : {spawn!r} (NED m, per vehicle)\n\n'
        'Both vehicles\' pose_world_frame.txt files were rewritten with\n'
        '    px_staged = px_source + spawn_x\n'
        '    py_staged = py_source + spawn_y\n'
        '    pz_staged = pz_source + spawn_z - ground_ned_z_global\n'
        'and nothing else: t and the quaternion are byte-identical values,\n'
        + ('imu.txt is DERIVED (genuine updates resampled; see imu_derivation.json);\n'
           'the RGB frame directory is a symlink to the source capture.\n' if imu_resample_hz else
           'and imu.txt plus the RGB frame directory are symlinks to the source capture.\n') +
        'The purpose is solely to put the drivable ground at the world z=0 plane that\n'
        'ml.aerial_features.hercules_import assumption 1 requires. No calibration,\n'
        'label or validation logic lives here.\n')
    return {'staging_dir': str(staging_dir.resolve()), 'ground_ned_z': ground_z,
            'ground_ned_z_global': ground_z_global,
            'spawn_offsets_ned': {k: list(v) for k, v in spawn.items()},
            'husky_pose_rows': n_h, 'drone_pose_rows': n_d, 'imu_derivation': imu_info}


def preflight(capture_dir: Path, husky: str, label_band_hz, min_imu_samples: int, max_pose_gap_s=0.3,
              imu_resample_hz: float = None, imu_from_motion: bool = False, imu_gaps_per_window: bool = False) -> dict:
    """Report whether this capture's IMU can support the requested label band at all."""
    imu = read_imu_txt(capture_dir / husky / 'imu.txt')
    if imu_from_motion:
        imu = trim_before(imu, motion_start_s(capture_dir, husky))
    if imu_resample_hz:
        imu, _ = derive_imu_from_updates(imu, imu_resample_hz)
    t = imu[:, 0]
    dt = np.diff(t)
    median = float(np.median(dt))
    fs = 1.0 / median
    jitter = float(np.max(np.abs(dt / median - 1.0)))
    az = imu[:, 3]
    gyro = imu[:, 4:7]
    blockers = []
    if not 0 < label_band_hz[0] < label_band_hz[1] < fs / 2.0:
        blockers.append(
            f'label band {tuple(label_band_hz)} Hz exceeds the sampling support of this capture '
            f'(achieved IMU rate {fs:.2f} Hz, Nyquist {fs / 2.0:.2f} Hz). '
            f'ml.aerial_features.pipeline.window_labels rejects every window. Re-record with the '
            f'IMU polled in its own loop at >= {2.2 * label_band_hz[1]:.0f} Hz.')
    warnings = []
    if jitter > 0.5:
        gaps = np.flatnonzero(dt / median - 1.0 > 0.5)
        if imu_gaps_per_window:
            # 2026-10-02 (planned in docs/knowledge_base/data_pipeline.md, "One 56 ms IMU gap blocks a whole run"):
            # the gaps stay unbridged; ml.aerial_features.pipeline.window_labels rejects every window that spans one
            # (its own jitter check, 2 %), so only those windows are lost, not the run.
            warnings.append(
                f'IMU sampling jitter max|dt/median-1| = {jitter:.3f}: {len(gaps)} unbridged gap(s) at t = '
                f'{[round(float(t[g]), 2) for g in gaps[:20]]} (durations {[round(float(dt[g]), 3) for g in gaps[:20]]} s); '
                f'per-window policy: windows spanning a gap are rejected by window_labels, the run is not blocked.')
        else:
            blockers.append(
                f'IMU sampling jitter max|dt/median-1| = {jitter:.3f}; window_labels rejects '
                f'irregular sampling and performs no implicit resampling.')
    if float(np.std(gyro)) == 0.0:
        warnings.append('gyroscope is identically zero (std 0) -- Momega will be exactly 0 for '
                        'every sample. This capture is Mz-path only; do not report Momega.')
    if float(np.std(az)) < 1e-2:
        warnings.append(f'vertical acceleration std is {float(np.std(az)):.2e} m/s^2 -- effectively '
                        'flat/uniform terrain; any Mz computed will be at the numerical noise floor '
                        'and is not a terrain signal.')
    from ml.aerial_features.hercules_import import read_pose_world_frame
    poses = read_pose_world_frame(capture_dir / husky / POSE_FILE)
    pose_dt = np.diff(poses[:, 0])
    gap_mask = pose_dt > max_pose_gap_s
    breaks = np.r_[0, np.flatnonzero(gap_mask) + 1, len(poses)]
    longest = max(float(poses[b-1, 0] - poses[a, 0]) for a, b in zip(breaks[:-1], breaks[1:]))
    pose_report = {'samples': len(poses), 'duration_s': float(poses[-1, 0] - poses[0, 0]), 'median_rate_hz': float(1 / np.median(pose_dt)),
                   'max_gap_s': float(pose_dt.max()), 'gaps_over_limit': int(gap_mask.sum()),
                   'gap_limit_s': max_pose_gap_s, 'longest_gap_free_span_s': longest,
                   'body_z_range_m': float(np.ptp(poses[:, 3]))}
    warnings.append('IMU/pose timeline spans must be reconciled with capture clock evidence; independent zero origins are not synchronization')
    if gap_mask.any():
        warnings.append('Pose gaps detected: label-window validity and yield must be checked before training')
    if pose_report['body_z_range_m'] > 0.1:
        warnings.append('Body height varies: the fixed ground-plane projection needs independent registration validation')
    return {'pose_continuity': pose_report, 'clock_mapping_verified': False,
            'clock_note': 'Rate/continuity checks do not establish cross-stream clock alignment',
            'n_imu_rows': int(len(imu)), 'duration_s': float(t[-1] - t[0]),
            'achieved_rate_hz': fs, 'nyquist_hz': fs / 2.0, 'max_jitter_fraction': jitter,
            'az_mean': float(np.mean(az)), 'az_std': float(np.std(az)),
            'gyro_std': float(np.std(gyro)), 'min_imu_samples_required': min_imu_samples,
            'blockers': blockers, 'warnings': warnings}


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('capture_dir', type=Path, help='experiments/<stamp>_scripted_drive_capture')
    p.add_argument('staging_dir', type=Path, help='fresh dir for the z-rebased staged view')
    p.add_argument('output_dir', type=Path, help='fresh dir for poses.csv/imu.csv/manifest/config')
    p.add_argument('--ground-plane-z-ned', type=float, default=None,
                   help='override metadata.json ground_ned_z (metres, NED down-positive)')
    p.add_argument('--husky-name', default='Husky1')
    p.add_argument('--drone-name', default='Drone1')
    p.add_argument('--drone-image-subdir', default='rgb')
    p.add_argument('--drone-camera-key', default='3')
    p.add_argument('--capture-settings', '--pilot-config', dest='capture_settings', type=Path,
                   help='Exact settings used during capture; defaults to capture/capture_settings.json')
    p.add_argument('--clock-reference', type=Path,
                   help='Evidence establishing shared origin/rate for IMU, pose and imagery; '
                        'default is unverified, which blocks dataset generation')
    p.add_argument('--gravity-sign', type=float, choices=[1.0, -1.0], default=-1.0)
    p.add_argument('--max-pose-gap-s', type=float, default=0.2)
    p.add_argument('--drone-max-pose-gap-s', type=float, default=None,
                   help='separate bracket limit for DRONE poses only (default: --max-pose-gap-s). '
                        'drive_straight_capture logs the drone pose in the same tick as each image '
                        '(2 Hz), so drone poses are ~0.5 s apart but pinned at image time.')
    p.add_argument('--drone-height-band', type=float, nargs=2, default=None,
                   help='skip frames whose drone height above the ground plane is outside '
                        'this band (m); requires --drone-max-pose-gap-s (skip list enabled)')
    p.add_argument('--run-id', required=True)
    p.add_argument('--site-id', required=True)
    p.add_argument('--split', required=True, choices=['train', 'val', 'test'])
    p.add_argument('--platform', default='CPHusky')
    p.add_argument('--terrain', default='citymap_pavement')
    p.add_argument('--domain', default='synthetic', choices=['synthetic'],
                   help='HERCULES captures are always synthetic, never real field evidence')
    p.add_argument('--patch-size-m', type=float, default=2.0)
    p.add_argument('--spacing-m', type=float, default=1.0)
    p.add_argument('--image-pixels', type=int, default=64)
    p.add_argument('--max-image-gap-s', type=float, default=0.25)
    # Aerial view selection. The UAV must photograph the ground BEFORE the UGV
    # reaches it -- at the label instant the robot is parked on the patch and
    # occludes it. The clearance is centre-to-centre and was set empirically:
    # 1.5 m and 2.5 m both still let the robot clip a patch corner, because it
    # is a tall object whose image footprint exceeds its ground footprint. At
    # 3.5 m no patch in the 9-run rebuild contains any part of it, at a cost of
    # 7 samples out of 174. See results/20260921_corrected_geometry_capture.
    p.add_argument('--min-image-lead-s', type=float, default=2.0)
    p.add_argument('--max-image-lead-s', type=float, default=12.0)
    p.add_argument('--min-robot-clearance-m', type=float, default=3.5)
    p.add_argument('--min-speed-m-s', type=float, default=0.3)
    p.add_argument('--max-speed-m-s', type=float, default=1.5)
    p.add_argument('--max-yaw-rate-rad-s', type=float, default=0.2)
    p.add_argument('--label-band-hz', type=float, nargs=2, default=(1.0, 20.0))
    p.add_argument('--imu-updates-resample-hz', type=float, default=None,
                   help='rebuild the IMU from its genuine (changed-value) updates on a uniform grid '
                        'at this rate before staging; needed with a real-time clock, where the '
                        'CPHusky IMU updates once per rendered frame. Raw imu.txt is untouched.')
    p.add_argument('--imu-from-motion', action='store_true',
                   help='drop IMU rows before the Husky first moves (> 0.05 m) -- see motion_start_s. Pre-motion '
                        'data is never in a valid label window; added 2026-10-01 for the front-camera captures, '
                        'whose logger start-up causes one IMU gap before the drive.')
    p.add_argument('--imu-gaps-per-window', action='store_true',
                   help='do not block a whole run for isolated IMU gaps > 50 ms (left unbridged); window_labels '
                        'rejects only the label windows that span one. Off by default (2026-10-02).')
    p.add_argument('--drone-projection', choices=['level', 'tilt'], default='level',
                   help="drone patch homography: 'level' (default, unchanged: level flight, yaw only) or 'tilt' "
                        "(full drone attitude at the image time composed with the camera mount; 2026-10-02 W5)")
    p.add_argument('--drone-ground', choices=['plane', 'husky_track'], default='plane',
                   help="ground plane of the drone homography: 'plane' (default: z=0 = ground_ned_z) or "
                        "'husky_track' (per frame, the Husky track height nearest the boresight ground point)")
    p.add_argument('--preflight-only', action='store_true',
                   help='print the IMU/gyro preflight report and exit; write nothing')
    p.add_argument('--import-despite-blockers', action='store_true',
                   help='stage and import even though the preflight found a blocker. The import '
                        'will succeed and the LABEL STAGE WILL STILL REJECT EVERY WINDOW; use only '
                        'to inspect homographies/patch geometry, never to claim a dataset.')
    a = p.parse_args()

    capture_dir = a.capture_dir.resolve()
    report = preflight(capture_dir, a.husky_name, a.label_band_hz, 32, a.max_pose_gap_s,
                       a.imu_updates_resample_hz, a.imu_from_motion, a.imu_gaps_per_window)
    print(json.dumps({k: v for k, v in report.items() if not k.startswith('_')}, indent=2))
    for w in report['warnings']:
        print(f'WARNING: {w}')
    for b in report['blockers']:
        print(f'BLOCKER: {b}')
    if a.preflight_only:
        raise SystemExit(0 if not report['blockers'] else 3)
    if report['blockers'] and not a.import_despite_blockers:
        print('\nRefusing to import: this capture cannot produce Mz labels for the requested band. '
              'Re-record it (see BLOCKER above) or pass --import-despite-blockers to inspect '
              'geometry only.')
        raise SystemExit(3)

    settings = a.capture_settings or capture_dir / 'capture_settings.json'
    if not settings.is_file():
        raise SystemExit('Capture settings missing: provide the exact historical --capture-settings; live settings are not a fallback')
    clock_text = a.clock_reference.read_text() if a.clock_reference else None
    if clock_text is not None and not clock_text.strip():
        raise SystemExit('Clock reference is empty')
    ground_z, ground_src = read_ground_plane_z(capture_dir, a.ground_plane_z_ned)
    staged = stage(capture_dir, a.staging_dir, ground_z, a.husky_name, a.drone_name,
                   a.drone_image_subdir, settings, a.imu_updates_resample_hz, a.imu_from_motion)
    print(f'\nstaged (ground plane from {ground_src}): {json.dumps(staged, indent=2)}')

    result = convert(a.staging_dir, a.output_dir, Path(a.staging_dir) / 'capture_settings.json',
                     husky_name=a.husky_name, drone_name=a.drone_name,
                     drone_camera_key=a.drone_camera_key,
                     drone_image_dir=Path(a.staging_dir) / a.drone_name / a.drone_image_subdir,
                     gravity_sign=a.gravity_sign, max_pose_gap_s=a.max_pose_gap_s,
                     clock_mapping_verified=bool(clock_text),
                     drone_max_pose_gap_s=a.drone_max_pose_gap_s,
                     drone_height_band=tuple(a.drone_height_band) if a.drone_height_band else None,
                     drone_projection=a.drone_projection, drone_ground=a.drone_ground)
    config_path = write_pipeline_config(
        a.output_dir, a.run_id, a.site_id, a.split, a.platform, a.terrain, domain=a.domain,
        patch_size_m=a.patch_size_m, spacing_m=a.spacing_m, image_pixels=a.image_pixels,
        max_pose_gap_s=a.max_pose_gap_s, max_image_gap_s=a.max_image_gap_s,
        min_image_lead_s=a.min_image_lead_s, max_image_lead_s=a.max_image_lead_s,
        min_robot_clearance_m=a.min_robot_clearance_m,
        min_speed_m_s=a.min_speed_m_s, max_speed_m_s=a.max_speed_m_s,
        max_yaw_rate_rad_s=a.max_yaw_rate_rad_s, label_band_hz=tuple(a.label_band_hz))
    # Scripted captures do NOT use the original importer's shared stepped clock.
    # Keep that distinction explicit; no timestamp shifting is inferred here.
    (Path(a.output_dir) / 'clock_reference.txt').write_text(
        clock_text if clock_text else
        'UNVERIFIED: scripted capture uses separate sensor-relative IMU timestamps '
        'and independently started wall-clock pose/image logs. Identity mapping '
        'has not been established. Dataset generation must remain blocked.\n')
    (Path(a.output_dir) / 'pose_reference.txt').write_text(
        f'Scripted capture: {capture_dir}\n'
        f'Per-vehicle spawn offsets NED: {staged["spawn_offsets_ned"]}\n'
        f'Ground plane global NED z: {staged["ground_ned_z_global"]}; source: {ground_src}\n'
        'XYZ translations were applied; timestamps/quaternions and raw sensor data '
        'were not changed. A single plane does not model local relief or the '
        'body-origin-to-ground offset.\n')
    shutil.copyfile(settings, Path(a.output_dir) / 'capture_settings.json')
    # Optional control log -> control.csv + manifest field (Mp_sim proxy; absent -> no Mp_sim).
    control_info = export_control_log(capture_dir, a.husky_name, Path(a.output_dir))
    if control_info is not None:
        man_path = Path(result['manifest_path'])
        man = json.loads(man_path.read_text())
        man['control_csv'] = 'control.csv'
        man['control_clock'] = 'same simulator clock and origin as poses.csv (getCarState().timestamp - t0_ns)'
        man_path.write_text(json.dumps(man, indent=2) + '\n')
        print(f'control log exported: {json.dumps(control_info)}')
    else:
        print('no Husky control log in this capture: Mp_sim will be absent')
    (Path(a.output_dir) / 'adapter_provenance.json').write_text(json.dumps({
        'capture': str(capture_dir), 'settings_source': str(settings.resolve()),
        'settings_sha256': hashlib.sha256(settings.read_bytes()).hexdigest(),
        'clock_reference_source': str(a.clock_reference.resolve()) if a.clock_reference else None,
        'clock_mapping_verified': bool(clock_text), 'staged': staged,
        'control_log': control_info,
    }, indent=2) + '\n')
    print(json.dumps({'converted': {k: v for k, v in result.items() if k != 'manifest_path'},
                      'manifest': str(result['manifest_path']),
                      'config': str(config_path)}, indent=2))
    if result['gravity_warning']:
        print(f'WARNING: {result["gravity_warning"]}')
    print(f'\nNext: python -m ml.aerial_features.pipeline {config_path} <dataset_output_dir>')


if __name__ == '__main__':
    main()
