"""Explicit synthetic fixtures: calibration and evidence-preservation boundaries, no ROS."""
import json
from pathlib import Path
import subprocess
import sys

import numpy as np
import pytest

from scripts.field.front_camera_model import KEYS, OPT2LINK, camera_pose, load_calib, rot

ROOT = Path(__file__).resolve().parents[3]


def calibration(tmp_path, **updates):
    values = dict(zip(KEYS, (.5, .2, 0., -3.5, -1.5, 0.)))
    values.update(updates)
    p = tmp_path / 'fixture_cal.json'
    p.write_text(json.dumps({'schema': 'jackal_d435_mount/v1', 'status': 'estimated', 'values': values}))
    return p


@pytest.mark.parametrize('value', [float('nan'), float('inf'), -float('inf'), 'bad', True])
def test_non_numeric_or_nonfinite_mount_refused(tmp_path, value):
    with pytest.raises(SystemExit, match='finite numeric'):
        load_calib(calibration(tmp_path, mount_yaw_deg=value))


@pytest.mark.parametrize('height', [0., -.1])
def test_nonpositive_height_refused(tmp_path, height):
    with pytest.raises(SystemExit, match='height_m must be positive'):
        load_calib(calibration(tmp_path, height_m=height))


def test_v1_requires_six_values_and_known_schema(tmp_path):
    p = calibration(tmp_path)
    raw = json.loads(p.read_text()); del raw['values']['mount_yaw_deg']; p.write_text(json.dumps(raw))
    with pytest.raises(SystemExit, match='missing'):
        load_calib(p)
    raw['schema'] = 'future/v2'; p.write_text(json.dumps(raw))
    with pytest.raises(SystemExit, match='unsupported calibration schema'):
        load_calib(p)


def test_legacy_pose_parity_and_six_axis_effect(tmp_path):
    p = tmp_path / 'legacy.json'
    p.write_text(json.dumps(dict(height_m=.5, mount_pitch_deg=-3.5, mount_roll_deg=-1.5)))
    c, _, _ = load_calib(p)
    rr = rot(.03, -.02, .4)
    r, centre = camera_pose(c, 1., 2., .4, .03, -.02)
    np.testing.assert_array_equal(r, rr @ rot(np.radians(-1.5), np.radians(-3.5), 0.) @ OPT2LINK)
    np.testing.assert_array_equal(centre, [1., 2., 0.] + rr @ np.array([.2, 0., .5]))
    moved = dict(c, lateral_offset_m=.1, mount_yaw_deg=8.)
    r2, c2 = camera_pose(moved, 1., 2., .4, .03, -.02)
    assert not np.allclose(r, r2) and not np.allclose(centre, c2)
    with pytest.raises(SystemExit, match='missing'):
        load_calib(ROOT / 'config/field/camera/j100_0751_d435_mount_MEASURED_TEMPLATE.json')


@pytest.mark.parametrize('kind', ['drone', 'front', 'front_all'])
def test_pairing_refuses_all_existing_destinations_before_input_io(tmp_path, kind):
    prefix = tmp_path / 'paired'; existing = Path(f'{prefix}_{kind}'); existing.mkdir()
    sentinel = existing / 'dataset.json'; sentinel.write_text('historical evidence')
    p = subprocess.run([sys.executable, str(ROOT / 'scripts/field/build_paired_view_datasets.py'),
                        str(tmp_path / 'missing_input'), str(prefix)], capture_output=True, text=True, timeout=10)
    assert p.returncode != 0 and 'refusing to overwrite' in p.stderr
    assert sentinel.read_text() == 'historical evidence'
    assert sorted(x.name for x in tmp_path.iterdir()) == [existing.name]


def test_front_cutter_rejects_zip_truncation_before_io(tmp_path):
    p = subprocess.run([sys.executable, str(ROOT / 'scripts/field/cut_front_camera_patches.py'),
                        '--dataset', 'missing', '--calib', 'missing', '--out', str(tmp_path / 'out'),
                        '--labels', 'one', 'two', '--tables', 'one', '--media', 'one'],
                       capture_output=True, text=True, timeout=10)
    assert p.returncode != 0 and 'equal numbers' in p.stderr
    assert not (tmp_path / 'out').exists()


def test_recording_band_matches_real_jackal():
    from scripts.field.record_outdoor import load_config, DEFAULT_CONFIG
    assert load_config(DEFAULT_CONFIG)['label_band_hz'] == [1., 20.]


def test_fresh_pairing_preserves_sample_labels_groups_and_pixels(tmp_path):
    import hashlib
    src = tmp_path / 'fixture_source'; src.mkdir()
    (src / 'drone.png').write_bytes(b'explicit fixture drone bytes')
    (src / 'front.png').write_bytes(b'explicit fixture front bytes')
    sample = dict(patch_id='fixture_01', Mz=.3, run_id='run_a', site_id='block_a',
                  split='train', image='drone.png', views=[dict(image='drone.png')])
    (src / 'dataset.json').write_text(json.dumps(dict(domain='fixture', samples=[sample])))
    (src / 'front_views.json').write_text(json.dumps(dict(views={'fixture_01': [
        dict(image='front.png', distance_m=3., frame='fixture_frame')]})))
    prefix = tmp_path / 'paired'
    proc = subprocess.run([sys.executable, str(ROOT / 'scripts/field/build_paired_view_datasets.py'),
                           str(src), str(prefix)], capture_output=True, text=True, timeout=10)
    assert proc.returncode == 0, proc.stderr
    for kind in ('drone', 'front', 'front_all'):
        base = Path(f'{prefix}_{kind}'); data = json.loads((base / 'dataset.json').read_text())
        assert data['domain'] == 'fixture' and len(data['samples']) == 1
        row = data['samples'][0]
        for key in ('patch_id', 'Mz', 'run_id', 'site_id', 'split'):
            assert row[key] == sample[key]
        assert (base / row['image']).read_bytes() == (src / row['image']).read_bytes()
        if kind != 'drone':
            assert row['patch_sha256'] == hashlib.sha256((src / 'front.png').read_bytes()).hexdigest()
