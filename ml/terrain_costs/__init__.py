"""Terrain-cost self-supervised labels (sim-agnostic).

Shared by the HERCULES UAV-UGV data-collection pilot and (later) the real
Jackal/Husky pipeline. See ``labels.py`` for the design rules.
"""

from .labels import (
    band_power,
    compute_momega,
    compute_mp_sim,
    compute_mz,
    gaussian_smooth_1d,
    welch_psd,
)

__all__ = [
    "welch_psd",
    "band_power",
    "gaussian_smooth_1d",
    "compute_mz",
    "compute_momega",
    "compute_mp_sim",
]
