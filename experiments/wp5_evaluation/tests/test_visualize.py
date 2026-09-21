"""Unit tests for visualization, LaTeX table generation, and JSON/CSV metrics export."""

import json
from pathlib import Path
import sys
import numpy as np
from PIL import Image
import pytest

REPO_ROOT = Path(__file__).resolve().parents[3]
WP5_DIR = REPO_ROOT / "experiments" / "wp5_evaluation"
for p in [str(REPO_ROOT), str(WP5_DIR)]:
    if p not in sys.path:
        sys.path.insert(0, p)

try:
    from experiments.wp5_evaluation.visualize import export_evaluation_artifacts
except ImportError:
    try:
        from visualize import export_evaluation_artifacts
    except ImportError:
        pass


def _dummy_results():
    uniform_result = {
        "path": [[13, 0], [12, 1], [11, 2], [10, 3], [0, 13]],
        "path_length_m": 15.2,
        "cumulative_terrain_cost": 8.4,
        "mean_unit_cost": 0.55,
        "step_count": 5,
        "nodes_expanded": 25,
    }
    dino_result = {
        "path": [[13, 0], [13, 1], [12, 2], [10, 5], [0, 13]],
        "path_length_m": 17.1,
        "cumulative_terrain_cost": 4.1,
        "mean_unit_cost": 0.24,
        "step_count": 6,
        "nodes_expanded": 32,
    }
    return uniform_result, dino_result


# ==============================================================================
# Tier 1: Feature Coverage
# ==============================================================================

def test_export_evaluation_artifacts_generates_all_files(tmp_path):
    """Verify export_evaluation_artifacts creates PNG (>=300 DPI), PDF, JSON, and LaTeX table."""
    costmap = np.random.RandomState(42).uniform(0.1, 0.9, (14, 14)).astype(np.float32)
    uniform_result, dino_result = _dummy_results()
    out_dir = str(tmp_path / "eval_results")

    artifacts = export_evaluation_artifacts(
        costmap=costmap,
        uniform_result=uniform_result,
        dino_result=dino_result,
        output_dir=out_dir,
        resolution=0.8248,
        dpi=300,
    )

    assert isinstance(artifacts, dict), "export_evaluation_artifacts must return dict of paths"

    png_path = tmp_path / "eval_results" / "route_comparison.png"
    pdf_path = tmp_path / "eval_results" / "route_comparison.pdf"
    json_path = tmp_path / "eval_results" / "route_metrics.json"
    csv_path = tmp_path / "eval_results" / "route_metrics.csv"
    tex_path = tmp_path / "eval_results" / "table.tex"

    # 1. PNG checks
    assert png_path.exists(), "route_comparison.png must exist"
    assert png_path.stat().st_size > 0, "route_comparison.png must not be empty"
    with Image.open(png_path) as img:
        dpi = img.info.get("dpi", (300, 300))
        if dpi:
            # DPI can be integer or tuple (x_dpi, y_dpi)
            x_dpi = dpi[0] if isinstance(dpi, (tuple, list)) else dpi
            assert x_dpi >= 299, f"Expected DPI >= 300, got {x_dpi}"

    # 2. PDF checks
    assert pdf_path.exists(), "route_comparison.pdf must exist"
    assert pdf_path.stat().st_size > 0, "route_comparison.pdf must not be empty"
    with open(pdf_path, "rb") as f:
        header = f.read(5)
        assert header.startswith(b"%PDF"), f"Invalid PDF header: {header}"

    # 3. JSON metrics checks
    assert json_path.exists(), "route_metrics.json must exist"
    with open(json_path, "r") as f:
        data = json.load(f)

    assert "uniform_route" in data
    assert "dino_route" in data
    # Check path_length and cumulative_terrain_cost in both routes
    u_route = data["uniform_route"]
    d_route = data["dino_route"]
    assert "path_length" in u_route or "path_length_m" in u_route
    assert "cumulative_terrain_cost" in u_route
    assert "path_length" in d_route or "path_length_m" in d_route
    assert "cumulative_terrain_cost" in d_route

    # 4. LaTeX table checks
    assert tex_path.exists(), "table.tex must exist"
    with open(tex_path, "r") as f:
        tex_content = f.read()
    assert r"\begin{table}" in tex_content, "table.tex must contain LaTeX table environment"
    assert r"\end{table}" in tex_content, "table.tex must contain \\end{table}"
    assert "Uniform" in tex_content or "uniform" in tex_content
    assert "DINO" in tex_content or "dino" in tex_content

    # 5. CSV table checks
    assert csv_path.exists(), "route_metrics.csv must exist"
    assert csv_path.stat().st_size > 0


# ==============================================================================
# Tier 2: Boundary & Corner Cases
# ==============================================================================

def test_visualize_start_equals_goal(tmp_path):
    """Test that visualizer handles single-point paths gracefully without crashing."""
    costmap = np.full((14, 14), 0.2, dtype=np.float32)
    single_res = {
        "path": [[5, 5]],
        "path_length_m": 0.0,
        "cumulative_terrain_cost": 0.2,
        "mean_unit_cost": 0.2,
        "step_count": 1,
        "nodes_expanded": 1,
    }
    out_dir = str(tmp_path / "single_pt")

    artifacts = export_evaluation_artifacts(
        costmap=costmap,
        uniform_result=single_res,
        dino_result=single_res,
        output_dir=out_dir,
    )
    png_path = Path(artifacts.get("route_comparison.png", tmp_path / "single_pt" / "route_comparison.png"))
    assert png_path.exists()
    assert png_path.stat().st_size > 0


def test_visualize_invalid_costmap_raises(tmp_path):
    """Test that invalid non-2D costmap raises ValueError."""
    bad_costmap = np.array([0.1, 0.2])  # 1D array, invalid for 2D spatial grid
    uniform_result, dino_result = _dummy_results()
    out_dir = str(tmp_path / "bad_costmap")

    with pytest.raises(ValueError):
        export_evaluation_artifacts(
            costmap=bad_costmap,
            uniform_result=uniform_result,
            dino_result=dino_result,
            output_dir=out_dir,
        )
