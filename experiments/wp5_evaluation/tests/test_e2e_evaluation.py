"""End-to-End integration tests for WP5 evaluation CLI (run_evaluation.py)."""

import json
import os
from pathlib import Path
import subprocess
import tempfile
import numpy as np
import pytest

REPO_ROOT = Path(__file__).resolve().parents[3]
PYTHON_EXEC = "/home/holetown/resource_aware_exploration/.venv-terrain/bin/python"
RUN_SCRIPT = REPO_ROOT / "experiments" / "wp5_evaluation" / "run_evaluation.py"
LIVE_INPUT_DIR = REPO_ROOT / "experiments" / "dinov3_uav_demo" / "results_live"
QUARANTINE_DIR = REPO_ROOT / "_QUARANTINE_FABRICATED_DATA_20260917"


def _run_cli(args, check=False):
    """Runs run_evaluation.py with clean environment without PYTHONPATH."""
    env = {k: v for k, v in os.environ.items() if k != "PYTHONPATH"}
    cmd = [PYTHON_EXEC, str(RUN_SCRIPT)] + args
    return subprocess.run(
        cmd,
        cwd=str(REPO_ROOT),
        env=env,
        capture_output=True,
        text=True,
        check=check,
    )


# ==============================================================================
# Tier 4: Real-World Application Scenario
# ==============================================================================

def test_e2e_cli_live_evaluation_execution(tmp_path):
    """
    Tier 4: Full end-to-end execution test of run_evaluation.py reading live DINOv3 features,
    producing artifacts, verifying return code 0 and non-zero artifact sizes.
    """
    if not RUN_SCRIPT.exists():
        pytest.skip(f"Master script not yet created: {RUN_SCRIPT}")
    if not LIVE_INPUT_DIR.exists():
        pytest.skip(f"Live input directory not found: {LIVE_INPUT_DIR}")

    out_dir = tmp_path / "live_e2e_output"

    args = [
        "--input", str(LIVE_INPUT_DIR),
        "--output", str(out_dir),
        "--start", "13,0",
        "--goal", "0,13",
        "--beta", "4.0",
        "--allow-fixture",
    ]

    proc = _run_cli(args)
    assert proc.returncode == 0, (
        f"run_evaluation.py failed with exit code {proc.returncode}.\n"
        f"STDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}"
    )

    # Verify all expected artifacts exist and have non-zero size
    png_path = out_dir / "route_comparison.png"
    pdf_path = out_dir / "route_comparison.pdf"
    json_path = out_dir / "route_metrics.json"
    tex_path = out_dir / "table.tex"

    assert png_path.exists() and png_path.stat().st_size > 0, "route_comparison.png missing or empty"
    assert pdf_path.exists() and pdf_path.stat().st_size > 0, "route_comparison.pdf missing or empty"
    assert json_path.exists() and json_path.stat().st_size > 0, "route_metrics.json missing or empty"
    assert tex_path.exists() and tex_path.stat().st_size > 0, "table.tex missing or empty"

    # Verify JSON content validity
    with open(json_path, "r") as f:
        metrics = json.load(f)

    for route_key in ["uniform_route", "dino_route"]:
        assert route_key in metrics, f"Missing '{route_key}' in metrics JSON"
        r_data = metrics[route_key]
        assert "path_length" in r_data or "path_length_m" in r_data
        assert "cumulative_terrain_cost" in r_data


def test_e2e_cli_zero_variance_rejected(tmp_path):
    """Tier 2/4: CLI must reject zero-variance input with non-zero exit code."""
    if not RUN_SCRIPT.exists():
        pytest.skip("run_evaluation.py not yet created")

    # Create dummy zero-variance tokens
    dummy_input_dir = tmp_path / "zero_var_input"
    dummy_input_dir.mkdir(parents=True, exist_ok=True)
    flat_tokens = np.full((196, 384), 0.5, dtype=np.float32)
    np.save(dummy_input_dir / "patch_tokens.npy", flat_tokens)

    out_dir = tmp_path / "zero_var_out"

    args = [
        "--input", str(dummy_input_dir),
        "--output", str(out_dir),
        "--start", "13,0",
        "--goal", "0,13",
        "--allow-fixture",
    ]

    proc = _run_cli(args)
    assert proc.returncode != 0, f"Expected non-zero exit code for zero-variance input, got {proc.returncode}"
    # Verify error output mentions variance
    combined = (proc.stdout + proc.stderr).lower()
    assert "variance" in combined or "degenerate" in combined


def test_e2e_cli_quarantine_path_rejected(tmp_path):
    """Tier 2/4: CLI must reject any input from quarantine directory."""
    if not RUN_SCRIPT.exists():
        pytest.skip("run_evaluation.py not yet created")

    out_dir = tmp_path / "quarantine_out"
    args = [
        "--input", str(QUARANTINE_DIR),
        "--output", str(out_dir),
        "--allow-fixture",
    ]

    proc = _run_cli(args)
    assert proc.returncode != 0, "CLI must reject quarantine directory input"


def test_e2e_cli_help_flag():
    """Verify --help flag exits 0 and displays CLI options."""
    if not RUN_SCRIPT.exists():
        pytest.skip("run_evaluation.py not yet created")

    proc = _run_cli(["--help"])
    assert proc.returncode == 0
    help_text = proc.stdout.lower()
    assert "--input" in help_text
    assert "--output" in help_text
    assert "--start" in help_text
    assert "--goal" in help_text
    assert "--beta" in help_text
