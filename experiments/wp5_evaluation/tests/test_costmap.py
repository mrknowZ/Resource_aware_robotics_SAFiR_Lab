"""Unit tests for costmap ingestion, projection, stitching, and research integrity."""

import os
import sys
import tempfile
from pathlib import Path
import numpy as np
import pytest

# Ensure repository root and wp5_evaluation are on sys.path
REPO_ROOT = Path(__file__).resolve().parents[3]
WP5_DIR = REPO_ROOT / "experiments" / "wp5_evaluation"
for p in [str(REPO_ROOT), str(WP5_DIR)]:
    if p not in sys.path:
        sys.path.insert(0, p)

try:
    from experiments.wp5_evaluation.costmap import (
        load_dino_costmap,
        stitch_costmap_patches,
    )
except ImportError:
    from costmap import (
        load_dino_costmap,
        stitch_costmap_patches,
    )

LIVE_TOKENS_PATH = REPO_ROOT / "experiments" / "dinov3_uav_demo" / "results_live" / "patch_tokens.npy"
LIVE_RESULTS_DIR = REPO_ROOT / "experiments" / "dinov3_uav_demo" / "results_live"
FIXTURE_WEIGHTS_PATH = REPO_ROOT / "tmp_train" / "best.pt"
QUARANTINE_DIR = REPO_ROOT / "_QUARANTINE_FABRICATED_DATA_20260917"


# ==============================================================================
# Tier 1: Feature Coverage
# ==============================================================================

def test_load_dino_costmap_from_live_tokens():
    """Test loading live 14x14 spatial patch tokens produces valid normalized costmap."""
    assert LIVE_TOKENS_PATH.exists(), f"Live tokens file missing: {LIVE_TOKENS_PATH}"

    costmap, meta = load_dino_costmap(str(LIVE_TOKENS_PATH), allow_fixture=False)

    assert isinstance(costmap, np.ndarray), "Costmap must be a numpy ndarray"
    assert costmap.shape == (14, 14), f"Expected shape (14, 14), got {costmap.shape}"
    assert np.all(np.isfinite(costmap)), "Costmap contains non-finite values (NaN or Inf)"
    assert np.all(costmap >= 0.0) and np.all(costmap <= 1.0), (
        f"Costmap values must be in [0, 1], got min={costmap.min()}, max={costmap.max()}"
    )
    assert np.var(costmap) > 1e-5, f"Costmap variance must be positive, got {np.var(costmap)}"
    assert isinstance(meta, dict), "Metadata must be a dictionary"


def test_load_dino_costmap_from_directory():
    """Test loading directly from the live results directory."""
    if not LIVE_RESULTS_DIR.exists():
        pytest.skip(f"Live directory not found: {LIVE_RESULTS_DIR}")

    costmap, meta = load_dino_costmap(str(LIVE_RESULTS_DIR), allow_fixture=False)
    assert costmap.shape == (14, 14)
    assert np.all(costmap >= 0.0) and np.all(costmap <= 1.0)
    assert np.var(costmap) > 1e-5


def test_load_dino_costmap_with_fixture_weights():
    """Test loading costmap with fixture MLP regression weights when allow_fixture=True."""
    if not FIXTURE_WEIGHTS_PATH.exists():
        pytest.skip(f"Fixture weights missing: {FIXTURE_WEIGHTS_PATH}")

    costmap, meta = load_dino_costmap(
        str(LIVE_TOKENS_PATH),
        weights_path=str(FIXTURE_WEIGHTS_PATH),
        allow_fixture=True,
    )
    assert costmap.shape == (14, 14)
    assert np.all(costmap >= 0.0) and np.all(costmap <= 1.0)
    assert np.var(costmap) > 1e-6


def test_stitch_costmap_patches_weighted_accumulation():
    """Test multi-patch stitching with weighted accumulation and unobserved cell masking."""
    # Create two overlapping synthetic 14x14 patches
    res = 0.8248
    patch_a = np.full((14, 14), 0.2, dtype=np.float32)
    patch_b = np.full((14, 14), 0.8, dtype=np.float32)

    # Patch A at (0, 0), Patch B shifted by 7 cells along x
    origin_a = (0.0, 0.0)
    origin_b = (7.0 * res, 0.0)

    stitched, coverage = stitch_costmap_patches(
        patches=[patch_a, patch_b],
        patch_origins=[origin_a, origin_b],
        resolution=res,
    )

    assert isinstance(stitched, np.ndarray)
    assert isinstance(coverage, np.ndarray)
    assert stitched.shape == coverage.shape

    # Where both patches overlap, the blended cost must be the weighted average: (0.2 + 0.8) / 2 = 0.5
    # Find overlapping region where coverage indicates multiple patches
    if coverage.dtype == bool:
        assert np.any(coverage), "Coverage mask must indicate observed cells"
    else:
        # If integer coverage count:
        overlap_mask = coverage >= 2
        if np.any(overlap_mask):
            np.testing.assert_allclose(stitched[overlap_mask], 0.5, atol=1e-3)

    # Unobserved cells outside both patches must be masked
    unobserved = ~coverage if coverage.dtype == bool else (coverage == 0)
    if np.any(unobserved):
        assert np.all(np.isnan(stitched[unobserved]) | np.isinf(stitched[unobserved]) | (stitched[unobserved] > 1.0)), (
            "Unobserved cells must be marked as invalid / unobserved / obstacle"
        )


# ==============================================================================
# Tier 2: Boundary, Corner & Integrity Cases
# ==============================================================================

def test_zero_variance_costmap_rejection():
    """Integrity Guard (AGENTS.md): Flat/zero-variance costmaps must raise ValueError."""
    with tempfile.NamedTemporaryFile(suffix=".npy", delete=False) as tmp:
        tmp_path = tmp.name
        # Constant tokens: variance is strictly 0.0
        flat_tokens = np.full((196, 384), 0.5, dtype=np.float32)
        np.save(tmp_path, flat_tokens)

    try:
        with pytest.raises(ValueError, match=r"[Zz]ero[- ]variance|[Dd]egenerate|[Vv]ariance"):
            load_dino_costmap(tmp_path, allow_fixture=True)
    finally:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)


def test_fixture_without_allow_fixture_rejected():
    """Integrity Guard: Fixture data without --allow-fixture flag must be rejected."""
    if not FIXTURE_WEIGHTS_PATH.exists():
        pytest.skip("Fixture weights not found")

    with pytest.raises(ValueError, match=r"[Ff]ixture|--allow-fixture"):
        load_dino_costmap(
            str(LIVE_TOKENS_PATH),
            weights_path=str(FIXTURE_WEIGHTS_PATH),
            allow_fixture=False,
        )


def test_quarantine_data_strictly_rejected():
    """Integrity Guard: Any path from _QUARANTINE_FABRICATED_DATA_20260917 must be rejected."""
    quarantine_dummy = QUARANTINE_DIR / "dummy_tokens.npy"
    with pytest.raises((ValueError, PermissionError), match=r"[Qq]uarantine|[Ff]abricat"):
        load_dino_costmap(str(quarantine_dummy), allow_fixture=True)


def test_invalid_shape_tokens_rejected():
    """Test that non-square or invalid token counts raise ValueError or RuntimeError."""
    with tempfile.NamedTemporaryFile(suffix=".npy", delete=False) as tmp:
        tmp_path = tmp.name
        # 150 tokens is not a square grid (k*k != 150)
        bad_tokens = np.random.randn(150, 384).astype(np.float32)
        np.save(tmp_path, bad_tokens)

    try:
        with pytest.raises((ValueError, RuntimeError), match=r"square|196|14x14|[Ss]hape|[Dd]imension"):
            load_dino_costmap(tmp_path, allow_fixture=True)
    finally:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)


def test_nan_tokens_rejected():
    """Test that token arrays containing NaN values are rejected."""
    with tempfile.NamedTemporaryFile(suffix=".npy", delete=False) as tmp:
        tmp_path = tmp.name
        nan_tokens = np.random.randn(196, 384).astype(np.float32)
        nan_tokens[0, 0] = np.nan
        np.save(tmp_path, nan_tokens)

    try:
        with pytest.raises(ValueError, match=r"NaN|non-finite|finite"):
            load_dino_costmap(tmp_path, allow_fixture=True)
    finally:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)
