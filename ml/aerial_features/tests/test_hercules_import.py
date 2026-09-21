import json
import math
from pathlib import Path

import numpy as np
import pytest

from ml.aerial_features.hercules_fixture import make_hercules_fixture
from ml.aerial_features.hercules_import import (
    convert, convert_imu_table, load_nadir_camera_intrinsics, nadir_world_to_pixel,
    ned_pose_row_to_enu, write_pipeline_config,
)
from ml.aerial_features.pipeline import build

PILOT_CONFIG = Path(__file__).resolve().parents[3] / 'simulation/hercules/uav_husky/config/pilot_leader_follower.json'


def test_ned_to_enu_yaw_and_height():
    # Identity quaternion -> yaw_ned=0 (facing NED north) -> yaw_enu=pi/2 (ENU north).
    t, x, y, yaw, h = ned_pose_row_to_enu([1.0, 2.0, 3.0, -10.0, 1.0, 0.0, 0.0, 0.0])
    assert (t, x, y) == (1.0, 3.0, 2.0)
    assert yaw == pytest.approx(math.pi / 2)
    assert h == pytest.approx(10.0)


def test_imu_frd_to_flu_gravity_sign():
    imu = np.array([[0.0, 0.0, 0.0, -9.81, 0.1, 0.2, 0.3]])
    out = convert_imu_table(imu, gravity_sign=-1.0)
    assert out[0].tolist() == pytest.approx([0.0, 9.81, 0.1, -0.2])
    flipped = convert_imu_table(imu, gravity_sign=1.0)
    assert flipped[0, 1] == pytest.approx(-9.81)


def test_nadir_homography_matches_manual_projection():
    intr = load_nadir_camera_intrinsics(PILOT_CONFIG, 'Drone1', '3')
    assert intr['width'] == intr['height'] == 1280
    h = nadir_world_to_pixel(0.0, 0.0, 0.0, 10.0, intr)
    # Facing ENU-east (yaw=0): a point straight ahead (east) lands at image center-top.
    q = np.array(h) @ np.array([1.0, 0.0, 1.0])
    assert q[0] / q[2] == pytest.approx(intr['cx'])
    assert q[1] / q[2] < intr['cy']
    with pytest.raises(ValueError, match='height above ground'):
        nadir_world_to_pixel(0.0, 0.0, 0.0, 0.0, intr)


def test_rejects_non_nadir_camera(tmp_path):
    cfg = json.loads(PILOT_CONFIG.read_text())
    cfg['Vehicles']['Drone1']['Cameras']['3']['Pitch'] = -45.0
    bad = tmp_path / 'bad_settings.json'
    bad.write_text(json.dumps(cfg))
    with pytest.raises(ValueError, match='nadir'):
        load_nadir_camera_intrinsics(bad, 'Drone1', '3')


def test_rejects_non_square_sensor(tmp_path):
    cfg = json.loads(PILOT_CONFIG.read_text())
    cfg['Vehicles']['Drone1']['Cameras']['3']['CaptureSettings'][0]['Height'] = 720
    bad = tmp_path / 'bad_settings.json'
    bad.write_text(json.dumps(cfg))
    with pytest.raises(ValueError, match='square sensor'):
        load_nadir_camera_intrinsics(bad, 'Drone1', '3')


def test_hercules_import_feeds_pipeline_build(tmp_path):
    raw = make_hercules_fixture(tmp_path / 'raw')
    converted = tmp_path / 'converted'
    result = convert(raw, converted, PILOT_CONFIG)
    assert result['gravity_warning'] is None
    assert result['n_images'] > 0
    assert result['n_pose_samples'] > 0 and result['n_imu_samples'] > 0
    assert (converted / 'poses.csv').is_file()
    assert (converted / 'imu.csv').is_file()
    for name in ['calibration_reference.txt', 'pose_reference.txt', 'clock_reference.txt']:
        assert (converted / name).is_file()

    config_path = write_pipeline_config(converted, run_id='fixture_run', site_id='fixture_site',
                                         split='train', platform='CPHusky',
                                         terrain='hercules_hilly_terrain_demo_v2')
    report = build(config_path, tmp_path / 'dataset')
    assert report['status'] == 'generated'
    assert report['samples']
    assert report['domain'] == 'synthetic'
    for sample in report['samples']:
        assert sample['Mz'] >= 0
        assert math.isfinite(sample['Momega'])


def test_missing_husky_imu_raises(tmp_path):
    raw = make_hercules_fixture(tmp_path / 'raw')
    (raw / 'Husky1' / 'imu.txt').unlink()
    with pytest.raises(FileNotFoundError):
        convert(raw, tmp_path / 'out', PILOT_CONFIG)


def test_missing_drone_images_raises(tmp_path):
    raw = make_hercules_fixture(tmp_path / 'raw')
    for png in (raw / 'Drone1' / 'rgb_stereo_right').glob('*.png'):
        png.unlink()
    with pytest.raises(FileNotFoundError, match='no nadir RGB frames'):
        convert(raw, tmp_path / 'out', PILOT_CONFIG)


def test_fixture_domain_rejected_for_real_config(tmp_path):
    raw = make_hercules_fixture(tmp_path / 'raw')
    convert(raw, tmp_path / 'converted', PILOT_CONFIG)
    with pytest.raises(ValueError, match='fixture'):
        write_pipeline_config(tmp_path / 'converted', run_id='r', site_id='s', split='train',
                               platform='p', terrain='t', domain='fixture')


def test_gravity_sign_warning_flagged(tmp_path):
    raw = make_hercules_fixture(tmp_path / 'raw')
    result = convert(raw, tmp_path / 'converted', PILOT_CONFIG, gravity_sign=1.0)
    assert result['gravity_warning'] is not None
    assert 'gravity-sign' in result['gravity_warning']
