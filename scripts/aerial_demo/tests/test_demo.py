import importlib.util
from pathlib import Path
from types import SimpleNamespace
import numpy as np
import pytest

ROOT=Path(__file__).resolve().parents[1]
def module(name):
    spec=importlib.util.spec_from_file_location(name, ROOT/(name+'.py'))
    mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
    return mod
capture=module('capture_rgb');rep=module('represent')

def test_bgr_padding():
    msg=SimpleNamespace(encoding='bgr8',width=1,height=2,step=4,data=bytes([1,2,3,0,4,5,6,0]))
    assert np.asarray(capture.decode_rgb(msg)).tolist()==[[[3,2,1]],[[6,5,4]]]

def test_bad_payload():
    with pytest.raises(ValueError):
        capture.decode_rgb(SimpleNamespace(encoding='rgb8',width=1,height=2,step=3,data=b''))

def test_groups_reproducible():
    x=np.array([[1,0],[.99,.01],[0,1],[.01,.99]],dtype=float)
    labels,_=rep.cluster(x,2)
    assert labels[0]==labels[1] and labels[2]==labels[3] and labels[0]!=labels[2]
    np.testing.assert_array_equal(labels,rep.cluster(x,2)[0])

def test_astar_avoids_expensive_shortcut():
    cost=np.zeros((3,5));cost[1,1:4]=1
    path,value=rep.astar(cost,(1,0),(1,4))
    assert path[0]==(1,0) and path[-1]==(1,4) and value==6
    assert all(cost[p]==0 for p in path)

def test_astar_invalid():
    with pytest.raises(ValueError):rep.astar(np.array([[np.nan]]),(0,0),(0,0))

def test_constant_pca_finite():
    rgb,*_=rep.pca_rgb(np.ones((10,4)))
    assert rgb.shape==(10,3) and np.isfinite(rgb).all()
