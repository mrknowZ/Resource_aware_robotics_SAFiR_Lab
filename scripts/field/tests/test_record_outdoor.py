"""Explicit synthetic fixtures for passive recorder logic; never field evidence."""
import copy
import json
from pathlib import Path
import signal
import sqlite3
import sys
from types import SimpleNamespace as NS

import pytest

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from scripts.field.record_outdoor import (DEFAULT_CONFIG, Samples, assess, audit_bag,
                                         load_config, main, recorder_command, record_process,
                                         select_topics, write_json)


def config():
    return load_config(DEFAULT_CONFIG)


def fixture_selection(cfg):
    return {r: dict(s, topic=s['candidates'][0]) for r, s in cfg['topics'].items()}


def fixture_reports(cfg):
    reports = {}
    for role, spec in cfg['topics'].items():
        hz = max(50, spec['min_hz'])
        reports[role] = {'count': 501, 'invalid_messages':0, 'decode_errors':0,
                         'median_hz':hz, 'mean_hz':hz, 'nonincreasing':0,
                         'max_gap_s':1/hz, 'receipt_first_s':100., 'receipt_last_s':110.,
                         'tf_parents':{}, 'frames':['camera'], 'details':{'width':640,'height':480},
                         'invalid_gnss_fixes':0}
    return reports


def test_default_namespace_types_and_required_data():
    cfg = config()
    assert cfg['namespace'] == '/j100_0751'
    assert all(p.startswith('/j100_0751/') for s in cfg['topics'].values() for p in s['candidates'])
    assert all(cfg['topics'][r]['required'] for r in ['imu','odom','rgb','rgb_info','points','tf_static','depth'])
    assert cfg['topics']['gnss']['candidates'] == ['/j100_0751/sensors/gps_0/fix']


def test_tf_only_discovery_is_blocked_and_never_falls_back():
    cfg = config()
    selected, errors = select_topics(cfg, {'/tf_static':['tf2_msgs/msg/TFMessage']})
    assert not selected
    assert any('imu: missing' in x for x in errors)


def test_wrong_type_and_ambiguous_camera_block():
    cfg = config()
    graph = {s['candidates'][0]:[s['type']] for s in cfg['topics'].values()}
    graph[cfg['topics']['imu']['candidates'][0]] = ['std_msgs/msg/String']
    graph[cfg['topics']['rgb']['candidates'][1]] = ['sensor_msgs/msg/Image']
    _, errors = select_topics(cfg, graph)
    assert any('imu:' in x for x in errors) and any('rgb: ambiguous' in x for x in errors)


def test_fifty_hz_capture_is_not_a_thirty_hz_label_pass():
    cfg = config()
    cfg['label_band_hz'] = [1.0, 30.0]  # explicit unsupported-band fixture, independent of current defaults
    report = assess(cfg, fixture_selection(cfg), fixture_reports(cfg))
    assert report['status'] == 'capture_checks_passed'
    assert not report['research_ready'] and not report['imu_nyquist_check_only']
    assert any('Mz' in x for x in report['warnings'])


def test_supported_band_does_not_claim_research_readiness():
    cfg = config()
    report = assess(cfg, fixture_selection(cfg), fixture_reports(cfg))
    assert report['imu_nyquist_check_only']
    assert not report['research_ready']


@pytest.mark.parametrize('failure',['empty','corrupt','gap','early_stop','tf','camera'])
def test_rejects_recording_failures(failure):
    cfg = config(); reports = fixture_reports(cfg)
    if failure == 'empty': reports['imu']['count'] = 0
    if failure == 'corrupt': reports['rgb']['decode_errors'] = 1
    if failure == 'gap': reports['imu']['max_gap_s'] = 1.
    if failure == 'early_stop': reports['points']['receipt_last_s'] = 103.
    if failure == 'tf':
        reports['tf']['tf_parents'] = {'imu':['odom']}
        reports['tf_static']['tf_parents'] = {'imu':['base']}
    if failure == 'camera': reports['rgb_info']['details']['width'] = 1280
    assert assess(cfg, fixture_selection(cfg), reports)['status'] == 'blocked'


def test_argv_preserves_spaces_without_shell_eval(tmp_path):
    cfg = config(); chosen = fixture_selection(cfg)
    path = tmp_path/'folder with spaces'/'bag'
    cmd = recorder_command(path, tmp_path/'qos.yaml', chosen)
    assert cmd[cmd.index('-o')+1] == str(path)
    assert '--all' not in cmd and '-a' not in cmd
    assert '/j100_0751/sensors/imu_0/data' in cmd


def test_report_never_overwrites_evidence(tmp_path):
    p = tmp_path/'fixture.json'
    write_json(p, {'domain':'fixture'})
    with pytest.raises(FileExistsError): write_json(p, {})
    assert json.loads(p.read_text()) == {'domain':'fixture'}


def test_samples_detect_invalid_imu_and_timing():
    def imu(t):
        return NS(header=NS(stamp=NS(sec=t,nanosec=0),frame_id='imu'),
                  linear_acceleration=NS(x=0.,y=0.,z=9.81),angular_velocity=NS(x=0.,y=0.,z=0.),
                  linear_acceleration_covariance=[0.]*9, angular_velocity_covariance=[0.]*9)
    s = Samples(); a = imu(1)
    s.add(a, 'sensor_msgs/msg/Imu', 1.)
    a.angular_velocity.x = float('nan')
    s.add(a, 'sensor_msgs/msg/Imu', 2.)
    r = s.report()
    assert r['invalid_messages'] == 1 and r['nonincreasing'] == 1
    json.dumps(r, allow_nan=False)


def test_fixture_sqlite_is_decoded_offline_and_missing_streams_rejected(tmp_path):
    pytest.importorskip('rclpy.serialization')
    from rclpy.serialization import serialize_message
    from tf2_msgs.msg import TFMessage
    from geometry_msgs.msg import TransformStamped
    cfg = config(); selected = fixture_selection(cfg)
    bag = tmp_path/'fixture_bag'; bag.mkdir()
    tr = TransformStamped(); tr.header.frame_id='base'; tr.child_frame_id='imu'; tr.transform.rotation.w=1.
    msg = TFMessage(transforms=[tr])
    with sqlite3.connect(bag/'fixture_0.db3') as db:
        db.executescript('CREATE TABLE topics(id INTEGER,name TEXT,type TEXT); CREATE TABLE messages(id INTEGER,topic_id INTEGER,timestamp INTEGER,data BLOB);')
        db.execute('INSERT INTO topics VALUES(1,?,?)',(selected['tf_static']['topic'],selected['tf_static']['type']))
        db.execute('INSERT INTO messages VALUES(1,1,1000000000,?)',(serialize_message(msg),))
    (bag/'metadata.yaml').write_text(json.dumps({'rosbag2_bagfile_information':
        {'message_count':1, 'relative_file_paths':['fixture_0.db3']}}))
    r = audit_bag(bag,cfg,selected)
    assert r['status'] == 'blocked' and r['streams']['tf_static']['count'] == 1
    assert any('imu: insufficient' in e for e in r['errors'])
    assert r['bag_sha256']
    assert r['all_recorded_topic_counts'][selected['tf_static']['topic']] == 1
    (bag/'metadata.yaml').write_text(json.dumps({'rosbag2_bagfile_information':
        {'message_count':100, 'relative_file_paths':['fixture_0.db3']}}))
    assert any('metadata count' in e for e in audit_bag(bag,cfg,selected)['errors'])


def test_recorder_gracefully_stops_only_its_child(tmp_path):
    # A subprocess fixture that never imports ROS or connects to any robot.
    script = tmp_path/'fixture_recorder.py'
    script.write_text('import signal,time,sys\nsignal.signal(signal.SIGINT,lambda *a: sys.exit(0))\nwhile True: time.sleep(.01)\n')
    outcome = record_process([sys.executable,str(script)],tmp_path/'fixture.log',.5,tmp_path,.000001)
    assert outcome['stop_reason'] == 'duration_reached' and outcome['returncode'] == 0


def test_describe_is_offline(capsys):
    assert main(['describe']) == 0
    assert json.loads(capsys.readouterr().out)['namespace'] == '/j100_0751'


def test_blocked_preflight_cannot_start_recorder(tmp_path, monkeypatch):
    import scripts.field.record_outdoor as recorder
    monkeypatch.setenv('ROS_DISTRO','humble')
    monkeypatch.setattr(recorder.shutil,'which',lambda _: '/fixture/ros2')
    monkeypatch.setattr(recorder.shutil,'disk_usage',lambda _: NS(free=100*1024**3))
    cfg = config()
    report = assess(cfg,{}, {}, ['fixture: no live robot'])
    monkeypatch.setattr(recorder,'live_probe',lambda *a: ({},report))
    def forbidden(*a, **kw):
        pytest.fail('blocked preflight attempted to start recording')
    monkeypatch.setattr(recorder,'record_process',forbidden)
    assert main(['record','--output-base',str(tmp_path),'--scenario','fixture_only']) == 2
    session = next(tmp_path.iterdir())
    assert (session/'preflight.json').exists() and not (session/'bag').exists()
    assert not (session/'command.json').exists()


def test_battery_empty_frame_is_valid_but_bad_calibration_is_not():
    header = NS(stamp=NS(sec=1,nanosec=0),frame_id='')
    s = Samples()
    s.add(NS(header=header,voltage=25.,current=float('nan')), 'sensor_msgs/msg/BatteryState',1.)
    assert s.report()['invalid_messages'] == 0
    json.dumps(s.report(),allow_nan=False)
    s = Samples();header.frame_id='camera'
    s.add(NS(header=header,width=640,height=480,k=[float('nan')]*9,d=[],distortion_model='plumb_bob'),
          'sensor_msgs/msg/CameraInfo',1.)
    assert s.report()['invalid_messages'] == 1
    json.dumps(s.report(),allow_nan=False)
