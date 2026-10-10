"""Tests of the drone-video lane pipeline (drone_lane.py, process_drone_video.py) on LABELLED SYNTHETIC FIXTURES.

Every input here comes from scripts/field/drone_fixture.py (domain="fixture", files named FIXTURE_*). Passing tests
show the code recovers KNOWN synthetic geometry, clock offsets and slip; they are not field evidence and say
nothing about real drone footage (colours, blur, wind, shadows, compression), which does not exist yet.
"""
import json
import math
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

HERE = Path(__file__).resolve().parents[1]
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(ROOT))
cv2 = pytest.importorskip('cv2')
import drone_lane as dl  # noqa: E402
import drone_fixture as fx  # noqa: E402

PY = sys.executable
CLI = str(HERE / 'process_drone_video.py')


def run(*args):
    r = subprocess.run([PY, CLI, *map(str, args)], capture_output=True, text=True)
    return r


@pytest.fixture(scope='module')
def fixture_dir(tmp_path_factory):
    d = tmp_path_factory.mktemp('fx')
    fx.make_fixture(d, duration=28.0)
    return d


@pytest.fixture(scope='module')
def pipeline(fixture_dir, tmp_path_factory):
    """Run all CLI steps once on the fixture. The coarse sync events carry a +0.6 s error (a phone-clock read)."""
    w = tmp_path_factory.mktemp('run')
    meta = json.loads((fixture_dir / 'FIXTURE_meta.json').read_text())
    ev = meta['sync_events']
    (w / 'events.csv').write_text('event,t_video,t_robot,refine\n' + ''.join(
        f"{e['event']},{e['t_video']},{e['t_robot'] + 0.6:.4f},1\n" for e in ev))
    r = run('track', fixture_dir / 'FIXTURE_drone.mp4', '--domain', 'fixture', '--layout',
            fixture_dir / 'FIXTURE_layout.csv', '--out', w / 'track', '--altitude-m', meta['altitude_m'],
            '--plate-height-m', meta['plate_height_m'])
    assert r.returncode == 0, r.stderr
    r = run('sync', '--domain', 'fixture', '--frames', w / 'track', '--events', w / 'events.csv',
            '--odom', fixture_dir / 'FIXTURE_odom.csv', '--out', w / 'clock.json')
    assert r.returncode == 0, r.stderr
    r = run('speed', '--domain', 'fixture', '--frames', w / 'track', '--clock', w / 'clock.json',
            '--cmd', fixture_dir / 'FIXTURE_cmd_vel.csv', '--odom', fixture_dir / 'FIXTURE_odom.csv',
            '--out', w / 'speed')
    assert r.returncode == 0, r.stderr
    r = run('patches', '--domain', 'fixture', '--still', fixture_dir / 'FIXTURE_still.png', '--layout',
            fixture_dir / 'FIXTURE_layout.csv', '--track', w / 'speed' / 'speed_samples.csv', '--out',
            w / 'patches', '--pixels', 64)
    assert r.returncode == 0, r.stderr
    return w, meta


def still_detections(fixture_dir):
    im = cv2.imread(str(fixture_dir / 'FIXTURE_still.png'))
    return np.array([[b['u'], b['v']] for b in dl.detect_blobs(im)])


# --------------------------------------------------------------------------------------------- fixture
def test_fixture_is_labelled(fixture_dir):
    meta = json.loads((fixture_dir / 'FIXTURE_meta.json').read_text())
    assert meta['domain'] == 'fixture' and 'not field data' in meta['note']
    assert all(p.name.startswith('FIXTURE_') for p in fixture_dir.iterdir())


# ------------------------------------------------------------------------------------------ homography
def test_homography_roundtrip():
    H = np.array([[0.05, 0.01, -3.0], [-0.008, 0.049, 1.0], [1e-5, 2e-5, 1.0]])
    src = np.array([[0, 0], [600, 10], [620, 400], [5, 380], [300, 200]], float)
    Hf = fit_and_check(src, dl.apply_h(H, src))
    assert np.allclose(dl.apply_h(Hf, [[100, 100]]), dl.apply_h(H, [[100, 100]]), atol=1e-6)


def fit_and_check(src, dst):
    return dl.fit_homography(src, dst)


def test_collinear_markers_refused():
    src = np.array([[0, 0], [100, 0], [200, 0], [300, 0], [400, 0]], float)
    with pytest.raises(ValueError, match='collinear'):
        dl.fit_homography(src, src * 0.01)


# --------------------------------------------------------------------------------------- detection/reg
def test_markers_detected_at_true_positions(fixture_dir):
    meta = json.loads((fixture_dir / 'FIXTURE_meta.json').read_text())
    ids, lay = dl.load_layout(fixture_dir / 'FIXTURE_layout.csv')
    truth_px = dl.apply_h(np.array(meta['H_lane_to_px']), lay)
    det = still_detections(fixture_dir)
    assert len(det) == len(lay)
    d = np.sqrt(((det[:, None] - truth_px[None]) ** 2).sum(-1)).min(1)
    assert d.max() < 1.0  # pixels (disc drawn at 3 cm height; ~0.1 px parallax)


def test_registration_recovers_true_homography(fixture_dir):
    meta = json.loads((fixture_dir / 'FIXTURE_meta.json').read_text())
    ids, lay = dl.load_layout(fixture_dir / 'FIXTURE_layout.csv')
    r = dl.register_frame(still_detections(fixture_dir), lay)
    assert r['status'] == 'ok' and r['n_inliers'] == len(lay)
    Ht = np.linalg.inv(np.array(meta['H_lane_to_px']))
    grid = np.array([[u, v] for u in range(100, 1200, 200) for v in range(150, 600, 150)], float)
    err = np.hypot(*(dl.apply_h(r['H'], grid) - dl.apply_h(Ht, grid)).T)
    lane_grid = dl.apply_h(Ht, grid)
    inside = (lane_grid[:, 0] > -1) & (lane_grid[:, 0] < 26) & (np.abs(lane_grid[:, 1]) < 3)
    assert err[inside].max() < 0.03          # m, inside the marker field
    assert r['rms_m'] < 0.02 and r['loo_rms_m'] < 0.03


def _ids_of(det, fixture_dir, ids, lay):
    meta = json.loads((fixture_dir / 'FIXTURE_meta.json').read_text())
    tp = dl.apply_h(np.array(meta['H_lane_to_px']), lay)
    return [ids[int(np.argmin(np.hypot(*(tp - p).T)))] for p in det]


def test_registration_with_occlusion_and_false_positives(fixture_dir):
    ids, lay = dl.load_layout(fixture_dir / 'FIXTURE_layout.csv')
    det = still_detections(fixture_dir)
    names = _ids_of(det, fixture_dir, ids, lay)
    keep = det[[n not in ('L0', 'L5', 'R25') for n in names]]   # three markers occluded / not seen
    fp = np.random.default_rng(0).uniform([0, 0], [1280, 720], (2, 2))   # two false detections
    r = dl.register_frame(np.vstack([keep, fp]), lay, key_index=ids.index('KEY'))
    assert r['status'] == 'ok' and r['n_inliers'] == len(keep)
    assert r['rms_m'] < 0.02


def test_registration_without_key_marker_is_ambiguous_unless_prior(fixture_dir):
    ids, lay = dl.load_layout(fixture_dir / 'FIXTURE_layout.csv')
    det = still_detections(fixture_dir)
    names = _ids_of(det, fixture_dir, ids, lay)
    full = dl.register_frame(det, lay, key_index=ids.index('KEY'))
    assert full['status'] == 'ok' and full['key_seen']
    for drop in (('KEY',), ('KEY', 'L0', 'L5')):
        sub = det[[n not in drop for n in names]]
        fp = np.random.default_rng(1).uniform([0, 0], [1280, 720], (2, 2))
        r = dl.register_frame(np.vstack([sub, fp]), lay, key_index=ids.index('KEY'))
        assert r['status'] in ('ambiguous', 'failed')          # a mirror image fits the same markers
        rp = dl.register_frame(np.vstack([sub, fp]), lay, key_index=ids.index('KEY'), H_prior=full['H'])
        if rp['status'] == 'ok_prior':
            assert np.abs(dl.apply_h(rp['H'], [[640, 360]]) - dl.apply_h(full['H'], [[640, 360]])).max() < 0.05
        else:  # the ICP may converge only to the mirrored fit; then the frame must not be used
            assert rp['status'] in ('ambiguous', 'failed')


def test_registration_rotated_drone(tmp_path):
    ids, lay = dl.planned_layout()
    cam = fx.NadirCamera(centre=(12.5, -0.4), yaw_deg=187.0)
    rgb, T = fx.ground_raster()
    im = fx.render_frame(cam, rgb, T, lay)
    det = np.array([[b['u'], b['v']] for b in dl.detect_blobs(im)])
    r = dl.register_frame(det, lay, key_index=ids.index('KEY'))
    assert r['status'] == 'ok'
    Ht = np.linalg.inv(cam.H_lane_to_px())
    assert np.abs(dl.apply_h(r['H'], [[640, 360]]) - dl.apply_h(Ht, [[640, 360]])).max() < 0.03


def test_too_few_detections_fail():
    ids, lay = dl.planned_layout()
    r = dl.register_frame(np.array([[1, 1], [5, 5], [9, 1.0]]), lay)
    assert r['status'] == 'failed'


# ------------------------------------------------------------------------------------------------ clock
def test_fit_clock():
    tv = np.array([0.0, 3600.0]); tr = 1e9 + 5.0 + (1 + 20e-6) * tv
    c = dl.fit_clock(tv, tr)
    assert abs(c['offset'] - (1e9 + 5.0)) < 1e-4 and abs(c['rate'] - (1 + 20e-6)) < 1e-9
    one = dl.fit_clock([10.0], [1e9 + 15.0])
    assert one['rate'] == 1.0 and 'single event' in one['note']
    with pytest.raises(ValueError, match='rate'):
        dl.fit_clock([0, 100.0], [0, 101.0])


def test_step_lag_and_xcorr_on_known_signal():
    t = np.arange(0, 20, 0.02)
    v = np.clip((t - 5) * 1.5, 0, 0.9) - np.clip((t - 14) * 1.5, 0, 0.9)
    tb = np.arange(0, 20, 0.02) + 0.37          # b is a delayed by 0.37 s
    lag, lags = dl.step_lag(t, v, tb, v, max_lag_s=2.0)
    assert abs(lag - 0.37) < 0.005 and len(lags) == 2
    L, r = dl.xcorr_lag(t, v, tb, v, max_lag_s=2.0, dt=0.01)
    assert abs(L - 0.37) < 0.011 and r > 0.99


# ------------------------------------------------------------------------------------- end to end CLI
def test_track_parallax_correction(pipeline, fixture_dir):
    w, meta = pipeline
    tk = dl.read_table(w / 'track' / 'frames.csv'); tr = dl.read_table(fixture_dir / 'FIXTURE_truth.csv')
    ok = np.isfinite(tk['x'])
    assert ok.mean() > 0.95
    err = np.abs(tk['x'][ok] - tr['x'][ok]); err_app = np.abs(tk['x_apparent'][ok] - tr['x'][ok])
    assert np.median(err) < 0.02 and np.median(err_app) > 0.05   # the correction matters at 18 m / 0.4 m


def test_sync_recovers_offset_within_one_frame(pipeline):
    w, meta = pipeline
    clk = json.loads((w / 'clock.json').read_text())
    assert clk['domain'] == 'fixture'
    for tv in (0.0, 27.0):
        true = meta['clock_offset'] + meta['clock_rate'] * tv
        assert abs(dl.to_robot(clk['clock'], tv) - true) < 1 / 30   # coarse error was 0.6 s
    assert all(d['used'] == 'step' for d in clk['refinement'])


def test_speed_and_slip_recovered(pipeline):
    w, meta = pipeline
    seg = dl.read_table(w / 'speed' / 'speed_segment_2p5m.csv')
    x = seg['x_c']; slip_true = meta['slip']
    inside = (x > 11) & (x < 14)
    outside = (x > 3) & (x < 9)
    assert inside.any() and outside.any()
    assert np.all(np.abs(seg['slip'][inside] - slip_true) < 0.02)
    assert np.all(np.abs(seg['slip'][outside]) < 0.01)
    v_ref, v_w = 0.9, 0.9 * meta['wheel_gain']
    assert np.all(np.abs(seg['dV'][inside] - (v_ref - v_w * (1 - slip_true))) < 0.02)
    pm = json.loads((w / 'speed' / 'meta.json').read_text())
    assert pm['domain'] == 'fixture' and pm['n_patches'] > 30


def test_patches_match_ground_truth_texture(pipeline):
    from PIL import Image
    from ml.aerial_features.pipeline import aligned_patch
    w, meta = pipeline
    idx = dl.read_table(w / 'patches' / 'index.csv')
    assert len(idx['x']) > 30
    rgb, T = fx.ground_raster()
    raster = Image.fromarray(rgb); w2p_raster = np.linalg.inv(T)
    import csv
    rows = list(csv.DictReader(open(w / 'patches' / 'index.csv')))
    assert all(r['status'] == 'ok' for r in rows)
    cors = []
    for r in rows:
        x, y, yaw = float(r['x']), float(r['y']), float(r['yaw'])
        if not (8.0 < x < 21.0):
            continue
        got = np.asarray(Image.open(w / 'patches' / r['file']), float)
        ref = np.asarray(aligned_patch(raster, w2p_raster, (x, y, yaw), 1.5, 64), float)
        cors.append(np.corrcoef(got.mean(2).ravel(), ref.mean(2).ravel())[0, 1])
    assert len(cors) > 10 and np.median(cors) > 0.8
    m = json.loads((w / 'patches' / 'meta.json').read_text())
    assert m['domain'] == 'fixture' and m['still_registration']['rms_m'] < 0.02


def test_domain_mismatch_and_overwrite_refused(pipeline, fixture_dir):
    w, _ = pipeline
    r = run('speed', '--domain', 'real', '--frames', w / 'track', '--clock', w / 'clock.json',
            '--cmd', fixture_dir / 'FIXTURE_cmd_vel.csv', '--odom', fixture_dir / 'FIXTURE_odom.csv',
            '--out', w / 'speed_real')
    assert r.returncode != 0 and 'domain mismatch' in r.stderr
    r = run('sync', '--domain', 'fixture', '--frames', w / 'track', '--events', w / 'events.csv',
            '--odom', fixture_dir / 'FIXTURE_odom.csv', '--out', w / 'clock.json')
    assert r.returncode != 0 and 'exists' in r.stderr


def test_tilted_gimbal_bias_is_small_but_present(tmp_path):
    """3 deg gimbal tilt breaks the nadir assumption of the parallax correction; the residual bias is reported,
    not hidden. Expected order: plate height x tan(tilt) = 0.4 x 0.05 = 2 cm."""
    ids, lay = dl.planned_layout()
    cam = fx.NadirCamera(centre=(12.5, 0.3), yaw_deg=8.0, tilt_deg=3.0)
    rgb, T = fx.ground_raster()
    errs = []
    for x in (2.0, 8.0, 14.0, 20.0):
        rb = dict(x=x, y=0.0, yaw=0.0, plate_h=0.4, plate_l=0.4, plate_w=0.3)
        im = fx.render_frame(cam, rgb, T, lay, robot=rb)
        reg = dl.register_frame(np.array([[b['u'], b['v']] for b in dl.detect_blobs(im)]), lay)
        p = dl.detect_robot(im)
        app = dl.apply_h(reg['H'], [[p['u'], p['v']]])[0]
        cor = dl.parallax_correct(app, reg['H'], (cam.w, cam.h), cam.altitude, 0.4)
        errs.append(math.hypot(cor[0] - x, cor[1]))
    assert max(errs) < 0.05


def test_srt_parser_on_assumed_format():
    """Format ASSUMED from DJI-style files (not verified on a real file from our drone)."""
    txt = ('1\n00:00:00,000 --> 00:00:00,033\n<font size="28">FrameCnt: 1, DiffTime: 33ms\n'
           '2026-10-10 14:03:21.123\n[iso: 100] [latitude: 45.378901] [longitude: -71.927812] '
           '[rel_alt: 18.200 abs_alt: 251.900] </font>\n\n'
           '2\n00:00:00,033 --> 00:00:00,066\n<font size="28">FrameCnt: 2, DiffTime: 33ms\n'
           '2026-10-10 14:03:21.156\n[latitude: 45.378902] [longitude: -71.927813] [rel_alt: 18.210 abs_alt: 251.910]'
           ' </font>\n')
    rows = dl.parse_dji_srt(txt)
    assert len(rows) == 2 and abs(rows[1]['t_video'] - 0.033) < 1e-9
    assert rows[0]['rel_alt'] == 18.2 and rows[0]['clock'].startswith('2026-10-10 14:03:21')
