"""Analytic visualization fixtures, not field measurements."""
import numpy as np
from terrain_geometry.visualization import surface_mesh


def grid():
    return dict(elevation=np.array([[0.,.1],[0.,.1]]),cost=np.zeros((2,2),dtype=int),
                slope_deg=np.ones((2,2))*10,origin=np.zeros(2),resolution=1.)


def test_shared_corners_are_continuous_without_changing_costs():
    g=grid(); original={k: v.copy() for k,v in g.items() if isinstance(v,np.ndarray)}
    xyz, colors=surface_mesh(g)
    assert len(xyz)==24
    shared=xyz[(xyz[:,0]==1)&(xyz[:,1]==1),2]
    assert np.allclose(shared,.05)
    for k,v in original.items(): assert np.array_equal(g[k],v)


def test_unknown_holes_and_empty_mesh():
    g=grid();g['cost'][0,0]=-1
    xyz,_=surface_mesh(g);assert len(xyz)==18
    g['cost'][:]=-1
    assert surface_mesh(g)[0].shape==(0,3)


def test_hazard_and_step_are_not_blended_away():
    g=grid();g['cost'][:,1]=100;g['elevation'][:,1]=1.
    xyz,colors=surface_mesh(g)
    assert set(xyz[:,2])=={0.,1.}
    assert np.allclose(colors[xyz[:,2]==1],[.90,.12,.08,1.])


def test_height_colour_mode_runs_blue_low_to_red_high():
    g=grid();g['elevation']=np.array([[0.,0.],[2.,2.]]);g['cost'][:,1]=100
    xyz,colors=surface_mesh(g,edge_limit=5.,colour='height')
    low,high=colors[np.argmin(xyz[:,2])],colors[np.argmax(xyz[:,2])]
    assert low[2]>low[0] and high[0]>high[2]
    assert not np.allclose(colors[xyz[:,2]==xyz[:,2].max()],[.90,.12,.08,1.])


def test_subdivided_mesh_keeps_corners_and_cells():
    g=grid()
    xyz1,_=surface_mesh(g); xyz4,c4=surface_mesh(g,subdiv=4)
    assert len(xyz4)==16*len(xyz1)
    assert np.isclose(xyz4[:,2].min(),xyz1[:,2].min()) and np.isclose(xyz4[:,2].max(),xyz1[:,2].max())
    assert xyz4[:,0].min()==xyz1[:,0].min() and xyz4[:,0].max()==xyz1[:,0].max()
    g['cost'][0,0]=-1
    assert len(surface_mesh(g,subdiv=4)[0])==16*18          # unknown cell stays a hole
