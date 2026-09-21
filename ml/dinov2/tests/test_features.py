"""ml/dinov2/features.py tests.

Real, network-free coverage: grid-size validation, preprocessing math, the
missing-file guard, and the pinned checkpoint-hash mismatch guard (the last two use
only tmp_path fixtures, never the real 88MB checkpoint).

Opportunistically real coverage: if the real DINOv2 repo clone and cached weights
already exist locally at the module's DEFAULT_REPO_PATH/DEFAULT_WEIGHTS_PATH (as on
this project's desktop, populated once by scripts/aerial_demo/represent.py), the
real checkpoint is loaded and a real forward pass is run and checked. That test is
skipped, not failed, when those local files are absent (e.g. a clean CI machine).
"""
import numpy as np
import pytest
import torch

from ml.dinov2.features import (DEFAULT_REPO_PATH, DEFAULT_WEIGHTS_PATH, FEATURE_DIM,
                                grid_size, load_backbone, patch_tokens, pooled_features,
                                preprocess)

REAL_ASSETS_PRESENT = DEFAULT_REPO_PATH.is_dir() and DEFAULT_WEIGHTS_PATH.is_file()


def test_grid_size_rejects_non_multiples_and_too_small():
    assert grid_size(28) == 2
    assert grid_size(224) == 16
    for bad in [0, 13, 20, 27, -14]:
        with pytest.raises(ValueError):
            grid_size(bad)


def test_preprocess_matches_manual_imagenet_normalization():
    a = np.full((28, 28, 3), 128, dtype=np.uint8)
    x = preprocess(a, 28)
    assert x.shape == (3, 28, 28) and x.dtype == torch.float32
    expected = (128 / 255. - np.array([0.485, 0.456, 0.406])) / np.array([0.229, 0.224, 0.225])
    assert np.allclose(x.mean(dim=(1, 2)).numpy(), expected, atol=1e-5)


def test_preprocess_rejects_bad_shape_and_nonfinite():
    with pytest.raises(ValueError):
        preprocess(np.zeros((28, 28), dtype=np.uint8), 28)  # missing channel dim
    with pytest.raises(ValueError):
        preprocess(np.zeros((14, 14, 3), dtype=np.uint8), 28)  # size mismatch
    bad = np.zeros((28, 28, 3), dtype=np.float32); bad[0, 0, 0] = np.nan
    with pytest.raises(ValueError):
        preprocess(bad, 28)


def test_load_backbone_missing_paths_raise(tmp_path):
    with pytest.raises(ValueError, match='repo clone not found'):
        load_backbone(repo_path=tmp_path/'missing_repo', weights_path=tmp_path/'missing.pth')
    (tmp_path/'repo').mkdir()
    with pytest.raises(ValueError, match='weights not found'):
        load_backbone(repo_path=tmp_path/'repo', weights_path=tmp_path/'missing.pth')


def test_load_backbone_rejects_hash_mismatch_without_touching_torch_hub(tmp_path):
    """The pinned-hash check must run, and fail closed, before any attempt to load
    the (possibly bogus) repo via torch.hub -- so this needs no real DINOv2 assets."""
    repo = tmp_path/'repo'; repo.mkdir()
    weights = tmp_path/'weights.pth'; weights.write_bytes(b'not a real checkpoint')
    with pytest.raises(ValueError, match='do not match the pinned checkpoint hash'):
        load_backbone(repo_path=repo, weights_path=weights, expected_sha256='0'*64)


@pytest.mark.skipif(not REAL_ASSETS_PRESENT, reason='real DINOv2 repo/weights cache not present on this machine')
def test_real_pinned_checkpoint_loads_and_produces_expected_feature_shape():
    net = load_backbone()  # uses the pinned DEFAULT_REPO_PATH/DEFAULT_WEIGHTS_PATH/hash
    assert all(not p.requires_grad for p in net.parameters())
    x = torch.zeros(1, 3, 28, 28)  # 2x2 = 4 patch tokens
    tokens = patch_tokens(net, x)
    assert tokens.shape == (1, 4, FEATURE_DIM)
    assert torch.isfinite(tokens).all()
    pooled = pooled_features(net, x)
    assert pooled.shape == (1, FEATURE_DIM)
