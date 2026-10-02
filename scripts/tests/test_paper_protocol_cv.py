"""Tests for scripts/paper_protocol_cv.py and scripts/blur_ablation.py on FIXTURE data (domain "fixture").

Every number produced here is a fixture result: it shows the code runs and its bookkeeping is right, nothing about
terrain prediction.
"""
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import pytest

torch = pytest.importorskip('torch')
pytest.importorskip('torchvision')
pytest.importorskip('PIL')

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'scripts'))


def _load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / 'scripts' / f'{name}.py')
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


ppc = _load('paper_protocol_cv')
WEIGHTS = ROOT / 'models/pretrained/resnet18_imagenet1k_v1.pth'


@pytest.fixture(scope='module')
def fixture_dataset(tmp_path_factory):
    from ml.aerial_features.fixture import make_fixture
    from ml.aerial_features.pipeline import build
    base = tmp_path_factory.mktemp('fx')
    build(make_fixture(base / 'src'), base / 'ds')
    return base / 'ds' / 'dataset.json'


def _samples(keys, runs=None):
    return [{'patch_id': k, 'run_id': (runs or {}).get(k, 'r0')} for k in keys]


def test_kfold_grouped_deterministic_and_order_independent():
    keys = [f'p{i}' for i in range(53)]
    a = ppc.make_kfold(_samples(keys), 'patch_id', 5, 0, 0.1)
    b = ppc.make_kfold(_samples(list(reversed(keys))), 'patch_id', 5, 0, 0.1)
    assert [f['test_keys'] for f in a] == [f['test_keys'] for f in b]
    assert [f['val_keys'] for f in a] == [f['val_keys'] for f in b]
    tested = [k for f in a for k in f['test_keys']]
    assert sorted(tested) == sorted(keys)  # every group tested exactly once
    for f in a:
        assert not set(f['test_keys']) & set(f['train_keys'])
        assert not set(f['val_keys']) & set(f['train_keys'])
        assert not set(f['val_keys']) & set(f['test_keys'])
        assert abs(len(f['val_keys']) - 0.1 * (len(f['val_keys']) + len(f['train_keys']))) <= 1
    assert max(len(f['test_keys']) for f in a) - min(len(f['test_keys']) for f in a) <= 1


def test_kfold_groups_views_of_one_patch_together():
    s = [{'patch_id': f'v{i}', 'grp': f'g{i // 3}', 'run_id': 'r'} for i in range(30)]
    folds = ppc.make_kfold(s, 'grp', 5, 1, 0.1)
    for f in folds:
        assert len(f['test_keys']) == 2  # 10 groups / 5 folds


def test_explicit_leave_one_location_out_and_overlap_refused():
    s = [{'patch_id': f'p{i}', 'run_id': f'r{i % 6}', 'site_id': 'ACD'[i % 3]} for i in range(60)]
    spec = [{'name': f'test_{x}', 'field': 'site_id', 'test': [x]} for x in 'ACD']
    folds = ppc.make_explicit_folds(s, spec, 'patch_id', 0, 0.1)
    site = {x['patch_id']: x['site_id'] for x in s}
    for f, x in zip(folds, 'ACD'):
        assert {site[k] for k in f['test_keys']} == {x}
        assert x not in {site[k] for k in f['train_keys'] + f['val_keys']}
    with pytest.raises(ValueError, match='overlap'):
        ppc.make_explicit_folds(s, [{'field': 'site_id', 'test': ['A'], 'train': ['A', 'C']}], 'patch_id', 0, 0.1)
    with pytest.raises(ValueError, match='not in data'):
        ppc.make_explicit_folds(s, [{'field': 'site_id', 'test': ['Z']}], 'patch_id', 0, 0.1)


def test_vertical_blur_only_blurs_rows():
    img = torch.zeros(3, 32, 32)
    img[:, ::2, :] = 1.0  # horizontal stripes: vary along rows (vertical direction)
    out = ppc.blur_vertical(img, 2.0)
    assert out[:, 8:24].std() < 0.05 * img[:, 8:24].std()
    cols = torch.zeros(3, 32, 32)
    cols[:, :, ::2] = 1.0  # vertical stripes: constant along each column, a vertical blur leaves them
    assert torch.allclose(ppc.blur_vertical(cols, 2.0), cols, atol=1e-6)
    assert torch.equal(ppc.blur_vertical(img, 0.0), img)
    k = ppc.vertical_gaussian_kernel(1.5)
    assert abs(k.sum() - 1) < 1e-6 and len(k) == 2 * 6 + 1


def test_fixture_refused_without_flag(fixture_dataset, tmp_path):
    with pytest.raises(ValueError, match='fixture'):
        ppc.main([str(fixture_dataset), '--out', str(tmp_path / 'o'), '--device', 'cpu'])


def test_end_to_end_resnet18_on_fixture(fixture_dataset, tmp_path):
    torch.set_num_threads(2)
    out = tmp_path / 'run'
    summ = ppc.main([str(fixture_dataset), '--out', str(out), '--device', 'cpu', '--allow-fixture', '--no-yield',
                     '--epochs', '2', '--pixels', '32', '--batch-size', '8', '--seeds', '0', '1',
                     '--resnet-weights', str(WEIGHTS), '--record-fields', 't'])
    data = json.loads(fixture_dataset.read_text())
    ids = sorted(s['patch_id'] for s in data['samples'])
    assert summ['classification'] == 'fixture_only' and summ['n_tested'] == len(ids)
    proto = json.loads((out / 'protocol.json').read_text())
    assert proto['domain'] == 'fixture' and proto['batch_size'] == 8 and proto['git_commit']
    folds = json.loads((out / 'folds.json').read_text())
    lab = {s['patch_id']: s['Mz'] for s in data['samples']}
    for fi, f in enumerate(folds):
        for seed in (0, 1):
            recs = json.loads((out / f'fold_{fi}_{f["name"]}' / f'resnet18_s{seed}_ev' / 'predictions.json').read_text())
            assert sorted(r['patch_id'] for r in recs) == sorted(f['test_keys'])
            tr = [lab[k] for k in f['train_keys']]
            for r in recs:
                assert r['constant'] == pytest.approx(np.mean(tr))  # constant = training mean
                assert r['target'] == pytest.approx(lab[r['patch_id']])
                assert min(tr) - 1e-9 <= r['resnet18'] <= max(tr) + 1e-9  # sigmoid on train min-max
                assert 't' in r and r['run_id']
    import bootstrap_eval
    run_of = {s['patch_id']: s['run_id'] for s in json.loads((out / 'cluster_map.json').read_text())['samples']}
    rows = bootstrap_eval.collect(out, run_of)
    assert sorted(rows) == ids and all('resnet18' in r for r in rows.values())
    with pytest.raises(FileExistsError):
        ppc.main([str(fixture_dataset), '--out', str(out), '--device', 'cpu', '--allow-fixture'])


def test_views_field_and_dino_path_with_stub(fixture_dataset, tmp_path, monkeypatch):
    """Views are loaded and sampled; the DINO path (frozen features + standardisation + head) runs with a stub
    backbone (fixture only, no pretrained weights)."""
    torch.set_num_threads(2)
    data = json.loads(fixture_dataset.read_text())
    ds_dir = tmp_path / 'views'
    (ds_dir / 'patches').mkdir(parents=True)
    from PIL import Image
    for s in data['samples']:
        src = fixture_dataset.parent / s['image']
        im = Image.open(src)
        im.save(ds_dir / s['image'])
        views = []
        for j in range(2):
            p = f'patches/{s["patch_id"]}_v{j}.png'
            Image.fromarray(np.asarray(im)[::-1].copy() if j else np.asarray(im)).save(ds_dir / p)
            views.append({'image': p, 'camera_distance_m': 1.5 + 5 * j})
        s['views'] = views
    (ds_dir / 'dataset.json').write_text(json.dumps(data))
    calls = {'n': 0}

    def fake_extractor(name, device):
        net = torch.nn.Conv2d(3, 384, 4, 4)

        def fwd(x):
            calls['n'] += 1
            with torch.no_grad():
                return net(x).mean((2, 3))
        return fwd, net, {'variant': 'stub (fixture test only)'}
    monkeypatch.setattr(ppc, 'dino_extractor', fake_extractor)
    out = tmp_path / 'run'
    summ = ppc.main([str(ds_dir / 'dataset.json'), '--out', str(out), '--device', 'cpu', '--allow-fixture', '--no-yield',
                     '--epochs', '3', '--dino-pixels', '32', '--batch-size', '8', '--models', 'dinov2',
                     '--views-field', 'views', '--test-all-views'])
    proto = json.loads((out / 'protocol.json').read_text())
    folds = json.loads((out / 'folds.json').read_text())
    n_view_recs = 0
    for fi, f in enumerate(folds):
        v = json.loads((out / f'fold_{fi}_{f["name"]}' / 'dinov2_s0_ev' / 'views_predictions.json').read_text())
        assert sorted({r['patch_id'] for r in v}) == sorted(f['test_keys']) and all(r['view'] in (0, 1) for r in v)
        n_view_recs += len(v)
    assert n_view_recs == 2 * len(data['samples'])
    import subprocess
    subprocess.run([sys.executable, str(ROOT / 'scripts/distance_ablation_report.py'), '--front', str(out),
                    '--uav', str(out), '--out', str(tmp_path / 'dist'), '--n-boot', '100'], check=True,
                   capture_output=True)
    rep = json.loads((tmp_path / 'dist' / 'distance_report.json').read_text())['models']['dinov2']
    assert [b['bin_m'] for b in rep['bins']] == [[1, 2], [6, 7]]
    assert all(b['n_views'] == len(data['samples']) for b in rep['bins'])
    assert rep['uav_reference']['n_patches'] == len(data['samples'])
    assert proto['views_per_sample'] == {'min': 2, 'max': 2, 'mean': 2.0}
    assert proto['n_unique_images'] == 3 * len(data['samples'])
    assert calls['n'] >= 1 and summ['models']['dinov2']['per_seed'][0]['n'] == len(data['samples'])


def test_blur_table_geometry():
    ba = _load('blur_ablation')
    geom = {'height_m': 0.78, 'pitch_deg': -20.0, 'hfov_deg': 89.9, 'width_px': 1280, 'height_px': 720}
    g = [ba.ground_pixel_height(d, **geom) for d in range(1, 11)]
    assert all(b > a for a, b in zip(g, g[1:]))  # coarser with distance
    # independent check at d = 10 m: one row spans the angle 1/f * cos^2(row angle); footprint = r^2/h * that
    f = 640 / np.tan(np.radians(89.9 / 2))
    phi = np.arctan2(0.78, 10.0)
    row_angle = phi - np.radians(20.0)
    expect = (10.0 ** 2 + 0.78 ** 2) / 0.78 * np.cos(row_angle) ** 2 / f
    assert g[-1] == pytest.approx(expect, rel=1e-6)
    assert 0.15 < g[-1] < 0.22 and g[0] < 0.005
    with pytest.raises(ValueError):
        ba.ground_pixel_height(0.5, **geom)  # nearer than the image bottom (~0.67 m)


def _fake_eval(d, preds, targets, runs, const):
    ev = d / 'fold_0_k0' / 'resnet18_s0_ev'
    ev.mkdir(parents=True)
    ev.joinpath('predictions.json').write_text(json.dumps([
        {'patch_id': f'p{i}', 'target': t, 'resnet18': p, 'constant': const} for i, (p, t) in enumerate(zip(preds, targets))]))
    (d / 'summary.json').write_text('{}')
    (d / 'cluster_map.json').write_text(json.dumps({'samples': [
        {'patch_id': f'p{i}', 'run_id': r, 'site_id': 'AB'[i % 2]} for i, r in enumerate(runs)]}))


def test_paper_table1_paired_comparison(tmp_path):
    """Synthetic bookkeeping test (not data): UAV perfect, UGV = constant -> UAV better, 100 % improvement;
    identical views -> zero difference."""
    import subprocess
    rng = np.random.default_rng(0)
    t = rng.normal(size=40).tolist(); runs = [f'r{i % 8}' for i in range(40)]
    c = float(np.mean(t))
    _fake_eval(tmp_path / 'drone_Mz', t, t, runs, c)
    _fake_eval(tmp_path / 'front_Mz', [c] * 40, t, runs, c)
    noisy = (np.array(t) + rng.normal(size=40)).tolist()
    _fake_eval(tmp_path / 'drone_Mo', noisy, t, runs, c)
    _fake_eval(tmp_path / 'front_Mo', noisy, t, runs, c)
    subprocess.run([sys.executable, str(ROOT / 'scripts/paper_table1.py'), '--root', str(tmp_path), '--metrics',
                    'Mz', 'Mo', '--out', str(tmp_path / 'tab'), '--location-field', 'site_id', '--n-boot', '200'],
                   check=True, capture_output=True)
    res = json.loads((tmp_path / 'tab' / 'table1.json').read_text())['metrics']
    w = res['Mz']['models']['resnet18']['whole']
    assert w['verdict'] == 'UAV better' and w['paper_pct'] == pytest.approx(100.0) and w['uav_works']
    assert not w['ugv_works'] and set(res['Mz']['models']['resnet18']) == {'location: A', 'location: B', 'whole'}
    w2 = res['Mo']['models']['resnet18']['whole']
    assert w2['ugv_minus_uav'] == 0 and w2['verdict'] == 'no reliable difference'


def test_gpu_yield_waits_for_hold_file(tmp_path, monkeypatch):
    hold = tmp_path / 'GPU_HOLD'
    hold.write_text('x')
    monkeypatch.setattr(ppc, 'HOLD_FILE', hold)
    monkeypatch.setattr(ppc, 'YIELD_PATTERN', 'no_such_process_pattern_xyz')
    slept = []

    def fake_sleep(s):
        slept.append(s)
        hold.unlink()
    monkeypatch.setattr(ppc.time, 'sleep', fake_sleep)
    monkeypatch.setitem(ppc._YIELD, 'enabled', True)
    ppc.wait_for_gpu()
    assert slept == [20] and not hold.exists()
