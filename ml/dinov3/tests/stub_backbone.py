"""Deterministic, random-weight stand-in for the real DINOv3 ViT-S/16 backbone.
"""
import torch
from torch import nn

from ml.dinov3.features import FEATURE_DIM, PATCH_STRIDE_PX

class StubConfig:
    def __init__(self, num_register_tokens=4):
        self.num_register_tokens = num_register_tokens

class StubOutput:
    def __init__(self, last_hidden_state):
        self.last_hidden_state = last_hidden_state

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
        self.config = StubConfig()

    def forward(self, pixel_values):
        f = self.proj(pixel_values)  # (batch, feature_dim, grid_h, grid_w)
        b, d, gh, gw = f.shape
        # Create dummy tokens: CLS + Registers + Patches
        num_registers = self.config.num_register_tokens
        cls_and_registers = torch.zeros(b, 1 + num_registers, d, device=pixel_values.device)
        patch_tokens = f.flatten(2).transpose(1, 2)  # (batch, grid_h*grid_w, feature_dim)
        
        last_hidden_state = torch.cat([cls_and_registers, patch_tokens], dim=1)
        return StubOutput(last_hidden_state)
