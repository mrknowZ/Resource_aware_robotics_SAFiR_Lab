"""ml/dinov2/regressor.py tests, using synthetic fixture data only (never a research
dataset) and the StubBackbone stand-in for the real DINOv2 checkpoint (see
stub_backbone.py for exactly what is stubbed and why). The frozen-backbone contract,
pooling, dataset integrity checks, training-only normalization, held-out separation,
checkpoint/config plumbing and --allow-fixture guard are all exercised for real; only
the DINOv2 weights themselves are replaced with a tiny deterministic random module.
"""
import json

import pytest
import torch

from ml.aerial_features.fixture import make_fixture
from ml.aerial_features.pipeline import build
from ml.data_readiness.audit import sha256
from ml.dinov2.regressor import (DinoV2Regressor, Patches, evaluate, load_manifest,
                                 normalization, train)
from ml.dinov2.tests.stub_backbone import StubBackbone

PIXELS = 28  # 2x2 = 4 patch tokens; small and fast, still a valid multiple of 14.


def test_model_scalar_output_and_frozen_backbone():
    torch.manual_seed(0)
    net = DinoV2Regressor(StubBackbone())
    x = torch.zeros(2, 3, PIXELS, PIXELS)
    out = net(x)
    assert out.shape == (2, 1)
    assert ((out >= 0) & (out <= 1)).all()
    out.sum().backward()
    assert net.head[0].weight.grad is not None
    assert all(p.grad is None for p in net.backbone.parameters())


def test_head_architecture_matches_documented_budget():
    net = DinoV2Regressor(StubBackbone())
    widths = [(m.in_features, m.out_features) for m in net.head if isinstance(m, torch.nn.Linear)]
    assert widths == [(384, 256), (256, 64), (64, 1)]


def test_fixture_training_evaluation_and_integrity(tmp_path, monkeypatch):
    torch.set_num_threads(2)
    config = make_fixture(tmp_path/'source'); build(config, tmp_path/'patches')
    path = tmp_path/'patches/dataset.json'
    with pytest.raises(ValueError, match='fixtures'):
        load_manifest(path)
    run = tmp_path/'training'
    backbone = StubBackbone(seed=7)
    original = Patches.__getitem__

    def guarded(self, i):
        assert self.rows[i]['split'] != 'test', 'training accessed held-out test pixels'
        return original(self, i)

    with monkeypatch.context() as m:
        m.setattr(Patches, '__getitem__', guarded)
        train(path, run, epochs=1, batch_size=4, pixels=PIXELS, allow_fixture=True, backbone=backbone)
    assert (run/'config.json').exists() and (run/'training.json').exists() and (run/'best.pt').exists()
    assert not (run/'metrics.json').exists()  # training does not evaluate test
    cfg = json.loads((run/'config.json').read_text())
    assert cfg['backbone_stubbed'] is True and cfg['backbone_frozen'] is True
    assert cfg['pooling'].startswith('mean over')

    result = evaluate(path, run/'best.pt', tmp_path/'evaluation', allow_fixture=True, backbone=backbone)
    assert result['classification'] == 'fixture_only'
    assert result['backbone_stubbed'] is True
    assert result['overall']['dinov2']['n'] >= 2
    assert result['overall']['constant']['n'] == result['overall']['dinov2']['n']

    data = json.loads(path.read_text()); row = data['samples'][0]
    patch = path.parent/row['image']; patch.write_bytes(b'corrupt')
    ds = Patches(path, [row], 'Mz', normalization(data['samples'], 'Mz'), PIXELS)
    with pytest.raises(ValueError, match='hash'):
        ds[0]

    path.write_text(path.read_text()+' ')
    with pytest.raises(ValueError, match='changed'):
        evaluate(path, run/'best.pt', tmp_path/'changed', allow_fixture=True, backbone=backbone)


def test_evaluate_rejects_backbone_stub_mismatch(tmp_path):
    config = make_fixture(tmp_path/'source'); build(config, tmp_path/'patches')
    path = tmp_path/'patches/dataset.json'
    digest = sha256(path)

    stubbed_checkpoint = tmp_path/'stubbed.pt'
    torch.save({'head_state_dict': {}, 'config': {'dataset_sha256': digest, 'backbone_stubbed': True}},
               stubbed_checkpoint)
    with pytest.raises(ValueError, match='same one'):
        evaluate(path, stubbed_checkpoint, tmp_path/'out1', allow_fixture=True, backbone=None)

    real_checkpoint = tmp_path/'real.pt'
    torch.save({'head_state_dict': {}, 'config': {'dataset_sha256': digest, 'backbone_stubbed': False}},
               real_checkpoint)
    with pytest.raises(ValueError, match='do not inject a stub'):
        evaluate(path, real_checkpoint, tmp_path/'out2', allow_fixture=True, backbone=StubBackbone())
