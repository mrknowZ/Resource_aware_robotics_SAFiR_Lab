"""Tests for scripts/paper_final_train.py and the paper-format loader in scripts/build_costmap.py (W6, 2026-10-02).

FIXTURE data only (domain "fixture"): proves that a saved final checkpoint, loaded through build_costmap.Predictor,
reproduces the trainer's own predictions in original units. Nothing here is a terrain result.
"""
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import pytest

torch = pytest.importorskip('torch')
pytest.importorskip('torchvision')
from PIL import Image  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'scripts'))


def _load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / 'scripts' / f'{name}.py')
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture(scope='module')
def fixture_dataset(tmp_path_factory):
    from ml.aerial_features.fixture import make_fixture
    from ml.aerial_features.pipeline import build
    base = tmp_path_factory.mktemp('fx')
    build(make_fixture(base / 'src'), base / 'ds')
    return base / 'ds' / 'dataset.json'


MODELS = ['resnet18']
if (Path.home() / '.cache/aerial_demo/dinov2_vits14_pretrain.pth').exists():
    MODELS.append('dinov2')


@pytest.mark.parametrize('model', MODELS)
def test_final_checkpoint_roundtrip_through_build_costmap(fixture_dataset, tmp_path, model):
    pft = _load('paper_final_train')
    bc = _load('build_costmap')
    out = tmp_path / model
    metric = 'Mz' if 'Mz' in json.loads(fixture_dataset.read_text())['samples'][0] else 'roughness'
    pft.main([str(fixture_dataset), '--out', str(out), '--metric', metric, '--model', model, '--epochs', '2',
              '--device', 'cpu', '--allow-fixture', '--no-yield', '--batch-size', '8', '--val-fraction', '0.25'])
    ck = torch.load(out / 'model.pt', map_location='cpu', weights_only=True)
    assert ck['format'] == 'paper_protocol_cv/v1' and ck['metric'] == metric
    vp = json.loads((out / 'val_predictions.json').read_text())
    assert len(vp) >= 2
    pred = bc.Predictor(model, out / 'model.pt', 'cpu')
    assert pred.cfg['metric'] == metric
    got = pred([Image.open(r['image']).convert('RGB') for r in vp], batch=3)
    want = np.array([r['pred'] for r in vp])
    np.testing.assert_allclose(got, want, rtol=0, atol=1e-5)
    lo, hi = ck['normalization']['min'], ck['normalization']['max']
    assert np.all(got >= lo - 1e-9) and np.all(got <= hi + 1e-9)  # sigmoid range mapped back to training min..max
    with pytest.raises(ValueError, match='checkpoint is a'):
        bc.Predictor('dinov3' if model != 'dinov3' else 'resnet18', out / 'model.pt', 'cpu')
