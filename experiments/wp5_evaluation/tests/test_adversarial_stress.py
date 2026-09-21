"""Comprehensive Adversarial Stress Test Suite for WP5 Evaluation.

Author: teamwork_preview_challenger_2 (Costmap Integrity & Stress Challenger)
Targets:
- experiments/wp5_evaluation/costmap.py
- experiments/wp5_evaluation/visualize.py
- experiments/wp5_evaluation/run_evaluation.py
- experiments/wp5_evaluation/planner.py

Test Suites:
1. Zero-variance detection under near-zero perturbations (std=1e-6, std=1e-5, single-pixel, clipping).
2. Multi-patch stitching edge cases (disjoint, non-overlapping, negative coords, unobserved masking, weighted accumulation).
3. Non-square token inputs, NaNs, infinities, out-of-range costs.
4. Artifact validation (draft-07 JSON schema, PNG DPI >= 300 via Pillow, table.tex LaTeX syntax).
5. CLI error handling & flag combinations (missing files, quarantine, invalid coords, obstacle traps, out-of-bounds).
"""

from __future__ import annotations

import json
import math
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
from typing import Any, Dict, List, Tuple

import numpy as np
from PIL import Image
import pytest

# Ensure repository root and wp5_evaluation are importable
REPO_ROOT = Path(__file__).resolve().parents[3]
WP5_DIR = REPO_ROOT / "experiments" / "wp5_evaluation"
for p in [str(REPO_ROOT), str(WP5_DIR)]:
    if p not in sys.path:
        sys.path.insert(0, p)

from experiments.wp5_evaluation.costmap import (
    DEFAULT_RESOLUTION_M,
    MIN_ACCEPTABLE_VARIANCE,
    load_dino_costmap,
    stitch_costmap_patches,
)
from experiments.wp5_evaluation.planner import plan_astar
from experiments.wp5_evaluation.visualize import export_evaluation_artifacts

PYTHON_EXEC = "/home/holetown/resource_aware_exploration/.venv-terrain/bin/python"
RUN_EVAL_SCRIPT = WP5_DIR / "run_evaluation.py"
LIVE_TOKENS = REPO_ROOT / "experiments" / "dinov3_uav_demo" / "results_live" / "patch_tokens.npy"


# ==============================================================================
# Suite 1: Zero-Variance Detection Under Near-Zero Perturbations
# ==============================================================================

class TestZeroVarianceStress:
    """Stress tests for research integrity guards against zero-variance / degenerate datasets."""

    def test_strictly_flat_arrays_rejected(self):
        """Flat costmaps with constant values (0.0, 0.5, 1.0) must be rejected."""
        for val in [0.0, 0.5, 1.0]:
            flat_grid = np.full((14, 14), val, dtype=np.float64)
            with pytest.raises(ValueError, match=r"[Zz]ero[- ]variance|[Dd]egenerate|[Vv]ariance"):
                load_dino_costmap(flat_grid, allow_fixture=True)

    def test_std_below_min_acceptable_variance_rejected(self):
        """Perturbations with std=1e-6, 1e-7, 5e-6 must be rejected."""
        for target_std in [1e-7, 1e-6, 5e-6, 9.9e-6]:
            rng = np.random.RandomState(12345)
            noise = rng.normal(0.0, target_std, size=(14, 14))
            # Center and scale noise exactly
            noise = noise - noise.mean()
            noise = noise * (target_std / (noise.std() + 1e-15))
            perturbed = np.clip(0.5 + noise, 0.0, 1.0)

            actual_std = float(perturbed.std())
            assert actual_std < MIN_ACCEPTABLE_VARIANCE

            with pytest.raises(ValueError, match=r"[Zz]ero[- ]variance|[Dd]egenerate|[Vv]ariance"):
                load_dino_costmap(perturbed, allow_fixture=True)

    def test_std_exactly_at_threshold_rejected(self):
        """Condition is std <= min_variance; exact equality must be rejected."""
        grid = np.full((14, 14), 0.5, dtype=np.float64)
        # Create half +1e-5 and half -1e-5
        grid[:7, :] += MIN_ACCEPTABLE_VARIANCE
        grid[7:, :] -= MIN_ACCEPTABLE_VARIANCE
        actual_std = float(grid.std())
        assert math.isclose(actual_std, MIN_ACCEPTABLE_VARIANCE, rel_tol=1e-5)

        with pytest.raises(ValueError, match=r"[Zz]ero[- ]variance|[Dd]egenerate|[Vv]ariance"):
            load_dino_costmap(grid, allow_fixture=True)

    def test_single_pixel_perturbation_rejected(self):
        """Adversarial attempt: Perturbing a single cell by 1e-6 or 1e-4 in a 14x14 grid."""
        # 195 cells at 0.5, 1 cell at 0.5 + 1e-6
        grid1 = np.full((14, 14), 0.5, dtype=np.float64)
        grid1[0, 0] += 1e-6
        with pytest.raises(ValueError, match=r"[Zz]ero[- ]variance|[Dd]egenerate|[Vv]ariance"):
            load_dino_costmap(grid1, allow_fixture=True)

        # 195 cells at 0.5, 1 cell at 0.5 + 1e-4 (std is ~7.1e-6 <= 1e-5)
        grid2 = np.full((14, 14), 0.5, dtype=np.float64)
        grid2[0, 0] += 1e-4
        assert grid2.std() <= MIN_ACCEPTABLE_VARIANCE
        with pytest.raises(ValueError, match=r"[Zz]ero[- ]variance|[Dd]egenerate|[Vv]ariance"):
            load_dino_costmap(grid2, allow_fixture=True)

    def test_out_of_bounds_clipping_to_constant_rejected(self):
        """Arrays outside [0, 1] that collapse to constant after clipping must be rejected."""
        # All values >= 1.0 (e.g. 5.0) -> clipped to 1.0 -> zero variance
        grid_high = np.full((14, 14), 5.0, dtype=np.float64)
        with pytest.raises(ValueError, match=r"[Zz]ero[- ]variance|[Dd]egenerate|[Vv]ariance"):
            load_dino_costmap(grid_high, allow_fixture=True)

        # All values <= 0.0 (e.g. -2.0) -> clipped to 0.0 -> zero variance
        grid_low = np.full((14, 14), -2.0, dtype=np.float64)
        with pytest.raises(ValueError, match=r"[Zz]ero[- ]variance|[Dd]egenerate|[Vv]ariance"):
            load_dino_costmap(grid_low, allow_fixture=True)

    def test_valid_variance_accepted(self):
        """Arrays with genuine spatial variation (std > 1e-4) must be accepted."""
        grid = np.linspace(0.1, 0.9, 196).reshape(14, 14)
        costmap, meta = load_dino_costmap(grid, allow_fixture=True)
        assert costmap.shape == (14, 14)
        assert meta["std_cost"] > 1e-3


# ==============================================================================
# Suite 2: Multi-Patch Stitching Edge Cases
# ==============================================================================

class TestMultiPatchStitchingStress:
    """Stress tests for multi-patch stitching across complex geometries."""

    def test_disjoint_patches_unobserved_masking(self):
        """Disjoint patches separated by a spatial gap: unobserved cells must be inf."""
        res = 0.8248
        patch_a = np.full((14, 14), 0.3, dtype=np.float64)
        patch_b = np.full((14, 14), 0.7, dtype=np.float64)

        # Patch A at (0, 0), Patch B at (30.0, 30.0) — gap between them
        origin_a = (0.0, 0.0)
        origin_b = (30.0, 30.0)

        costmap, coverage = stitch_costmap_patches(
            patches=[patch_a, patch_b],
            patch_origins=[origin_a, origin_b],
            resolution=res,
            default_unobserved_cost=float("inf"),
        )

        assert costmap.shape == coverage.shape
        # Unobserved gap exists
        unobserved = ~coverage
        assert np.any(unobserved), "Expected unobserved cells in the gap between disjoint patches"
        assert np.all(np.isinf(costmap[unobserved])), "Unobserved cells must have cost=inf"

        # Observed cells must match patch values
        assert np.any(coverage)
        observed_costs = costmap[coverage]
        assert np.all(np.isfinite(observed_costs))
        assert np.all((np.isclose(observed_costs, 0.3)) | (np.isclose(observed_costs, 0.7)))

    def test_non_overlapping_abutting_bounding_boxes(self):
        """Adjacent abutting patches without overlap must stitch cleanly without index errors."""
        res = 1.0
        patch_left = np.full((10, 10), 0.2, dtype=np.float64)
        patch_right = np.full((10, 10), 0.8, dtype=np.float64)

        origin_left = (0.0, 0.0)
        origin_right = (10.0, 0.0)  # Exactly adjacent in X

        costmap, coverage = stitch_costmap_patches(
            patches=[patch_left, patch_right],
            patch_origins=[origin_left, origin_right],
            resolution=res,
        )

        assert costmap.shape == (10, 20)
        assert np.all(coverage), "All cells should be observed"
        np.testing.assert_allclose(costmap[:, :10], 0.2)
        np.testing.assert_allclose(costmap[:, 10:], 0.8)

    def test_negative_world_coordinates(self):
        """Patches located in negative world coordinates must be handled seamlessly."""
        res = 0.5
        patch_a = np.full((8, 8), 0.25, dtype=np.float64)
        patch_b = np.full((8, 8), 0.75, dtype=np.float64)

        # Origins with negative coordinates
        # patch_a spans X: [-20.0, -16.0], Y: [-30.0, -26.0]
        # patch_b at (-18.0, -30.0) spans X: [-18.0, -14.0], Y: [-30.0, -26.0]
        # Overlap region is X: [-18.0, -16.0] (4 cells = 2.0 m)
        origin_a = (-20.0, -30.0)
        origin_b = (-18.0, -30.0)

        costmap, coverage = stitch_costmap_patches(
            patches=[patch_a, patch_b],
            patch_origins=[origin_a, origin_b],
            resolution=res,
        )

        assert isinstance(costmap, np.ndarray)
        assert costmap.ndim == 2
        assert np.any(coverage)
        # Check that overlap region computes weighted average (0.25 + 0.75) / 2 = 0.5
        overlap_mask = np.isclose(costmap, 0.5)
        assert np.any(overlap_mask), "Overlapping region must have blended cost 0.5"

    def test_multi_patch_weighted_accumulation_accuracy(self):
        """Verify exact arithmetic mean in regions covered by 1, 2, and 3 overlapping patches."""
        res = 1.0
        p1 = np.full((10, 10), 0.1, dtype=np.float64)
        p2 = np.full((10, 10), 0.5, dtype=np.float64)
        p3 = np.full((10, 10), 0.9, dtype=np.float64)

        o1 = (0.0, 0.0)
        o2 = (5.0, 0.0)
        o3 = (5.0, 5.0)

        costmap, coverage = stitch_costmap_patches(
            patches=[p1, p2, p3],
            patch_origins=[o1, o2, o3],
            resolution=res,
        )

        # Region with only p1 (e.g. at (0, 0)): cost must be 0.1
        assert math.isclose(costmap[0, 0], 0.1, abs_tol=1e-4)

        # Region with p1 and p2 overlapping (row 0, col 5): cost must be (0.1 + 0.5)/2 = 0.3
        assert math.isclose(costmap[0, 5], 0.3, abs_tol=1e-4)

        # Region with p2 and p3 overlapping (row 5, col 10): cost must be (0.5 + 0.9)/2 = 0.7
        assert math.isclose(costmap[5, 10], 0.7, abs_tol=1e-4)

        # Region with all three p1, p2, p3 overlapping (row 5, col 5): cost must be (0.1 + 0.5 + 0.9)/3 = 0.5
        assert math.isclose(costmap[5, 5], 0.5, abs_tol=1e-4)

    def test_stitching_invalid_inputs_raise_value_error(self):
        """Stitching must reject empty lists, length mismatches, and non-finite patches."""
        with pytest.raises(ValueError, match="No patches"):
            stitch_costmap_patches([], [])

        with pytest.raises(ValueError, match="match"):
            stitch_costmap_patches([np.ones((5, 5))], [(0.0, 0.0), (1.0, 1.0)])

        with pytest.raises(ValueError, match="2D"):
            stitch_costmap_patches([np.ones((5, 5, 5))], [(0.0, 0.0)])

        nan_patch = np.ones((5, 5))
        nan_patch[2, 2] = np.nan
        with pytest.raises(ValueError, match="finite"):
            stitch_costmap_patches([nan_patch], [(0.0, 0.0)])


# ==============================================================================
# Suite 3: Non-Square Token Inputs, NaNs, Infinities, Out-of-Range Costs
# ==============================================================================

class TestInputShapeAndAnomalyStress:
    """Stress tests for input dimension and corruption handling."""

    def test_non_square_token_counts_raise_runtime_error(self):
        """Token counts that cannot form a k x k square grid must raise RuntimeError."""
        for bad_count in [150, 195, 197, 50, 200]:
            tokens = np.random.RandomState(42).randn(bad_count, 384).astype(np.float32)
            with tempfile.NamedTemporaryFile(suffix=".npy", delete=False) as tmp:
                tmp_path = tmp.name
                np.save(tmp_path, tokens)

            try:
                with pytest.raises(RuntimeError, match=r"[Ss]quare"):
                    load_dino_costmap(tmp_path, allow_fixture=True)
            finally:
                if os.path.exists(tmp_path):
                    os.remove(tmp_path)

    def test_unsupported_tensor_dimensions(self):
        """1D, 3D, and 4D arrays must be rejected with ValueError."""
        # 1D array
        with pytest.raises(ValueError, match=r"shape|dimension"):
            load_dino_costmap(np.arange(196, dtype=np.float32), allow_fixture=True)

        # 3D array (1, 14, 14)
        with pytest.raises(ValueError, match=r"shape|dimension"):
            load_dino_costmap(np.ones((1, 14, 14), dtype=np.float32), allow_fixture=True)

        # 3D token matrix (1, 196, 384)
        with pytest.raises(ValueError, match=r"shape|dimension"):
            load_dino_costmap(np.ones((1, 196, 384), dtype=np.float32), allow_fixture=True)

    def test_nan_and_inf_detection(self):
        """Arrays containing NaN, +inf, or -inf must be immediately rejected."""
        base_grid = np.linspace(0.1, 0.9, 196).reshape(14, 14)

        # NaN
        nan_grid = base_grid.copy()
        nan_grid[3, 3] = np.nan
        with pytest.raises(ValueError, match=r"NaN|non-finite|finite"):
            load_dino_costmap(nan_grid, allow_fixture=True)

        # +Inf
        pos_inf_grid = base_grid.copy()
        pos_inf_grid[7, 7] = np.inf
        with pytest.raises(ValueError, match=r"NaN|non-finite|finite"):
            load_dino_costmap(pos_inf_grid, allow_fixture=True)

        # -Inf
        neg_inf_grid = base_grid.copy()
        neg_inf_grid[2, 2] = -np.inf
        with pytest.raises(ValueError, match=r"NaN|non-finite|finite"):
            load_dino_costmap(neg_inf_grid, allow_fixture=True)

    def test_out_of_range_costs_clipping(self):
        """Values < 0.0 or > 1.0 are safely clipped to [0.0, 1.0] if variance is preserved."""
        grid = np.linspace(-0.5, 1.5, 196).reshape(14, 14)
        costmap, meta = load_dino_costmap(grid, allow_fixture=True)

        assert costmap.min() >= 0.0
        assert costmap.max() <= 1.0
        assert meta["min_cost"] >= 0.0
        assert meta["max_cost"] <= 1.0
        assert meta["std_cost"] > 1e-4

    def test_quarantine_path_strictly_prohibited(self):
        """Integrity Guard: Quarantine paths must raise ValueError unconditionally."""
        bad_path = "/home/holetown/resource_aware_exploration/_QUARANTINE_FABRICATED_DATA_20260917/pose.csv"
        with pytest.raises(ValueError, match=r"[Qq]uarantine|[Ff]abricat"):
            load_dino_costmap(bad_path, allow_fixture=True)

    def test_fixture_without_allow_fixture_prohibited(self):
        """Fixture tokens without allow_fixture=True must raise ValueError."""
        with tempfile.NamedTemporaryFile(suffix="_tmp_fixture.npy", delete=False) as tmp:
            tmp_path = tmp.name
            np.save(tmp_path, np.linspace(0.1, 0.9, 196).reshape(14, 14))

        try:
            with pytest.raises(ValueError, match=r"[Ff]ixture|--allow-fixture"):
                load_dino_costmap(tmp_path, allow_fixture=False)
        finally:
            if os.path.exists(tmp_path):
                os.remove(tmp_path)


# ==============================================================================
# Suite 4: Artifact Validation (Draft-07 Schema, PNG DPI, LaTeX Syntax)
# ==============================================================================

def validate_wp5_route_metrics_schema(instance: Dict[str, Any]) -> Tuple[bool, List[str]]:
    """Strict programmatic validator for WP5RouteEvaluationMetrics conforming to draft-07 JSON schema."""
    errors = []

    # Required top-level fields
    req_fields = [
        "timestamp", "git_commit", "domain", "model", "metric_evaluated",
        "grid_shape", "start_coordinate", "goal_coordinate",
        "terrain_penalty_beta", "uniform_route", "dino_route", "comparison"
    ]
    for rf in req_fields:
        if rf not in instance:
            errors.append(f"Missing required top-level property: '{rf}'")

    if errors:
        return False, errors

    # Type & constraint checks
    if not isinstance(instance["timestamp"], str) or not instance["timestamp"]:
        errors.append("Property 'timestamp' must be a non-empty string")

    if not isinstance(instance["git_commit"], str) or not instance["git_commit"]:
        errors.append("Property 'git_commit' must be a non-empty string")

    if instance["domain"] not in ["real", "synthetic", "fixture"]:
        errors.append(f"Property 'domain' must be one of ['real', 'synthetic', 'fixture'], got {instance['domain']}")

    if not isinstance(instance["model"], str):
        errors.append("Property 'model' must be a string")

    if instance["metric_evaluated"] not in ["Mz", "Momega"]:
        errors.append(f"Property 'metric_evaluated' must be one of ['Mz', 'Momega'], got {instance['metric_evaluated']}")

    for coord_key in ["grid_shape", "start_coordinate", "goal_coordinate"]:
        val = instance[coord_key]
        if not isinstance(val, list) or len(val) != 2 or not all(isinstance(x, int) for x in val):
            errors.append(f"Property '{coord_key}' must be an array of exactly 2 integers, got {val}")

    if not isinstance(instance["terrain_penalty_beta"], (int, float)):
        errors.append("Property 'terrain_penalty_beta' must be a number")

    # Route checks
    route_req = ["path_length", "cumulative_terrain_cost", "mean_unit_cost", "step_count", "path"]
    for r_name in ["uniform_route", "dino_route"]:
        r_obj = instance.get(r_name)
        if not isinstance(r_obj, dict):
            errors.append(f"Property '{r_name}' must be an object")
            continue

        for r_field in route_req:
            if r_field not in r_obj:
                errors.append(f"'{r_name}' missing required property: '{r_field}'")

        for num_f in ["path_length", "cumulative_terrain_cost", "mean_unit_cost"]:
            if num_f in r_obj and not (isinstance(r_obj[num_f], (int, float)) and math.isfinite(r_obj[num_f])):
                errors.append(f"'{r_name}.{num_f}' must be a finite number")

        if "step_count" in r_obj and not isinstance(r_obj["step_count"], int):
            errors.append(f"'{r_name}.step_count' must be an integer")

        if "path" in r_obj:
            p_val = r_obj["path"]
            if not isinstance(p_val, list):
                errors.append(f"'{r_name}.path' must be a list of coordinates")
            else:
                for idx, pt in enumerate(p_val):
                    if not (isinstance(pt, list) and len(pt) == 2 and all(isinstance(x, int) for x in pt)):
                        errors.append(f"'{r_name}.path[{idx}]' must be a 2-element integer list, got {pt}")

    # Comparison checks
    comp_obj = instance.get("comparison")
    if not isinstance(comp_obj, dict):
        errors.append("Property 'comparison' must be an object")
    else:
        for c_field in ["length_increase_percent", "cost_reduction_percent", "cost_saved_per_extra_length"]:
            if c_field not in comp_obj:
                errors.append(f"'comparison' missing required property: '{c_field}'")
            elif not (isinstance(comp_obj[c_field], (int, float)) and math.isfinite(comp_obj[c_field])):
                errors.append(f"'comparison.{c_field}' must be a finite number")

    return len(errors) == 0, errors


class TestArtifactValidation:
    """Rigorous programmatic validation of generated publication artifacts."""

    def test_existing_results_json_schema(self):
        """Validate existing route_metrics.json against draft-07 JSON schema."""
        metrics_file = WP5_DIR / "results" / "route_metrics.json"
        assert metrics_file.exists(), f"Missing route_metrics.json at {metrics_file}"

        with open(metrics_file, "r", encoding="utf-8") as f:
            data = json.load(f)

        valid, errs = validate_wp5_route_metrics_schema(data)
        assert valid, f"JSON schema validation failed with errors: {errs}"

    def test_existing_results_png_dpi_and_dimensions(self):
        """Validate existing route_comparison.png has DPI >= 300 and valid dimensions."""
        png_file = WP5_DIR / "results" / "route_comparison.png"
        assert png_file.exists(), f"Missing route_comparison.png at {png_file}"

        with Image.open(png_file) as img:
            dpi = img.info.get("dpi")
            assert dpi is not None, "route_comparison.png has no DPI metadata"
            x_dpi, y_dpi = dpi
            assert x_dpi >= 299.0, f"Expected DPI >= 300, got {x_dpi}"
            assert y_dpi >= 299.0, f"Expected DPI >= 300, got {y_dpi}"
            # 8 x 7 inches at 300 DPI = 2400 x 2100 px
            w, h = img.size
            assert w == 2400, f"Expected width 2400 px, got {w}"
            assert h == 2100, f"Expected height 2100 px, got {h}"

    def test_existing_results_latex_table_syntax(self):
        """Validate existing table.tex syntax, environments, and column counts."""
        tex_file = WP5_DIR / "results" / "table.tex"
        assert tex_file.exists(), f"Missing table.tex at {tex_file}"

        with open(tex_file, "r", encoding="utf-8") as f:
            content = f.read()

        # Check environments
        assert content.count(r"\begin{table}") == content.count(r"\end{table}") == 1
        assert content.count(r"\begin{tabular}") == content.count(r"\end{tabular}") == 1

        # Check brace balancing
        assert content.count("{") == content.count("}"), "LaTeX table has unbalanced curly braces"

        # Check tabular columns
        tabular_match = re.search(r"\\begin\{tabular\}\{([a-zA-Z|]+)\}", content)
        assert tabular_match is not None, "Cannot find tabular specifier"
        cols = tabular_match.group(1).replace("|", "")
        num_cols = len(cols)
        assert num_cols == 5, f"Expected 5 columns in tabular, found {num_cols}"

        # Check data rows have 4 '&' separators each (num_cols - 1)
        for line in content.splitlines():
            line_str = line.strip()
            if line_str.endswith(r"\\"):
                amp_count = line_str.count("&")
                assert amp_count == 4, f"Line '{line_str}' has {amp_count} '&' delimiters, expected 4"

    def test_artifact_export_with_varied_parameters(self, tmp_path):
        """Generate artifacts under different configurations and re-validate schema, DPI, and LaTeX."""
        costmap = np.random.RandomState(42).uniform(0.1, 0.9, (14, 14)).astype(np.float64)
        u_res = plan_astar(costmap, (13, 0), (0, 13), mode="uniform", resolution=0.8248)
        d_res = plan_astar(costmap, (13, 0), (0, 13), mode="dino", beta=6.0, resolution=0.8248)

        out_dir = tmp_path / "custom_artifacts"
        artifacts = export_evaluation_artifacts(
            costmap=costmap,
            uniform_result=u_res,
            dino_result=d_res,
            output_dir=out_dir,
            model="dinov2",
            metric_evaluated="Momega",
            beta=6.0,
            dpi=300,
        )

        # 1. JSON check
        with open(artifacts["route_metrics.json"], "r") as f:
            metrics_json = json.load(f)
        valid, errs = validate_wp5_route_metrics_schema(metrics_json)
        assert valid, f"Exported JSON schema invalid: {errs}"
        assert metrics_json["model"] == "dinov2"
        assert metrics_json["metric_evaluated"] == "Momega"
        assert metrics_json["terrain_penalty_beta"] == 6.0

        # 2. DPI check
        with Image.open(artifacts["route_comparison.png"]) as img:
            x_dpi, y_dpi = img.info.get("dpi", (0, 0))
            assert x_dpi >= 299.0

        # 3. LaTeX check
        with open(artifacts["table.tex"], "r") as f:
            tex = f.read()
        assert "DINOV2" in tex
        assert r"\beta=6.0" in tex
        assert tex.count("{") == tex.count("}")


# ==============================================================================
# Suite 5: CLI Error Handling & Flag Combinations
# ==============================================================================

class TestCLIErrorHandlingStress:
    """Stress tests verifying CLI exit codes and error messages for invalid combinations."""

    def run_cli(self, *args: str) -> subprocess.CompletedProcess[str]:
        cmd = [PYTHON_EXEC, str(RUN_EVAL_SCRIPT)] + list(args)
        env = os.environ.copy()
        env.pop("PYTHONPATH", None)
        return subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            env=env,
            cwd=str(REPO_ROOT),
        )

    def test_missing_input_path_exit_code_1(self):
        """CLI with non-existent input must exit with code 1."""
        res = self.run_cli("--input", "/non/existent/path/tokens.npy")
        assert res.returncode == 1
        assert "Input path does not exist" in res.stderr

    def test_quarantined_input_exit_code_2(self):
        """CLI referencing quarantine input must exit with code 2 (Integrity Guard)."""
        res = self.run_cli("--input", "_QUARANTINE_FABRICATED_DATA_20260917/pose.csv")
        assert res.returncode == 2
        assert "INTEGRITY GUARD REJECTION" in res.stderr
        assert "quarantine" in res.stderr.lower()

    def test_quarantined_weights_exit_code_2(self):
        """CLI referencing quarantine weights must exit with code 2 (Integrity Guard)."""
        res = self.run_cli("--weights", "_QUARANTINE_FABRICATED_DATA_20260917/fake.pt")
        assert res.returncode == 2
        assert "INTEGRITY GUARD REJECTION" in res.stderr

    def test_invalid_start_format_exit_code_2(self):
        """CLI with malformed start coordinate format must exit with code 2 (argparse)."""
        for bad_coord in ["invalid", "1", "1,2,3", "foo,bar"]:
            res = self.run_cli("--start", bad_coord)
            assert res.returncode == 2
            assert "Invalid coordinate" in res.stderr

    def test_invalid_model_choice_exit_code_2(self):
        """CLI with invalid model name must exit with code 2 (argparse)."""
        res = self.run_cli("--model", "unsupported_vgg16")
        assert res.returncode == 2
        assert "invalid choice" in res.stderr

    def test_invalid_connectivity_choice_exit_code_2(self):
        """CLI with invalid connectivity must exit with code 2 (argparse)."""
        res = self.run_cli("--connectivity", "6")
        assert res.returncode == 2
        assert "invalid choice" in res.stderr

    def test_out_of_bounds_start_exit_code_3(self):
        """CLI with start coordinates outside grid boundaries must exit with code 3 (Planning Failure)."""
        res = self.run_cli("--start", "50,50", "--allow-fixture")
        assert res.returncode == 3
        assert "PLANNING FAILURE" in res.stderr
        assert "out of bounds" in res.stderr

    def test_out_of_bounds_goal_exit_code_3(self):
        """CLI with goal coordinates outside grid boundaries must exit with code 3 (Planning Failure)."""
        # Positive out of bounds
        res = self.run_cli("--goal", "50,50", "--allow-fixture")
        assert res.returncode == 3
        assert "PLANNING FAILURE" in res.stderr
        assert "out of bounds" in res.stderr

        # Negative out of bounds (quoted with space to pass to argparse)
        res_neg = self.run_cli('--goal= -1,5', "--allow-fixture")
        assert res_neg.returncode == 3
        assert "PLANNING FAILURE" in res_neg.stderr
        assert "out of bounds" in res_neg.stderr

    def test_zero_variance_input_exit_code_2(self, tmp_path):
        """CLI with flat/zero-variance input file must exit with code 2 (Integrity Guard)."""
        flat_file = tmp_path / "flat_costmap.npy"
        np.save(flat_file, np.full((14, 14), 0.5, dtype=np.float64))

        res = self.run_cli("--input", str(flat_file), "--allow-fixture")
        assert res.returncode == 2
        assert "INTEGRITY GUARD REJECTION" in res.stderr
        assert "zero variance" in res.stderr.lower()

    def test_non_finite_input_exit_code_1(self, tmp_path):
        """CLI with NaN or Inf in costmap must be rejected by load_dino_costmap with exit code 1."""
        grid = np.linspace(0.1, 0.8, 196).reshape(14, 14)
        grid[5, 5] = float("inf")
        inf_file = tmp_path / "inf_costmap.npy"
        np.save(inf_file, grid)

        res = self.run_cli("--input", str(inf_file), "--allow-fixture")
        assert res.returncode == 1
        assert "INTEGRITY GUARD REJECTION" in res.stderr
        assert "non-finite" in res.stderr

    def test_start_inside_obstacle_exit_code_3(self, tmp_path):
        """CLI when start cell is an impassable obstacle in a binary grid must exit with code 3."""
        # Binary grid where 0.0 is free and 1.0 is obstacle
        grid = np.zeros((14, 14), dtype=np.float64)
        grid[13, 0] = 1.0  # Start cell is obstacle
        grid[5, 5] = 1.0   # Preserve variance
        obs_file = tmp_path / "start_obstacle.npy"
        np.save(obs_file, grid)

        res = self.run_cli("--input", str(obs_file), "--start", "13,0", "--allow-fixture")
        assert res.returncode == 3
        assert "PLANNING FAILURE" in res.stderr
        assert "obstacle" in res.stderr

    def test_unreachable_goal_exit_code_3(self, tmp_path):
        """CLI when goal is completely walled off by obstacles in a binary grid must exit with code 3."""
        grid = np.zeros((14, 14), dtype=np.float64)
        # Wall off cell (0, 13)
        grid[0, 12] = 1.0
        grid[1, 13] = 1.0
        grid[1, 12] = 1.0
        wall_file = tmp_path / "unreachable.npy"
        np.save(wall_file, grid)

        res = self.run_cli("--input", str(wall_file), "--start", "13,0", "--goal", "0,13", "--allow-fixture")
        assert res.returncode == 3
        assert "PLANNING FAILURE" in res.stderr
        assert "No feasible path" in res.stderr

    def test_valid_execution_with_allow_fixture_exit_code_0(self, tmp_path):
        """Valid CLI run must complete with exit code 0 and create all artifacts."""
        grid = np.linspace(0.1, 0.9, 196).reshape(14, 14)
        valid_file = tmp_path / "valid_costmap.npy"
        np.save(valid_file, grid)
        out_dir = tmp_path / "cli_results"

        res = self.run_cli(
            "--input", str(valid_file),
            "--output", str(out_dir),
            "--start", "13,0",
            "--goal", "0,13",
            "--beta", "4.0",
            "--allow-fixture",
        )
        assert res.returncode == 0
        assert "WP5 Evaluation Completed Successfully" in res.stdout
        assert (out_dir / "route_comparison.png").exists()
        assert (out_dir / "route_metrics.json").exists()
        assert (out_dir / "table.tex").exists()


# ==============================================================================
# Direct script execution entry point
# ==============================================================================

if __name__ == "__main__":
    print("Executing WP5 Adversarial Stress Test Suite...")
    # Run pytest directly on this file
    import pytest
    sys.exit(pytest.main(["-p", "no:anyio", "-v", __file__]))
