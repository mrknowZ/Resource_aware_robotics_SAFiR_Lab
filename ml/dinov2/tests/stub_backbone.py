"""Deterministic, random-weight stand-in for the real DINOv2 ViT-S/14 backbone.

NOT a pretrained model and never claimed as one: it exists only so the training
loop, pooling, dataset integrity checks and checkpoint plumbing in
ml/dinov2/regressor.py can be exercised in tests without the real ~84MB checkpoint
or a local repo clone. It implements just enough of the interface
ml/dinov2/features.py relies on (forward_features(x) -> {'x_norm_patchtokens': ...})
using a single strided convolution as a stand-in patch embedding.
"""
import torch
from torch import nn

from ml.dinov2.features import FEATURE_DIM, PATCH_STRIDE_PX


class StubBackbone(nn.Module):
    def __init__(self, feature_dim=FEATURE_DIM, patch_stride=PATCH_STRIDE_PX, seed=0):
        super().__init__()
        self.feature_dim = feature_dim
        self.proj = nn.Conv2d(3, feature_dim, kernel_size=patch_stride, stride=patch_stride, bias=False)
        generator = torch.Generator().manual_seed(seed)
        with torch.no_grad():
            self.proj.weight.copy_(torch.randn(self.proj.weight.shape, generator=generator) * 0.02)
        self.eval()
        for parameter in self.parameters():
            parameter.requires_grad_(False)

    def forward_features(self, x):
        f = self.proj(x)  # (batch, feature_dim, grid_h, grid_w)
        b, d, gh, gw = f.shape
        tokens = f.flatten(2).transpose(1, 2)  # (batch, grid_h*grid_w, feature_dim)
        return {'x_norm_patchtokens': tokens}
