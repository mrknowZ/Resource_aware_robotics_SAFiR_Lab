"""Explicit analytic fixtures; these are not field or simulator results."""
import numpy as np
import pytest
from terrain_geometry.core import Parameters, estimate, transform


def surface(grade=0):
    # Four actual distinct XYZ samples per grid cell, centered symmetrically.
    a = []
    for x in np.arange(-3.8,4,.4):
        for y in np.arange(-3.8,4,.4):
            for dx,dy in [(-.05,-.05),(-.05,.05),(.05,-.05),(.05,.05)]:
                a.append([x+dx,y+dy,grade*(x+dx)])
    return np.array(a)


def test_flat_surface_and_unknown():
    g = estimate(surface(),[0,0])
    assert (g['cost'] == 0).sum() > 100
    assert (g['cost'] == -1).sum() > 100
    assert np.nanmax(g['slope_deg']) < 1e-8


def test_known_ramp_measures_grade_and_threshold():
    for deg in (10,30):
        g = estimate(surface(np.tan(np.radians(deg))),[0,0])
        assert np.nanmedian(g['slope_deg']) == pytest.approx(deg,abs=.01)
        known = g['cost'][g['cost']>=0]
        assert (known == 100).all() if deg==30 else (known < 100).all()


def test_vertical_obstacle_and_step_are_hazardous():
    a = surface(); obstacle = np.array([[.2,.2,z] for z in np.linspace(0,1,30)])
    g = estimate(np.vstack((a,obstacle)),[0,0])
    assert np.nanmax(g['obstacle_height']) >= .99
    assert (g['cost']==100).any()
    a[a[:,0]>.0,2] += .5
    g = estimate(a,[0,0])
    assert (g['cost']==100).any()


def test_collinear_sparse_and_nonfinite_are_unknown():
    a = np.array([[x,0,0] for x in np.linspace(-3,3,300)])
    a = np.vstack((a,[np.nan,0,0],[0,np.inf,1]))
    assert (estimate(a,[0,0])['cost']==-1).all()
    assert (estimate([], [0,0])['cost']==-1).all()


def test_transform_rotation_and_translation():
    q = [0,0,np.sin(np.pi/4),np.cos(np.pi/4)]
    assert transform([[1,0,0]],[2,3,4],q)[0] == pytest.approx([2,4,4])
    with pytest.raises(ValueError): transform([[1,0,0]],[0,0,0],[0,0,0,0])


def test_invalid_parameters_and_bounds():
    with pytest.raises(ValueError): Parameters(resolution=0)
    with pytest.raises(ValueError): Parameters(width_m=10000)
    with pytest.raises(ValueError): estimate([], [np.nan,0])
