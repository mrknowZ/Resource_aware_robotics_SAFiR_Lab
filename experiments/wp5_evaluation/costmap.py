"""WP5 Costmap Ingestion, Projection, Stitching, and Integrity Validation.

Parses spatial patch embeddings/predictions from DINO models, evaluates regression heads,
supports multi-patch stitching with weighted accumulation, projects to ENU coordinates,
and strictly enforces research integrity checks (variance, fixture guard, quarantine avoidance).
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple, Union

import numpy as np

# Resolution of 14x14 grid under nadir 60 deg FOV at 10m altitude: 11.547m / 14 = 0.8248 m/cell
DEFAULT_RESOLUTION_M = 0.8248
MIN_ACCEPTABLE_VARIANCE = 1e-5


def costmap_to_world_coords(
    grid_r: int,
    grid_c: int,
    origin: Tuple[float, float] = (0.0, 0.0),
    resolution: float = DEFAULT_RESOLUTION_M,
    grid_shape: Tuple[int, int] = (14, 14),
) -> Tuple[float, float]:
    """Converts discrete grid cell (r, c) to continuous ENU world coordinates (x_m, y_m).

    By convention:
    - X axis corresponds to East (column index, increasing left-to-right)
    - Y axis corresponds to North (row index, decreasing top-to-bottom, or standard coordinate frame)
    Centered around the provided origin.
    """
    half_width = (grid_shape[1] * resolution) / 2.0
    half_height = (grid_shape[0] * resolution) / 2.0
    x_m = origin[0] + (grid_c + 0.5) * resolution - half_width
    y_m = origin[1] + half_height - (grid_r + 0.5) * resolution
    return (float(x_m), float(y_m))


def stitch_costmap_patches(
    patches: List[np.ndarray],
    patch_origins: List[Tuple[float, float]],
    resolution: float = DEFAULT_RESOLUTION_M,
    default_unobserved_cost: float = float("inf"),
) -> Tuple[np.ndarray, np.ndarray]:
    """Blends overlapping 2D terrain cost patches using weighted averaging into a global grid.

    Follows Fortin et al. (ICRA 2025, Section III-D):
    Maintains running sums of predicted costs and observation weights across overlapping windows:
        C(r, c) = cost_sum(r, c) / weight_sum(r, c)
    Unobserved cells (weight_sum == 0) are masked as obstacles / invalid regions.

    Args:
        patches: List of 2D numpy arrays of terrain costs.
        patch_origins: List of (x, y) origins in world meters or grid offsets for each patch.
        resolution: Grid resolution in meters per cell.
        default_unobserved_cost: Cost assigned to unobserved cells (default: inf).

    Returns:
        Tuple of (global_costmap, coverage_mask) where coverage_mask is boolean (True if observed).

    Raises:
        ValueError: If patches list is empty or dimensions mismatch.
    """
    if not patches:
        raise ValueError("No patches provided for stitching")
    if len(patches) != len(patch_origins):
        raise ValueError("Number of patches must match number of patch origins")

    # Validate patches
    for idx, p in enumerate(patches):
        if not isinstance(p, np.ndarray) or p.ndim != 2:
            raise ValueError(f"Patch {idx} must be a 2D numpy array")
        if not np.isfinite(p).all():
            raise ValueError(f"Patch {idx} contains non-finite values")

    # Determine bounding coordinates
    # Origins can be metric floats or grid cell integer coordinates
    origins = np.array(patch_origins, dtype=np.float64)
    min_x = float(np.min(origins[:, 0]))
    min_y = float(np.min(origins[:, 1]))

    # Compute bounds and grid dimensions
    max_x = min_x
    max_y = min_y
    for p, (ox, oy) in zip(patches, patch_origins):
        h, w = p.shape
        max_x = max(max_x, ox + w * resolution)
        max_y = max(max_y, oy + h * resolution)

    grid_w = max(1, int(np.round((max_x - min_x) / resolution)))
    grid_h = max(1, int(np.round((max_y - min_y) / resolution)))

    cost_sum = np.zeros((grid_h, grid_w), dtype=np.float64)
    weight_sum = np.zeros((grid_h, grid_w), dtype=np.float64)

    for p, (ox, oy) in zip(patches, patch_origins):
        h, w = p.shape
        start_c = int(np.round((ox - min_x) / resolution))
        start_r = int(np.round((oy - min_y) / resolution))

        end_c = min(grid_w, start_c + w)
        end_r = min(grid_h, start_r + h)

        pw = end_c - start_c
        ph = end_r - start_r
        if pw > 0 and ph > 0:
            cost_sum[start_r:end_r, start_c:end_c] += p[:ph, :pw]
            weight_sum[start_r:end_r, start_c:end_c] += 1.0

    coverage_mask = weight_sum > 0.0
    global_costmap = np.full((grid_h, grid_w), default_unobserved_cost, dtype=np.float64)
    global_costmap[coverage_mask] = cost_sum[coverage_mask] / weight_sum[coverage_mask]

    return global_costmap, coverage_mask


def _build_mlp_head(in_dim: int):
    """Constructs the standard MLP regression head used in DINOv2/DINOv3 traversability."""
    import torch.nn as nn

    return nn.Sequential(
        nn.Linear(in_dim, 256),
        nn.ReLU(),
        nn.Linear(256, 64),
        nn.ReLU(),
        nn.Linear(64, 1),
        nn.Sigmoid(),
    )


def load_dino_costmap(
    tokens_path: Union[str, Path, np.ndarray],
    weights_path: Optional[Union[str, Path]] = None,
    allow_fixture: bool = False,
    min_variance: float = MIN_ACCEPTABLE_VARIANCE,
    cluster_labels_path: Optional[Union[str, Path]] = None,
    **kwargs: Any,
) -> Tuple[np.ndarray, Dict[str, Any]]:
    """Loads spatial patch tokens or predictions and constructs a 2D terrain costmap.

    Strict Research Integrity Guarantees (AGENTS.md):
    - Strictly forbids loading or referencing _QUARANTINE_FABRICATED_DATA_20260917/.
    - Detects and rejects zero-variance / degenerate datasets with ValueError.
    - Requires allow_fixture=True if input or weights belong to test fixtures.

    Args:
        tokens_path: Path to .npy tokens array, directory containing tokens, or direct array.
        weights_path: Optional path to trained PyTorch regression head checkpoint (.pt).
        allow_fixture: Must be True to evaluate fixture models/datasets.
        min_variance: Threshold for std(C) below which costmap is rejected for zero variance.
        cluster_labels_path: Optional path to cluster_labels.npy for unsupervised projection.
        **kwargs: Extra parameters.

    Returns:
        Tuple of (costmap, metadata) where costmap is a 2D numpy array with values in [0, 1].

    Raises:
        ValueError: On zero variance, missing files, quarantine access, or unauthorized fixtures.
        RuntimeError: If token count is not a square grid.
    """
    # 1. Prohibit quarantined fabricated data
    for check_p in [str(tokens_path), str(weights_path) if weights_path else ""]:
        if "_QUARANTINE_FABRICATED_DATA_20260917" in check_p:
            raise ValueError(
                "Access to quarantined fabricated data (_QUARANTINE_FABRICATED_DATA_20260917) "
                "is strictly prohibited by AGENTS.md research integrity rules."
            )

    # 2. Check fixture guard on paths
    is_fixture = False
    tokens_str = str(tokens_path)
    weights_str = str(weights_path) if weights_path else ""
    if "tmp_fixture" in tokens_str or "fixture" in tokens_str or "tmp_fixture" in weights_str or "fixture" in weights_str:
        is_fixture = True

    # 3. Load tokens or array
    metadata: Dict[str, Any] = {
        "tokens_path": str(tokens_path),
        "weights_path": str(weights_path) if weights_path else None,
        "resolution_m": DEFAULT_RESOLUTION_M,
        "allow_fixture": allow_fixture,
    }

    if isinstance(tokens_path, np.ndarray):
        raw_input = tokens_path
        input_dir = None
    else:
        path_obj = Path(tokens_path)
        if not path_obj.exists():
            raise ValueError(f"Input path does not exist: {tokens_path}")

        if path_obj.is_dir():
            input_dir = path_obj
            # Look for patch_tokens.npy or costmap.npy
            if (path_obj / "patch_tokens.npy").exists():
                raw_input = np.load(path_obj / "patch_tokens.npy")
            elif (path_obj / "costmap.npy").exists():
                raw_input = np.load(path_obj / "costmap.npy")
            else:
                raise ValueError(f"No patch_tokens.npy or costmap.npy found in directory {tokens_path}")
        else:
            input_dir = path_obj.parent
            raw_input = np.load(path_obj)

    # Check for NaN / Infs in raw input
    if not np.isfinite(raw_input).all():
        raise ValueError("Input tokens or costmap contain non-finite values (NaN or Inf)")

    # 4. Handle input shape and produce 2D costmap
    if raw_input.ndim == 2 and raw_input.shape[0] == raw_input.shape[1] and (raw_input.shape[0] == 14 or raw_input.shape[1] <= 64):
        # Already a 2D costmap grid
        costmap = raw_input.astype(np.float64)
        k = costmap.shape[0]
    elif raw_input.ndim == 2:
        # Array of shape (N, D) where N is number of patch tokens, D is feature dimension
        n_tokens, in_dim = raw_input.shape
        k = int(np.round(np.sqrt(n_tokens)))
        if k * k != n_tokens:
            raise RuntimeError(f"Expected square patch grid, got {n_tokens} tokens")

        # Evaluate model weights if provided
        if weights_path is not None:
            w_path = Path(weights_path)
            if not w_path.exists():
                raise ValueError(f"Weights file does not exist: {weights_path}")
            if "_QUARANTINE_FABRICATED_DATA_20260917" in str(w_path):
                raise ValueError("Access to quarantined fabricated weights is strictly prohibited")

            import torch

            ckpt = torch.load(w_path, map_location="cpu", weights_only=False)
            if isinstance(ckpt, dict) and "config" in ckpt:
                cfg = ckpt.get("config", {})
                if isinstance(cfg, dict) and cfg.get("domain") == "fixture":
                    is_fixture = True

            if is_fixture and not allow_fixture:
                raise ValueError("Evaluation on test fixtures requires --allow-fixture; never research evidence")

            head = _build_mlp_head(in_dim)
            if isinstance(ckpt, dict):
                state_dict = ckpt.get("head_state_dict", ckpt.get("state_dict", ckpt))
            else:
                state_dict = ckpt

            # Adjust keys if needed
            cleaned_sd = {}
            for k_sd, v_sd in state_dict.items():
                k_clean = k_sd.replace("head.", "").replace("fc.", "")
                cleaned_sd[k_clean] = v_sd

            try:
                head.load_state_dict(cleaned_sd)
            except Exception:
                # Direct match fallback
                head.load_state_dict(state_dict)

            head.eval()
            with torch.no_grad():
                preds = head(torch.from_numpy(raw_input.astype(np.float32))).squeeze(-1).numpy()
            costmap = preds.reshape(k, k).astype(np.float64)

        else:
            # Check fixture guard
            if is_fixture and not allow_fixture:
                raise ValueError("Evaluation on test fixtures requires --allow-fixture; never research evidence")

            # No weights provided: check cluster labels or use PCA feature projection
            cl_path = None
            if cluster_labels_path:
                cl_path = Path(cluster_labels_path)
            elif input_dir and (input_dir / "cluster_labels.npy").exists():
                cl_path = input_dir / "cluster_labels.npy"

            if cl_path and cl_path.exists():
                clusters = np.load(cl_path)
                unique_clusters = np.unique(clusters)
                if len(unique_clusters) > 1:
                    assigned = np.linspace(0.0, 1.0, len(unique_clusters))
                    mapping = {c: assigned[i] for i, c in enumerate(unique_clusters)}
                    costmap = np.array([mapping[c] for c in clusters], dtype=np.float64).reshape(k, k)
                else:
                    # Single cluster -> will be flagged by zero variance check
                    costmap = np.full((k, k), 0.5, dtype=np.float64)
            else:
                # SVD / PCA first principal component projection onto [0, 1]
                centered = raw_input - raw_input.mean(axis=0)
                _, _, v = np.linalg.svd(centered, full_matrices=False)
                proj = centered @ v[0]
                p_min, p_max = float(proj.min()), float(proj.max())
                if p_max - p_min > 1e-12:
                    norm_proj = (proj - p_min) / (p_max - p_min)
                else:
                    norm_proj = np.full_like(proj, 0.5)
                costmap = norm_proj.reshape(k, k).astype(np.float64)

    else:
        raise ValueError(f"Unsupported input shape {raw_input.shape}; expected (N, D) or (H, W)")

    if is_fixture and not allow_fixture:
        raise ValueError("Evaluation on test fixtures requires --allow-fixture; never research evidence")

    # 5. Normalize / bounds check
    if np.any(costmap < 0.0) or np.any(costmap > 1.0):
        costmap = np.clip(costmap, 0.0, 1.0)

    # 6. Research Integrity: Zero-Variance Validation
    std_cost = float(np.std(costmap))
    var_cost = float(np.var(costmap))
    cost_range = float(np.max(costmap) - np.min(costmap))

    if std_cost <= min_variance or cost_range <= min_variance:
        raise ValueError(
            f"Costmap exhibits zero variance (std={std_cost:.2e}, range={cost_range:.2e} <= {min_variance:.2e}); "
            "degenerate evaluation rejected per AGENTS.md Research Integrity rules."
        )

    # Populate metadata
    metadata.update({
        "grid_shape": list(costmap.shape),
        "min_cost": float(np.min(costmap)),
        "max_cost": float(np.max(costmap)),
        "mean_cost": float(np.mean(costmap)),
        "std_cost": std_cost,
        "variance": var_cost,
        "is_fixture": is_fixture,
    })

    return costmap, metadata
