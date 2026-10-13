"""Synthetic safety fixtures only; no robot, simulator or research outputs."""
import numpy as np
import pytest
from ml.costmap import multiobjective as mo
from ml.costmap.costmap import path_profile


def layers():
    return mo.CostLayers(1., np.ones((3, 3)), np.zeros((3, 3), bool),
                         clearance_m=np.full((3, 3), 2.), tilt_deg=np.zeros((3, 3)))


def test_exact_tip_angle_rejected():
    x = layers(); x.tilt_deg[0, 1] = mo.Safety().theta_tip_deg
    assert not mo.cell_cost(x, mo.Weights(), mo.Safety())[2][0, 1]


def test_missing_default_safety_layers_rejected():
    x = mo.CostLayers(1., np.ones((3, 3)), np.zeros((3, 3), bool))
    with pytest.raises(ValueError, match='missing|required'):
        mo.score_path([(0, 0), (0, 1)], x, mo.Weights(), mo.Safety())


@pytest.mark.parametrize('bad', [np.nan, np.inf, -1.])
def test_invalid_prediction_rejected_before_scoring(bad):
    x = layers(); x.vibration[0, 1] = bad
    with pytest.raises(ValueError):
        mo.score_path([(0, 0), (0, 1)], x, mo.Weights(), mo.Safety())


def test_collision_rejected_before_geometry_is_called():
    x = layers(); x.blocked[0, 1] = True
    class Geometry:
        def predict(self, path):
            pytest.fail('unsafe route reached scoring')
    with pytest.raises(ValueError):
        mo.score_path([(0, 0), (0, 1)], x, mo.Weights(), mo.Safety(), Geometry())


@pytest.mark.parametrize('path', [[], [(0, 0), (-1, 1)], [(0, 0), (3, 1)], [(0, 0), (0, 2)]])
def test_invalid_path_rejected(path):
    with pytest.raises(ValueError):
        mo.score_path(path, layers(), mo.Weights(), mo.Safety())


def test_empty_profile_not_zero_cost():
    with pytest.raises(ValueError):
        path_profile([], np.ones((3, 3)), 1.)


@pytest.mark.parametrize('goal', [(0, 1), (0, 2), (3, 0)])
def test_exact_endpoint_and_incomplete_path(goal):
    from ml.costmap.feasibility import validate_path_feasibility
    result = validate_path_feasibility([(0, 0), (0, 1)], np.ones((3, 3)), expected_start=(0, 0), expected_goal=goal)
    assert result.is_feasible == (goal == (0, 1))


@pytest.mark.parametrize('value', [np.nan, np.inf])
def test_exact_unknown_endpoint(value):
    from ml.costmap.feasibility import validate_path_feasibility
    cost = np.ones((3, 3)); cost[0, 1] = value
    assert not validate_path_feasibility([(0, 0), (0, 1)], cost).is_feasible


def test_registration_export_block():
    from ml.costmap.feasibility import require_global_registration
    for status in ('global_unverified', 'local_verified', None):
        with pytest.raises(ValueError):
            require_global_registration(status)
    require_global_registration('global_validated')


def test_stall_and_missing_required_prediction():
    from ml.costmap.feasibility import validate_path_feasibility
    p = [(0, 0), (0, 1)]; cost = np.ones((3, 3))
    assert not validate_path_feasibility(p, cost, required_layers=('speed_ratio',)).is_feasible
    result = validate_path_feasibility(p, cost, layers={'stall': np.ones((3, 3), bool)})
    assert not result.is_feasible and result.stall_detected


@pytest.mark.parametrize('outside', [False, True])
def test_unknown_ground_cannot_be_flat_safe(outside):
    from ml.trajectory.geometry import HeightMap, ground_attitude
    from ml.costmap.costmap import Grid
    grid = Grid(0, 0, 3, 3, 1.)
    z = np.full(grid.shape, np.nan)
    hmap = HeightMap(grid, z, z, np.zeros(grid.shape, bool), 'fixture')
    with pytest.raises(ValueError, match='unknown|outside'):
        ground_attitude(hmap, 9. if outside else .5, .5, 0.)


@pytest.mark.parametrize('clearance', [float('nan'), float('inf'), 0.])
def test_invalid_geometry_clearance_rejected(clearance):
    from ml.costmap.costmap import Grid
    class Geometry:
        name = 'fixture'
        def predict(self, path):
            return dict(area_m2=1., d_min_m=clearance)
    with pytest.raises(ValueError):
        mo.score_path([(0, 0), (0, 1)], layers(), mo.Weights(), mo.Safety(), Geometry(), Grid(0,0,3,3,1.))


def test_missing_required_area_prediction_rejected():
    with pytest.raises(ValueError, match='area|geometry'):
        mo.score_path([(0,0),(0,1)], layers(), mo.Weights(w_A=1.), mo.Safety())


def test_sampled_line_checks_intermediate_unknown_cell():
    from ml.costmap.feasibility import validate_sampled_line
    cost = np.zeros((3,3)); cost[0,1] = np.nan
    r = validate_sampled_line([(0,0),(0,2)], cost)
    assert not r.is_feasible and r.contains_nan


def test_sampled_line_never_clamps_endpoints():
    from ml.costmap.feasibility import validate_sampled_line
    r = validate_sampled_line([(0,0),(0,3)], np.zeros((3,3)))
    assert not r.is_feasible and r.out_of_bounds


def simulation_transit_planner(tmp_path, clearance):
    # Load pure Planner/seg_dist AST only: never import/connect the simulator client.
    import ast, heapq, math
    from pathlib import Path
    from ml.costmap.feasibility import validate_path_feasibility, require_feasible
    source = Path(__file__).resolve().parents[2]/'scripts/run_route_session.py'
    tree = ast.parse(source.read_text())
    tree.body = [n for n in tree.body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in ('Planner','seg_dist')]
    ns = dict(np=np,math=math,heapq=heapq, BERM=((100.,100.),(110.,110.),1.),
              validate_path_feasibility=validate_path_feasibility,require_feasible=require_feasible)
    exec(compile(tree,str(source),'exec'),ns)
    out=tmp_path/'fixture_grid.npz'
    np.savez(out,north=np.array([2.,1.,0.]),east=np.array([0.,1.,2.]),clearance=clearance)
    return ns['Planner'](out,clearance=1.,step=1)


def test_sim_transit_never_clears_unsafe_endpoints(tmp_path):
    c=np.full((3,3),2.);c[0,0]=0.
    p=simulation_transit_planner(tmp_path,c)
    with pytest.raises(ValueError):p.plan((2.,0.),(0.,2.))


def test_sim_transit_unknown_blocked(tmp_path):
    c=np.full((3,3),2.);c[0,0]=np.nan
    p=simulation_transit_planner(tmp_path,c)
    assert p.blocked[0,0]
