"""Explicit fixture-only tests of research orchestration; no research training."""
import json
import sys
from pathlib import Path

import numpy as np
import pytest

from scripts.loro_cv import run_checked, validate_predictions, write_fold
from scripts.import_scripted_capture import read_spawn_offsets, stage, preflight
from ml.aerial_features.hercules_fixture import make_hercules_fixture


def test_failed_command_preserves_log_and_stops(tmp_path):
    log = tmp_path / 'failed.log'
    with pytest.raises(RuntimeError, match='command failed'):
        run_checked([sys.executable, '-c', "print('intentional fixture failure'); raise SystemExit(7)"], log)
    assert 'intentional fixture failure' in log.read_text()


@pytest.mark.parametrize('records', [
    [], [{'patch_id': 'wrong', 'target': 1, 'model': 1}],
    [{'patch_id': 'a', 'target': 1, 'model': float('nan')}],
    [{'patch_id': 'a', 'target': 2, 'model': 1}],
    [{'patch_id': 'a', 'target': 1, 'model': 1}] * 2,
])
def test_reject_incomplete_or_corrupted_predictions(records):
    with pytest.raises(ValueError):
        validate_predictions(records, [{'patch_id': 'a', 'Mz': 1}], 'model', 'Mz')


def test_valid_reordered_predictions():
    p, a = validate_predictions([{'patch_id': 'b', 'target': 2, 'model': 3},
                                 {'patch_id': 'a', 'target': 1, 'model': 4}],
                                [{'patch_id': 'a', 'Mz': 1}, {'patch_id': 'b', 'Mz': 2}], 'model', 'Mz')
    assert p == [3, 4] and a == [2, 1]


def test_never_overwrite_existing_fold(tmp_path):
    dst = tmp_path / 'fold'; dst.mkdir(); evidence = dst / 'evidence.txt'; evidence.write_text('retain')
    with pytest.raises(FileExistsError):
        write_fold(tmp_path / 'missing', dst, 'a', 'b')
    assert evidence.read_text() == 'retain'


def test_site_leakage_rejected(tmp_path):
    src = tmp_path / 'src'; src.mkdir(); (src / 'patches').mkdir()
    rows = [dict(run_id=r, site_id='same_site', patch_id=r, source_image_sha256=r,
                 domain='fixture') for r in 'abc']
    (src / 'dataset.json').write_text(json.dumps({'samples': rows}))
    with pytest.raises(ValueError, match='site_id crosses'):
        write_fold(src, tmp_path / 'fold', 'a', 'b')


def test_stage_uses_explicit_historical_settings(tmp_path):
    raw = make_hercules_fixture(tmp_path / 'fixture_raw')
    config = tmp_path / 'settings.json'
    config.write_text(json.dumps({'Vehicles': {'Husky1': {'X': 8}, 'Drone1': {'X': 11, 'Z': -1}}}))
    staged = tmp_path / 'stage'
    report = stage(raw, staged, 0, 'Husky1', 'Drone1', 'rgb_stereo_right', config)
    assert report['spawn_offsets_ned']['Drone1'] == [11, 0, -1]
    assert np.loadtxt(staged / 'Drone1/pose_world_frame.txt')[0, 1] == 11
    assert (staged / 'capture_settings.json').read_bytes() == config.read_bytes()
    with pytest.raises(SystemExit, match='not found'):
        read_spawn_offsets(['Drone1'], tmp_path / 'missing.json')


def test_pose_dropout_reported_without_modifying_fixture(tmp_path):
    raw = make_hercules_fixture(tmp_path / 'fixture_raw')
    pose = raw / 'Husky1/pose_world_frame.txt'
    rows = np.loadtxt(pose); rows = rows[(rows[:, 0] < 2) | (rows[:, 0] > 3)]
    np.savetxt(pose, rows); before = pose.read_bytes()
    report = preflight(raw, 'Husky1', [1, 20], 32, .3)
    assert report['pose_continuity']['gaps_over_limit'] == 1
    assert report['clock_mapping_verified'] is False
    assert pose.read_bytes() == before


def test_scripted_import_does_not_certify_unknown_clock(tmp_path, monkeypatch):
    from scripts import import_scripted_capture as adapter
    raw = make_hercules_fixture(tmp_path / 'fixture_raw')
    (raw / 'metadata.json').write_text(json.dumps({'ground_ned_z': 0}))
    root = Path(__file__).resolve().parents[2]
    settings = root / 'simulation/hercules/uav_husky/config/pilot_leader_follower.json'
    out = tmp_path / 'converted'
    monkeypatch.setattr(sys, 'argv', ['import_scripted_capture', str(raw), str(tmp_path/'staged'), str(out),
                        '--capture-settings', str(settings), '--drone-image-subdir', 'rgb_stereo_right',
                        '--run-id', 'fixture_run', '--site-id', 'fixture_site', '--split', 'train'])
    adapter.main()
    manifest = json.loads((out/'run_manifest.json').read_text())
    assert manifest['clock_mapping_verified'] is False
    assert 'UNVERIFIED' in (out/'clock_reference.txt').read_text()
    from ml.aerial_features.pipeline import build
    with pytest.raises(ValueError, match='clock mapping'):
        build(out/'config.json', tmp_path/'dataset')


def test_isolated_imu_gap_blocks_run_unless_per_window_policy(tmp_path):
    """2026-10-02: an isolated IMU gap blocks the whole run by default; with --imu-gaps-per-window it is a warning
    (window_labels still rejects every window that spans the gap). The fixture file is not modified."""
    raw = make_hercules_fixture(tmp_path / 'fixture_raw')
    imu = raw / 'Husky1/imu.txt'
    rows = np.loadtxt(imu); rows = rows[(rows[:, 0] < 2.0) | (rows[:, 0] > 2.2)]
    np.savetxt(imu, rows); before = imu.read_bytes()
    strict = preflight(raw, 'Husky1', [1, 20], 32, .3)
    assert any('jitter' in b for b in strict['blockers'])
    per_window = preflight(raw, 'Husky1', [1, 20], 32, .3, imu_gaps_per_window=True)
    assert not any('jitter' in b for b in per_window['blockers'])
    assert any('per-window policy' in w for w in per_window['warnings'])
    assert imu.read_bytes() == before
