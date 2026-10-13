"""Unit tests for ml/costmap/multiobjective.py.

All maps here are FIXTURES: small hand-built grids with known answers (domain: fixture). They test that the code does
what it says; they are not research data and no result is drawn from them.

Run: PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 .venv-terrain/bin/python -m pytest ml/costmap/test_multiobjective.py -q
"""
import math

import numpy as np
import pytest

from ml.costmap import multiobjective as mo
from ml.costmap.costmap import Grid, dijkstra, inflate

FIXTURE = 'fixture'  # every map below is synthetic

def valid_fixture_layers(**kw):
    """Explicit synthetic physical evidence; never fill missing layers in real data."""
    shape = np.shape(kw['vibration'])
    kw.setdefault('clearance_m', np.full(shape, 10.))
    kw.setdefault('tilt_deg', np.zeros(shape))
    return mo.CostLayers(**kw)



def fixture_layers(shape=(20, 30), seed=0, **kw):
    rng = np.random.default_rng(seed)
    vib = rng.uniform(0.1, 1.6, shape)
    blocked = np.zeros(shape, bool); blocked[5:15, 12] = True
    return valid_fixture_layers(cell_m=0.25, vibration=vib, blocked=blocked, labels={'domain': FIXTURE}, **kw)



@pytest.mark.parametrize('seed', range(5))
def test_special_case_reproduces_existing_dijkstra_exactly(seed):
    L = fixture_layers(seed=seed)
    old_path, old_cost = dijkstra(np.where(L.blocked, np.nan, L.vibration), (0, 0), (19, 29), 0.25, 0.1)
    path, cost = mo.plan(L, mo.Weights(w_T=0.1, w_M=1.0), mo.Safety(), (0, 0), (19, 29))
    assert path == old_path and cost == old_cost



@pytest.mark.parametrize('seed', range(5))
def test_astar_finds_the_same_optimal_cost(seed):
    blocked = fixture_layers(seed=seed).blocked
    L = fixture_layers(seed=seed, clearance_m=mo.clearance_map(blocked, 0.25))
    w = mo.Weights(w_T=0.1, w_M=1.0, lam1=0.5)
    _, c_d = mo.plan(L, w, mo.Safety(d_safe_m=1.0), (0, 0), (19, 29))
    _, c_a = mo.plan(L, w, mo.Safety(d_safe_m=1.0), (0, 0), (19, 29), astar=True)
    assert c_a == pytest.approx(c_d, rel=1e-12)



def test_uniform_terms_fold_into_base():
    L = fixture_layers()
    base, varying, passable = mo.cell_cost(L, mo.Weights(w_T=0.5, w_E=2.0, w_M=1.0), mo.Safety())
    # time 1 s/m and placeholder energy 1 J/m are uniform -> base = 0.5 + 2.0
    assert base == pytest.approx(2.5)
    assert np.allclose(varying[passable], L.vibration[passable])
    assert not passable[L.blocked].any()



def test_slow_cells_are_avoided_when_time_matters():
    vib = np.full((3, 11), 0.5); r = np.ones((3, 11)); r[1, 3:8] = 0.1  # fixture: a slow patch on the direct row
    L = valid_fixture_layers(cell_m=1.0, vibration=vib, blocked=np.zeros((3, 11), bool), speed_ratio=r)
    path, _ = mo.plan(L, mo.Weights(w_T=1.0, w_M=0.0), mo.Safety(), (1, 0), (1, 10))
    assert all(r[p] == 1.0 for p in path)
    path0, _ = mo.plan(L, mo.Weights(w_T=0.0, w_M=1.0), mo.Safety(), (1, 0), (1, 10))
    assert any(r[p] < 1 for p in path0)          # vibration-only ignores speed



def test_clearance_penalty_pushes_path_away_from_obstacle():
    shape = (21, 31); obs = np.zeros(shape, bool); obs[10, 15] = True     # fixture: one post on the direct line
    L = valid_fixture_layers(cell_m=0.25, vibration=np.full(shape, 0.2), blocked=inflate(obs, 0.25, 0.3),
                      clearance_m=mo.clearance_map(obs, 0.25))
    s, g = (10, 0), (10, 30)
    p0, _ = mo.plan(L, mo.Weights(w_T=1.0, w_M=0.0), mo.Safety(d_safe_m=1.0), s, g)
    p1, _ = mo.plan(L, mo.Weights(w_T=1.0, w_M=0.0, lam1=50.0), mo.Safety(d_safe_m=1.0), s, g)
    d0 = mo.score_path(p0, L, mo.Weights(), mo.Safety(d_safe_m=1.0))['d_min_m']
    d1 = mo.score_path(p1, L, mo.Weights(), mo.Safety(d_safe_m=1.0))['d_min_m']
    assert d0 < 1.0 and d1 >= 1.0



def test_hard_tilt_blocks_and_soft_tilt_penalises():
    shape = (5, 9); tilt = np.zeros(shape); tilt[:4, 4] = 25.0     # fixture: steep wall with a gap at row 4
    L = valid_fixture_layers(cell_m=1.0, vibration=np.full(shape, 0.1), blocked=np.zeros(shape, bool), tilt_deg=tilt)
    hard = mo.Safety(theta_tip_deg=30.0, hard_tilt_fraction=0.8)
    path, _ = mo.plan(L, mo.Weights(w_T=1.0), hard, (0, 0), (0, 8))
    assert (4, 4) in path and all(tilt[p] == 0 for p in path)
    soft = mo.Safety(theta_tip_deg=30.0, rho=0.5)
    s = mo.score_path(path, L, mo.Weights(w_M=0.0, lam2=3.0), soft)
    assert not s['tilt_violation'] and s['J'] == 0.0
    straight = [(0, c) for c in range(9)]                          # crosses the 25 deg cell: 25/30 > 0.5
    s = mo.score_path(straight, L, mo.Weights(w_M=0.0, lam2=3.0), soft)
    assert s['tilt_violation'] and s['J'] == 3.0
    p_soft, _ = mo.plan(L, mo.Weights(w_T=1.0, lam2=100.0), soft, (0, 0), (0, 8))
    assert all(tilt[p] == 0 for p in p_soft)                       # soft penalty large enough to detour



def test_clearance_map_matches_inflate():
    rng = np.random.default_rng(3); obs = rng.random((40, 40)) < 0.01
    for r in (0.5, 1.0, 1.5):
        assert np.array_equal(mo.clearance_map(obs, 0.25) <= r + 1e-9, inflate(obs, 0.25, r))



def test_clearance_map_exempt_and_empty():
    obs = np.zeros((5, 5), bool); obs[2, 2] = True
    assert np.isinf(mo.clearance_map(obs, 1.0, exempt=obs)).all()
    assert mo.clearance_map(obs, 1.0)[2, 4] == 2.0



def test_tilt_from_elevation_of_a_plane():
    y, x = np.mgrid[0:20, 0:20] * 0.25
    t = mo.tilt_from_elevation(0.1 * x, 0.25, 1.0)      # fixture: 0.1 m/m ramp eastwards
    assert np.allclose(t[5:15, 5:15], math.degrees(math.atan(0.1)))



def test_score_path_integrals():
    shape = (1, 5)
    L = valid_fixture_layers(cell_m=1.0, vibration=np.array([[1., 1., 3., 3., 3.]]), blocked=np.zeros(shape, bool),
                      v_ref=2.0, p_idle_w=10.0, clearance_m=np.array([[5., 4., 3., 4., 5.]]))
    path = [(0, i) for i in range(5)]
    s = mo.score_path(path, L, mo.Weights(w_T=1.0, w_E=1.0, w_M=1.0, lam1=7.0), mo.Safety(d_safe_m=3.5))
    assert s['length_m'] == 4.0 and s['time_s'] == 2.0
    assert s['energy'] == pytest.approx(4.0 * 1.0 + 10.0 * 2.0)     # placeholder 1 J/m + idle
    assert s['mz_integral'] == pytest.approx(1 + 2 + 3 + 3)
    assert s['d_min_m'] == 3.0 and s['clearance_violation']
    assert s['J'] == pytest.approx(2.0 + 24.0 + 9.0 + 7.0)



def test_disc_footprint_stand_in_area_and_label():
    g = Grid(0, 0, 10, 10, 1.0)
    geo = mo.DiscFootprintStandIn(g, np.ones(g.shape, bool), radius_m=1.0)
    assert geo.stand_in and 'STAND-IN' in geo.name
    assert geo.predict([(5.5, 5.5)])['area_m2'] == 5.0                 # centre + 4 neighbours
    assert geo.predict([(5.5, 5.5), (6.5, 5.5)])['area_m2'] == 8.0     # union, not sum



def test_rerank_with_area_prefers_the_wider_view():
    shape = (11, 21); g = Grid(0, 0, 21, 11, 1.0)
    vib = np.full(shape, 0.5)
    L = valid_fixture_layers(cell_m=1.0, vibration=vib, blocked=np.zeros(shape, bool))
    observable = np.zeros(shape, bool); observable[8:, :] = True        # fixture: only the north band is new ground
    geo = mo.DiscFootprintStandIn(g, observable, radius_m=2.0)
    direct = [(2, c) for c in range(21)]
    detour = [(2, 0)] + [(r, 0) for r in range(3, 8)] + [(8, c) for c in range(21)] + [(r, 20) for r in range(7, 1, -1)]
    cands = [('direct', direct), ('detour', detour)]
    assert mo.rerank(cands, L, mo.Weights(w_T=1.0), mo.Safety(), geo, g)[0]['tag'] == 'direct'
    assert mo.rerank(cands, L, mo.Weights(w_T=1.0, w_A=1.0), mo.Safety(), geo, g)[0]['tag'] == 'detour'



def test_callable_geometry_adapter():
    geo = mo.CallableGeometry(lambda xy: {'area_m2': float(len(xy)), 'd_min_m': 1.5}, 'test fn')
    L = fixture_layers()
    g = Grid(0, 0, 30 * 0.25, 20 * 0.25, 0.25)
    s = mo.score_path([(0, 0), (0, 1)], L, mo.Weights(w_A=1.0, w_M=0.0), mo.Safety(), geo, g)
    assert s['area_m2'] == 2.0 and s['d_min_geometry_m'] == 1.5 and s['area_source'] == 'test fn' and s['J'] == -2.0



def test_candidate_paths_are_unique_and_include_diverse():
    L = fixture_layers()
    ws = [mo.Weights(w_T=0.1, w_M=m) for m in (0.0, 0.0, 1.0, 10.0)]
    c = mo.candidate_paths(L, mo.Safety(), (0, 0), (19, 29), ws, n_diverse=2)
    keys = [tuple(p) for _, p in c]
    assert len(keys) == len(set(keys)) and any(t.startswith('diverse') for t, _ in c)



def test_pareto_mask():
    pts = [[1, 5, 1], [2, 4, 1], [2, 5, 1], [3, 3, 2], [3, 3, 1]]
    assert mo.pareto_mask(pts, ['min', 'min', 'max']).tolist() == [True, True, False, True, False]



def test_input_validation():
    with pytest.raises(ValueError):
        mo.CostLayers(cell_m=0.25, vibration=np.ones((3, 3)), blocked=np.zeros((2, 2), bool))
    with pytest.raises(ValueError):
        mo.CostLayers(cell_m=0.25, vibration=np.ones((3, 3)), blocked=np.zeros((3, 3), bool), speed_ratio=np.zeros((3, 3)))
    L = mo.CostLayers(cell_m=1.0, vibration=np.zeros((3, 3)), blocked=np.zeros((3, 3), bool))
    with pytest.raises(ValueError):          # all-zero cost, no uniform term
        mo.plan(L, mo.Weights(w_M=1.0), mo.Safety(), (0, 0), (2, 2))


def test_placeholder_energy_is_labelled():
    L = fixture_layers()
    assert 'PLACEHOLDER' in L.labels['energy_per_m'] or L.labels.get('domain') == FIXTURE
    L2 = mo.CostLayers(cell_m=1.0, vibration=np.ones((2, 2)), blocked=np.zeros((2, 2), bool))
    assert L2.labels['energy_per_m'] == mo.PLACEHOLDER_ENERGY


def test_missing_safety_layers_fail_closed():
    shape = (3, 5); L = mo.CostLayers(cell_m=1.0, vibration=np.full(shape, 0.1), blocked=np.zeros(shape, bool))
    assert L.missing == {'clearance_m', 'tilt_deg'}
    for w, sf in ((mo.Weights(lam1=1.0), mo.Safety()), (mo.Weights(), mo.Safety(hard_clearance_m=0.5)),
                  (mo.Weights(lam2=1.0), mo.Safety())):
        with pytest.raises(ValueError):
            mo.cell_cost(L, w, sf)
        with pytest.raises(ValueError):
            mo.score_path([(0, 0), (0, 1)], L, w, sf)
    with pytest.raises(ValueError, match='missing required'):
        mo.score_path([(0, 0), (0, 1)], L, mo.Weights(), mo.Safety())


def test_tilt_default_blocks_tip_angle_and_unknown_tilt():
    shape = (3, 5); tilt = np.zeros(shape); tilt[0, 2] = 31.0; tilt[1, 2] = np.nan   # fixture
    L = valid_fixture_layers(cell_m=1.0, vibration=np.full(shape, 0.1), blocked=np.zeros(shape, bool), tilt_deg=tilt)
    _, _, passable = mo.cell_cost(L, mo.Weights(), mo.Safety(theta_tip_deg=30.0))
    assert not passable[0, 2] and not passable[1, 2] and passable[2, 2]
    with pytest.raises(ValueError, match='invalid map layer'):
        mo.score_path([(1, c) for c in range(5)], L, mo.Weights(), mo.Safety())


def test_bumpiness_layer_adds_its_term_and_is_scored():
    L = fixture_layers(bumpiness=np.full((20, 30), 0.5))
    base, varying, passable = mo.cell_cost(L, mo.Weights(w_M=0.0, w_W=2.0), mo.Safety())
    assert base == pytest.approx(1.0) and np.allclose(varying[passable], 0)
    path, _ = mo.plan(L, mo.Weights(w_M=1.0, w_W=1.0), mo.Safety(), (0, 0), (19, 29))
    s = mo.score_path(path, L, mo.Weights(w_M=1.0, w_W=1.0), mo.Safety())
    assert s['momega_integral'] == pytest.approx(0.5 * s['length_m'])
    assert s['J'] == pytest.approx(s['mz_integral'] + s['momega_integral'])


def test_bumpiness_weight_without_layer_raises():
    with pytest.raises(ValueError, match='bumpiness'):
        mo.cell_cost(fixture_layers(), mo.Weights(w_W=1.0), mo.Safety())


def test_choose_never_picks_a_dominated_path():
    sc = [dict(tag='short', mz_integral=10., momega_integral=2., energy=100., length_m=10.),
          dict(tag='dominated', mz_integral=11., momega_integral=2.5, energy=120., length_m=12.),
          dict(tag='smooth', mz_integral=6., momega_integral=1., energy=110., length_m=13.)]
    best, J, par = mo.choose(sc, {'length_m': 1.0}, 'short')
    assert best == 'short' and par == {'short': True, 'dominated': False, 'smooth': True}
    best, J, _ = mo.choose(sc, {'mz_integral': 1.0, 'momega_integral': 1.0}, 'short')
    assert best == 'smooth' and J['short'] == pytest.approx(2.0)


def test_choose_keeps_reference_when_gain_is_small():
    sc = [dict(tag='short', mz_integral=10., momega_integral=2., energy=100., length_m=10.),
          dict(tag='tiny', mz_integral=9.9, momega_integral=1.98, energy=99., length_m=10.1)]
    assert mo.choose(sc, {'mz_integral': 1.0}, 'short', min_gain=0.05)[0] == 'short'
    assert mo.choose(sc, {'mz_integral': 1.0}, 'short', min_gain=0.0)[0] == 'tiny'
