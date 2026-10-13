"""Synthetic unit fixtures only; never terrain research evidence."""
import numpy as np
import pytest

from ml.terrain_costs.windows import interval_indices, interval_labels
from ml.terrain_costs.labels import compute_mz, compute_momega


def test_explicit_endpoints_do_not_shift_under_variable_speed():
    # Fixture: accelerating motion x=t^2. Spatial centre time != endpoint time midpoint.
    t = np.arange(0, 4, .02)
    start, end, spatial_time = 1., 2., np.sqrt(2.5)
    az = np.sin(2*np.pi*7*t) * (1+t)
    gx, gy = t*t, .2*t
    out = interval_labels(az, gx, gy, t, start, end, 50.)
    m = (t >= start) & (t <= end)
    assert out['Mz'] == pytest.approx(compute_mz(az[m], t[m], 50, .5, freq_band=(1,20), smooth=False))
    assert out['Momega'] == pytest.approx(compute_momega(gx[m], gy[m], t[m], .5, smooth=False))
    old = compute_momega(gx, gy, t, .5, [spatial_time], smooth=False)[0]
    assert abs(out['Momega'] - old) > .1
    assert out['imu_center_t'] == 1.5


@pytest.mark.parametrize('t,start,end', [
    (np.r_[np.arange(0,1,.02),np.arange(1.1,2,.02)], .5, 1.5),
    (np.arange(0,2,.02), -.1, .5),
    (np.arange(0,2,.02), 1.5, 2.1),
    (np.array([0.,.1,.1,.2]), 0., .2),
])
def test_missing_or_gapped_sensor_intervals_fail(t,start,end):
    with pytest.raises(ValueError):
        interval_indices(t,start,end)


def test_unsupported_band_fails():
    t=np.arange(0,2,.02)
    with pytest.raises(ValueError, match='Nyquist'):
        interval_labels(t,t,t,t,.2,1.5,50,band=(1,30))


def test_image_time_uses_spatial_center_and_preserves_legacy_labels():
    from scripts.field.label_times import image_center_time
    row=dict(t_start='1.0',t_end='2.0')
    assert image_center_time(row)==1.5
    row['spatial_center_t']=str(np.sqrt(2.5))
    assert image_center_time(row)==pytest.approx(np.sqrt(2.5))
    row['spatial_center_t']='3.0'
    with pytest.raises(ValueError): image_center_time(row)


def test_gpu_labels_match_reference_with_odd_even_sample_counts():
    torch=pytest.importorskip('torch')
    if not torch.cuda.is_available(): pytest.skip('CUDA unavailable')
    from scripts.field.jackal_patch_study import gpu_labels
    t=np.arange(0,6,.02)
    im=dict(t=t,az=np.sin(2*np.pi*7*t)*(1+t),gx=np.cos(3*t),gy=np.sin(2*t))
    windows=[(.205,1.105),(.205,1.125),(.405,3.125)]
    actual=gpu_labels(im,windows,torch)
    for (a,b),out in zip(windows,actual):
        ref=interval_labels(im['az'],im['gx'],im['gy'],t,a,b,50.)
        assert out['Mz']==pytest.approx(ref['Mz'],rel=1e-10,abs=1e-10)
        assert out['Momega']==pytest.approx(ref['Momega'],rel=1e-10)


def test_source_frames_never_cross_spatial_roles():
    from scripts.field.jackal_patch_study import spatial_roles
    rows=[dict(patch_id=str(i),recording='s3r1',xy_yaw=[i*20+10,10,0],source_frames=['shared']) for i in range(15)]
    kept,_=spatial_roles(rows)
    assert len({r['split'] for r in kept})==1


def test_front_warp_and_perspective_mask_share_ground_polygon():
    torch=pytest.importorskip('torch')
    if not torch.cuda.is_available(): pytest.skip('CUDA unavailable')
    from scripts.field.jackal_patch_study import front_images
    image=np.ones((100,100,3),np.uint8)*255
    y,x=np.meshgrid(np.linspace(20,80,128),np.linspace(0,1,128),indexing='ij')
    left=40-(y-20)/3; width=20+2*(y-20)/3
    uv=np.stack([left+x*width,y],-1)
    bev,pers=front_images(image,uv,torch)
    assert torch.allclose(bev,torch.ones_like(bev))
    assert float(pers[:,0,0].mean())<.6  # outside trapezoid replaced by neutral RGB
    assert float(pers[:,64,64].min())>.99
