"""Frozen DINOv2 (ViT-S/14) feature extraction. No fine-tuning; loads from a local
repo clone plus a cached checkpoint, exactly like scripts/aerial_demo/represent.py.
Never downloads over the network at import or call time.
"""
from pathlib import Path

import numpy as np
import torch

from ml.data_readiness.audit import sha256

# --- Pinned checkpoint provenance -------------------------------------------------
# Source: https://github.com/facebookresearch/dinov2 (Meta AI), Apache License 2.0.
# Cloned commit recorded below; weights downloaded once from the official release URL
# and cached locally. Any mismatch against WEIGHTS_SHA256 aborts loading rather than
# silently using an unverified checkpoint.
REPO_SOURCE = 'https://github.com/facebookresearch/dinov2.git'
REPO_COMMIT = '7764ea0f912e53c92e82eb78a2a1631e92725fc8'  # main, as cloned into DEFAULT_REPO_PATH
VARIANT = 'dinov2_vits14'
WEIGHTS_URL = 'https://dl.fbaipublicfiles.com/dinov2/dinov2_vits14/dinov2_vits14_pretrain.pth'
WEIGHTS_SHA256 = 'b938bf1bc15cd2ec0feacfe3a1bb553fe8ea9ca46a7e1d8d00217f29aef60cd9'
LICENSE = 'Apache License 2.0 (facebookresearch/dinov2); see REPO_SOURCE/LICENSE at REPO_COMMIT.'
FEATURE_DIM = 384
PATCH_STRIDE_PX = 14
DEFAULT_REPO_PATH = Path.home() / '.cache/aerial_demo/dinov2'
DEFAULT_WEIGHTS_PATH = Path.home() / '.cache/aerial_demo/dinov2_vits14_pretrain.pth'

# ImageNet normalization statistics used for DINOv2 pretraining preprocessing.
IMAGENET_MEAN = (0.485, 0.456, 0.406)
IMAGENET_STD = (0.229, 0.224, 0.225)


def grid_size(pixels):
    """DINOv2 tiles the input into non-overlapping 14x14 patches; reject sizes that
    don't divide evenly, since a partial trailing patch would silently distort the
    token grid geometry."""
    if not isinstance(pixels, int) or pixels < PATCH_STRIDE_PX or pixels % PATCH_STRIDE_PX != 0:
        raise ValueError('pixels must be a positive multiple of the DINOv2 patch stride (14)')
    return pixels // PATCH_STRIDE_PX


def preprocess(rgb_uint8, pixels):
    """rgb_uint8: (pixels,pixels,3) uint8 array, already resized by the caller.
    Applies fixed ImageNet mean/std normalization (DINOv2 pretraining statistics);
    returns a (3,pixels,pixels) float32 tensor. No learned or test-fitted statistics.
    """
    grid_size(pixels)
    a = np.asarray(rgb_uint8, dtype=np.float32)
    if a.shape != (pixels, pixels, 3) or not np.isfinite(a).all():
        raise ValueError('expected a finite (pixels,pixels,3) RGB array')
    a = a / 255.
    mean = np.asarray(IMAGENET_MEAN, dtype=np.float32); std = np.asarray(IMAGENET_STD, dtype=np.float32)
    a = (a - mean) / std
    return torch.from_numpy(a.transpose(2, 0, 1).copy())


def load_backbone(repo_path=DEFAULT_REPO_PATH, weights_path=DEFAULT_WEIGHTS_PATH,
                   expected_sha256=WEIGHTS_SHA256):
    """Load the frozen pretrained ViT-S/14 from a local repo clone and cached weights.
    Mirrors scripts/aerial_demo/represent.py's loading pattern exactly (same cache
    paths, same torch.hub.load(..., source='local') call). Never fetches anything
    over the network. Raises if the cached weights do not match the pinned checkpoint
    hash, so a corrupted or substituted checkpoint cannot be used silently.
    """
    repo_path, weights_path = Path(repo_path), Path(weights_path)
    if not repo_path.is_dir():
        raise ValueError(f'DINOv2 repo clone not found at {repo_path}; see ml/dinov2/README.md')
    if not weights_path.is_file():
        raise ValueError(f'DINOv2 weights not found at {weights_path}; see ml/dinov2/README.md')
    if expected_sha256 is not None and sha256(weights_path) != expected_sha256:
        raise ValueError('cached DINOv2 weights do not match the pinned checkpoint hash')
    net = torch.hub.load(str(repo_path), VARIANT, source='local', pretrained=False)
    net.load_state_dict(torch.load(weights_path, map_location='cpu', weights_only=True))
    net.eval()
    for parameter in net.parameters():
        parameter.requires_grad_(False)
    return net


def patch_tokens(net, x):
    """x: (batch,3,H,W) normalized tensor, H=W a multiple of 14.
    Returns (batch, num_patches, feature_dim) contextual patch tokens. The backbone
    is always run under no_grad here: it is frozen and must never accumulate a
    gradient graph, independent of whether its parameters were separately frozen.
    """
    with torch.no_grad():
        out = net.forward_features(x)['x_norm_patchtokens']
    if not torch.isfinite(out).all():
        raise ValueError('nonfinite DINOv2 features')
    return out


def pooled_features(net, x):
    """Mean-pool patch tokens to one feature_dim-d vector per image (global average
    pooling over the patch-token sequence).

    Pooling choice, documented per D-015's "matched regression-head budgets"
    requirement: the ResNet18 baseline (ml/traversability/baseline.py) also reduces
    each patch/image to a single vector (global average pool inside ResNet18) before
    its regression head. Mean pooling over DINOv2's patch tokens is the analogous,
    parameter-free reduction, so neither backbone's regression head gets an unfair
    head-start from extra pooling parameters or attention. Per-patch-token regression
    (e.g. a token-level head, or CLS-token-only pooling) was not used: it would either
    change the head's effective input granularity relative to ResNet18's pooled
    feature, or (CLS token) discard spatial content that mean pooling retains.
    """
    tokens = patch_tokens(net, x)
    return tokens.mean(dim=1)
