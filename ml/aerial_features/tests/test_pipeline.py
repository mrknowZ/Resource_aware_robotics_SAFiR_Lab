import copy
import json

import numpy as np
import pytest
from PIL import Image

from ml.aerial_features.fixture import make_fixture
from ml.aerial_features.pipeline import (aligned_patch, build, interpolate_pose,
                                         time_series, validate_splits, window_labels)


def test_pose_short_arc_and_bounds():
    p=np.array([[0,0,0,np.pi-0.1],[1,2,0,-np.pi+0.1]])
    assert np.allclose(interpolate_pose(p,0.5,1.1),[1,0,np.pi])
    for t,gap in [(-0.1,2),(1.1,2),(0.5,0.2)]:
        with pytest.raises(ValueError):interpolate_pose(p,t,gap)


@pytest.mark.parametrize('timestamps',[[0,0,1],[0,2,1],[0,float('nan'),1]])
def test_reject_bad_timeline(timestamps):
    with pytest.raises(ValueError):time_series([[t,0,0,0] for t in timestamps],4)


def test_projection_orientation_and_rejection():
    y,x=np.indices((100,100)); im=Image.fromarray(np.stack([x,y,x*0],axis=2).astype('uint8'))
    h=[[10,0,50],[0,-10,50],[0,0,1]]
    a=np.array(aligned_patch(im,h,[0,0,0],2,20))
    assert a[0,10,0]>a[-1,10,0]  # top is robot forward (+world X)
    assert a[10,0,1]<a[10,-1,1]  # left is +world Y, which is image up
    with pytest.raises(ValueError):aligned_patch(im,h,[100,0,0],2,20)
    with pytest.raises(ValueError):aligned_patch(im,np.zeros((3,3)),[0,0,0],2,20)


def signal(fs=100):
    t=np.arange(501)/fs
    return np.column_stack([t,9.81+np.sin(2*np.pi*5*t),np.ones(len(t))*0.3,np.ones(len(t))*0.4])


def test_label_scale_and_nyquist_rejection():
    labels=window_labels(signal(),2,1,[1,20],0.01,32)
    assert labels['Mz']==pytest.approx(np.log1p(0.5),rel=0.05)
    assert labels['Momega']==pytest.approx(0.5)
    with pytest.raises(ValueError,match='sampling support'):window_labels(signal(50),2,1,[1,30],0.01,32)


def test_reject_missing_irregular_and_short_windows():
    for a,t,alpha in [(signal(),0,1),(np.delete(signal(),200,axis=0),2,1),(signal(),2,0.1)]:
        with pytest.raises(ValueError):window_labels(a,t,alpha,[1,20],0.01,32)


def test_split_leakage():
    a={'site_id':'a','run_id':'r','patch_id':'p','source_image_sha256':'x','domain':'real','split':'train'}
    b={'site_id':'b','run_id':'s','patch_id':'q','source_image_sha256':'y','domain':'real','split':'test'}
    validate_splits([a,b])
    for key in ['site_id','run_id','patch_id','source_image_sha256']:
        c=dict(b);c[key]=a[key]
        with pytest.raises(ValueError):validate_splits([a,c])
    b['domain']='synthetic'
    with pytest.raises(ValueError):validate_splits([a,b])


def test_fixture_end_to_end_reproducible(tmp_path):
    cfg=make_fixture(tmp_path/'source')
    a=build(cfg,tmp_path/'one');b=build(cfg,tmp_path/'two')
    assert a==b
    assert min(a['split_counts'].values())>=2
    assert a['domain']=='fixture' and a['rejected']
    assert all(r['alpha_s']>0 and r['sample_rate_hz']==pytest.approx(100) for r in a['samples'])
    with pytest.raises(FileExistsError):build(cfg,tmp_path/'one')


def test_unverified_calibration_rejected(tmp_path):
    cfg=make_fixture(tmp_path/'source');p=cfg.parent/'train/run.json'
    data=json.loads(p.read_text());data['calibration_verified']=False;p.write_text(json.dumps(data))
    with pytest.raises(ValueError,match='unverified'):build(cfg,tmp_path/'output')


def test_stationary_data_cannot_generate_dataset(tmp_path):
    cfg=make_fixture(tmp_path/'source')
    for split in ['train','val','test']:
        p=cfg.parent/split/'poses.csv'
        t=np.linspace(0,8,41)
        p.write_text('t,x,y,yaw\n'+''.join(f'{v},0,0,0\n' for v in t))
    data=build(cfg,tmp_path/'output')
    assert data['status']=='no_valid_samples'


def test_clock_offset_and_stale_images_are_rejected(tmp_path):
    cfg=make_fixture(tmp_path/'source')
    for split in ['train','val','test']:
        p=cfg.parent/split/'run.json'
        m=json.loads(p.read_text());m['image_clock']['offset_s']=100
        p.write_text(json.dumps(m))
    data=build(cfg,tmp_path/'output')
    assert data['status']=='no_valid_samples'
    assert any('image association' in r['reason'] for r in data['rejected'])


def test_gap_during_travel_window_rejected(tmp_path):
    cfg=make_fixture(tmp_path/'source')
    for split in ['train','val','test']:
        p=cfg.parent/split/'poses.csv'
        lines=p.read_text().splitlines()
        p.write_text('\n'.join([lines[0]]+[line for line in lines[1:] if not 2 < float(line.split(',')[0]) < 6])+'\n')
    data=build(cfg,tmp_path/'output')
    assert any('pose gap' in r['reason'] or 'travel window' in r['reason'] for r in data['rejected'])


def test_view_ranking_projects_xy_not_yx(tmp_path):
    """Analytic fixture: two views both cover the patch, only one is at nadir."""
    config = make_fixture(tmp_path/'fixture_source')
    cfg = json.loads(config.read_text())
    cfg.update(max_image_lead_s=8., min_image_lead_s=0.)
    cfg['runs'] = cfg['runs'][:1]  # Ranking fixture only, not a training/split test.
    config.write_text(json.dumps(cfg))
    for split in ['train', 'val', 'test']:
        path = config.parent/split/'run.json'
        manifest = json.loads(path.read_text())
        # Robot is at (x,0) with x>0. The wrong view is centered at (0,4).
        # All frames have identical pixel dimensions; colors identify the view.
        Image.new('RGB', (128,128), (255,0,0)).save(path.parent/'wrong.png')
        Image.new('RGB', (128,128), (0,255,0)).save(path.parent/'right.png')
        manifest['images'] = [
            {'t':0., 'path':'wrong.png', 'image_size_px':[128,128],
             'world_to_pixel':[[5.,0.,64.],[0.,-5.,84.],[0.,0.,1.]]},
            {'t':0., 'path':'right.png', 'image_size_px':[128,128],
             'world_to_pixel':[[5.,0.,44.],[0.,-5.,64.],[0.,0.,1.]]}]
        path.write_text(json.dumps(manifest))
    output = tmp_path/'fixture_output'
    data = build(config, output)
    assert data['domain'] == 'fixture' and data['samples']
    for row in data['samples']:
        pixel = np.asarray(Image.open(output/row['image']))[32,32]
        assert pixel[1] > 250 and pixel[0] == 0


# --- 2026-10-02 (paper completion W2): Mp_sim proxy, multi-view, minimum label window ---------------------------
def _add_control(config, t_end=8.0, throttle=0.5, speed=1.0):
    for split in ['train', 'val', 'test']:
        d = config.parent/split
        t = np.arange(0, t_end + 1e-9, 0.05)
        (d/'control.csv').write_text('t,throttle,speed\n' + ''.join(f'{v:.6f},{throttle},{speed}\n' for v in t))
        m = json.loads((d/'run.json').read_text()); m['control_csv'] = 'control.csv'
        (d/'run.json').write_text(json.dumps(m))


def test_mp_sim_constant_control_gives_known_value(tmp_path):
    cfg = make_fixture(tmp_path/'source'); _add_control(cfg)
    data = build(cfg, tmp_path/'out')
    assert data['samples'] and data['n_with_Mp_sim'] == len(data['samples'])
    for r in data['samples']:   # throttle 0.5 * speed 1.0 * window 2*alpha (= patch 2 m / 1 m/s)
        assert r['Mp_sim'] == pytest.approx(0.5*1.0*2*r['alpha_s'], rel=1e-6)


def test_mp_sim_absent_without_control_log(tmp_path):
    data = build(make_fixture(tmp_path/'source'), tmp_path/'out')
    assert data['samples'] and data['n_with_Mp_sim'] == 0
    assert all('Mp_sim' not in r for r in data['samples'])


def test_mp_sim_absent_where_log_does_not_cover_window(tmp_path):
    cfg = make_fixture(tmp_path/'source'); _add_control(cfg, t_end=4.0)
    data = build(cfg, tmp_path/'out')
    have = [r for r in data['samples'] if 'Mp_sim' in r]
    miss = [r for r in data['samples'] if 'Mp_sim' not in r]
    assert have and miss
    assert all(r['t'] + r['alpha_s'] <= 4.0 for r in have)
    assert all(r['Mp_sim_absent'] for r in miss)


def test_multi_view_lists_every_valid_view(tmp_path):
    config = make_fixture(tmp_path/'source')
    cfg = json.loads(config.read_text()); cfg.update(max_image_lead_s=3., min_image_lead_s=0., multi_view=True)
    config.write_text(json.dumps(cfg))
    data = build(config, tmp_path/'out')
    assert data['samples']
    for r in data['samples']:
        assert len(r['views']) > 1
        assert sum(v['best'] for v in r['views']) == 1
        assert [v['image'] for v in r['views'] if v['best']] == [r['image']]
        assert all((tmp_path/'out'/v['image']).exists() for v in r['views'])
        assert all(0. <= v['image_lead_s'] <= 3. for v in r['views'])


def test_min_label_window(tmp_path):
    config = make_fixture(tmp_path/'source')
    cfg = json.loads(config.read_text()); cfg['min_label_window_s'] = 3.0; config.write_text(json.dumps(cfg))
    data = build(config, tmp_path/'out')
    assert data['samples'] and all(r['label_window_s'] == pytest.approx(3.0) for r in data['samples'])
    assert any('DEVIATION' in a for a in data['adaptations'])
