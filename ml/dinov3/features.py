"""Frozen DINOv3 (ViT-S/16) feature extraction. No fine-tuning; loads via Hugging Face 
transformers. Never downloads over the network at call time if cached.
"""
import numpy as np
import torch
from transformers import AutoModel

DEFAULT_MODEL = "facebook/dinov3-vits16-pretrain-lvd1689m"
FEATURE_DIM = 384
PATCH_STRIDE_PX = 16

# ImageNet normalization statistics used for DINOv3 preprocessing.
IMAGENET_MEAN = (0.485, 0.456, 0.406)
IMAGENET_STD = (0.229, 0.224, 0.225)

def grid_size(pixels):
    """DINOv3 tiles the input into non-overlapping 16x16 patches; reject sizes that
    don't divide evenly, since a partial trailing patch would silently distort the
    token grid geometry."""
    if not isinstance(pixels, int) or pixels < PATCH_STRIDE_PX or pixels % PATCH_STRIDE_PX != 0:
        raise ValueError('pixels must be a positive multiple of the DINOv3 patch stride (16)')
    return pixels // PATCH_STRIDE_PX

def preprocess(rgb_uint8, pixels):
    """rgb_uint8: (pixels,pixels,3) uint8 array, already resized by the caller.
    Applies fixed ImageNet mean/std normalization;
    returns a (3,pixels,pixels) float32 tensor.
    """
    grid_size(pixels)
    a = np.asarray(rgb_uint8, dtype=np.float32)
    if a.shape != (pixels, pixels, 3) or not np.isfinite(a).all():
        raise ValueError('expected a finite (pixels,pixels,3) RGB array')
    a = a / 255.
    mean = np.asarray(IMAGENET_MEAN, dtype=np.float32); std = np.asarray(IMAGENET_STD, dtype=np.float32)
    a = (a - mean) / std
    return torch.from_numpy(a.transpose(2, 0, 1).copy())

def load_backbone(model_name=DEFAULT_MODEL, *, revision=None, local_files_only=True):
    """Load the frozen pretrained ViT-S/16 from HuggingFace transformers.
    """
    net = AutoModel.from_pretrained(model_name, revision=revision, local_files_only=local_files_only)
    net._safir_provenance = {'model_name': model_name, 'requested_revision': revision,
                             'resolved_revision': getattr(net.config, '_commit_hash', None),
                             'local_files_only': local_files_only}
    net.eval()
    for parameter in net.parameters():
        parameter.requires_grad_(False)
    return net

def patch_tokens(net, x):
    """x: (batch,3,H,W) normalized tensor, H=W a multiple of 16.
    Returns (batch, num_patches, feature_dim) contextual patch tokens.
    """
    with torch.no_grad():
        output = net(pixel_values=x)
    
    tokens = output.last_hidden_state
    config = net.config
    register_count = int(getattr(config, "num_register_tokens", 0))
    
    out = tokens[:, 1 + register_count:]
    if not torch.isfinite(out).all():
        raise ValueError('nonfinite DINOv3 features')
    return out

def pooled_features(net, x):
    """Mean-pool patch tokens to one feature_dim-d vector per image.
    """
    tokens = patch_tokens(net, x)
    return tokens.mean(dim=1)
