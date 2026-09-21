"""ml/dinov3/features.py tests.
"""
import numpy as np
import pytest
import torch

from ml.dinov3.features import (FEATURE_DIM, grid_size, load_backbone, patch_tokens, pooled_features, preprocess)


def test_grid_size_rejects_non_multiples_and_too_small():
    assert grid_size(32) == 2
    assert grid_size(224) == 14
    for bad in [0, 15, 20, 31, -16]:
        with pytest.raises(ValueError):
            grid_size(bad)


def test_preprocess_matches_manual_imagenet_normalization():
    a = np.full((32, 32, 3), 128, dtype=np.uint8)
    x = preprocess(a, 32)
    assert x.shape == (3, 32, 32) and x.dtype == torch.float32
    expected = (128 / 255. - np.array([0.485, 0.456, 0.406])) / np.array([0.229, 0.224, 0.225])
    assert np.allclose(x.mean(dim=(1, 2)).numpy(), expected, atol=1e-5)


def test_preprocess_rejects_bad_shape_and_nonfinite():
    with pytest.raises(ValueError):
        preprocess(np.zeros((32, 32), dtype=np.uint8), 32)
    with pytest.raises(ValueError):
        preprocess(np.zeros((16, 16, 3), dtype=np.uint8), 32)
    bad = np.zeros((32, 32, 3), dtype=np.float32); bad[0, 0, 0] = np.nan
    with pytest.raises(ValueError):
        preprocess(bad, 32)


def test_real_model_loading_and_features():
    try:
        # Since this reaches out to HuggingFace hub if not cached, we catch exceptions.
        # This acts opportunistically, similar to DINOv2's cache-only test.
        net = load_backbone("facebook/dinov3-vits16-pretrain-lvd1689m")
    except Exception as e:
        pytest.skip(f"Could not load real model: {e}")
    
    assert all(not p.requires_grad for p in net.parameters())
    x = torch.zeros(1, 3, 32, 32)
    tokens = patch_tokens(net, x)
    assert tokens.shape == (1, 4, FEATURE_DIM)
    assert torch.isfinite(tokens).all()
    pooled = pooled_features(net, x)
    assert pooled.shape == (1, FEATURE_DIM)
