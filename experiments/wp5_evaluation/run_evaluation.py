#!/usr/bin/env python3
"""WP5 Master CLI Evaluation Script: Map and Route Evaluation.

Executes Work Package 5 end-to-end:
1. Parses DINO spatial tokens / predictions into a unified 2D terrain costmap C(r, c).
2. Computes A* routes under uniform baseline vs. DINO-aware terrain costs.
3. Automatically exports static high-resolution figures (PNG, PDF), LaTeX tables, and JSON/CSV metrics.
4. Strictly enforces Research Integrity (AGENTS.md): zero-variance rejection, fixture enforcement, quarantine guard.

Exit Codes:
    0: Successful execution with all publication artifacts generated.
    1: Invalid CLI arguments or missing files.
    2: Zero-variance or corrupted input detected (Integrity Guard triggered).
    3: Planning failure (no feasible path between start and goal).
"""

from __future__ import annotations

import argparse
from pathlib import Path
import sys
from typing import Tuple

# Add parent directory to path if run directly as a script
_CURRENT_DIR = Path(__file__).resolve().parent
_REPO_ROOT = _CURRENT_DIR.parents[1]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from experiments.wp5_evaluation.costmap import DEFAULT_RESOLUTION_M, load_dino_costmap
from experiments.wp5_evaluation.planner import plan_astar
from experiments.wp5_evaluation.visualize import export_evaluation_artifacts


def parse_coord(coord_str: str) -> Tuple[int, int]:
    """Parses 'row,col' string into a tuple of ints."""
    try:
        parts = [int(p.strip()) for p in coord_str.split(",")]
        if len(parts) != 2:
            raise ValueError
        return (parts[0], parts[1])
    except Exception as err:
        raise argparse.ArgumentTypeError(f"Invalid coordinate '{coord_str}'. Expected format 'row,col', e.g. '13,0'") from err


def build_parser() -> argparse.ArgumentParser:
    """Builds the CLI argument parser for WP5 evaluation."""
    parser = argparse.ArgumentParser(
        description="WP5 Map and Route Evaluation for UAV-Assisted Terrain Awareness",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument(
        "--input",
        type=str,
        default="experiments/dinov3_uav_demo/results_live",
        help="Path to spatial patch tokens (.npy), 2D costmap (.npy), or directory",
    )
    parser.add_argument(
        "--output",
        type=str,
        default="experiments/wp5_evaluation/results",
        help="Directory to write publication artifacts (PNG, PDF, JSON, CSV, TeX)",
    )
    parser.add_argument(
        "--weights",
        type=str,
        default=None,
        help="Optional path to trained PyTorch regression head checkpoint (.pt)",
    )
    parser.add_argument(
        "--model",
        type=str,
        choices=["dinov3", "dinov2", "resnet18"],
        default="dinov3",
        help="Backbone representation model evaluated",
    )
    parser.add_argument(
        "--metric",
        type=str,
        choices=["Mz", "Momega"],
        default="Mz",
        help="Terrain cost target metric evaluated",
    )
    parser.add_argument(
        "--start",
        type=parse_coord,
        default=(13, 0),
        help="Start coordinate as 'row,col'",
    )
    parser.add_argument(
        "--goal",
        type=parse_coord,
        default=(0, 13),
        help="Goal coordinate as 'row,col'",
    )
    parser.add_argument(
        "--beta",
        type=float,
        default=4.0,
        help="Terrain roughness penalty multiplier for DINO planner",
    )
    parser.add_argument(
        "--connectivity",
        type=int,
        choices=[4, 8],
        default=8,
        help="Grid connectivity for A* planner",
    )
    parser.add_argument(
        "--resolution",
        type=float,
        default=DEFAULT_RESOLUTION_M,
        help="Cell ground resolution in meters",
    )
    parser.add_argument(
        "--allow-fixture",
        action="store_true",
        default=False,
        help="Explicit flag required to evaluate synthetic test fixtures",
    )
    parser.add_argument(
        "--dpi",
        type=int,
        default=300,
        help="Resolution for static plot rendering (>= 300 DPI)",
    )
    return parser


def main() -> int:
    parser = build_parser()
    try:
        args = parser.parse_args()
    except Exception as err:
        print(f"[ERROR] CLI parsing failure: {err}", file=sys.stderr)
        return 1

    # Check quarantine guard early
    for check_arg in [args.input, args.weights if args.weights else ""]:
        if "_QUARANTINE_FABRICATED_DATA_20260917" in str(check_arg):
            print(
                "[INTEGRITY GUARD REJECTION] Access to quarantined fabricated data "
                "(_QUARANTINE_FABRICATED_DATA_20260917) is strictly prohibited by AGENTS.md.",
                file=sys.stderr,
            )
            return 2

    input_path = Path(args.input)
    if not input_path.exists():
        print(f"[ERROR] Input path does not exist: {args.input}", file=sys.stderr)
        return 1

    print("=" * 70)
    print("Work Package 5: Map and Route Evaluation")
    print(f"  Input:        {args.input}")
    print(f"  Output:       {args.output}")
    print(f"  Model:        {args.model} | Metric: {args.metric}")
    print(f"  Start:        {args.start} -> Goal: {args.goal}")
    print(f"  Beta:         {args.beta} | Connectivity: {args.connectivity}")
    print(f"  Allow-Fixture: {args.allow_fixture}")
    print("=" * 70)

    # 1. Ingest tokens and build 2D costmap with Integrity checks
    try:
        costmap, meta = load_dino_costmap(
            tokens_path=args.input,
            weights_path=args.weights,
            allow_fixture=args.allow_fixture,
        )
    except ValueError as err:
        err_msg = str(err)
        print(f"[INTEGRITY GUARD REJECTION] {err_msg}", file=sys.stderr)
        if "zero variance" in err_msg.lower() or "quarantine" in err_msg.lower():
            return 2
        return 1
    except Exception as err:
        print(f"[ERROR] Costmap loading failed: {err}", file=sys.stderr)
        return 1

    h, w = costmap.shape
    print(f"[COSTMAP] Loaded {h}x{w} grid. Range: [{meta['min_cost']:.4f}, {meta['max_cost']:.4f}], std: {meta['std_cost']:.4f}")

    # 2. Compute Uniform baseline path
    try:
        uniform_result = plan_astar(
            costmap=costmap,
            start=args.start,
            goal=args.goal,
            mode="uniform",
            beta=0.0,
            resolution=args.resolution,
            connectivity=args.connectivity,
        )
    except ValueError as err:
        print(f"[PLANNING FAILURE] Uniform planner failed: {err}", file=sys.stderr)
        return 3

    # 3. Compute DINO-aware path
    try:
        dino_result = plan_astar(
            costmap=costmap,
            start=args.start,
            goal=args.goal,
            mode="dino",
            beta=args.beta,
            resolution=args.resolution,
            connectivity=args.connectivity,
        )
    except ValueError as err:
        print(f"[PLANNING FAILURE] DINO planner failed: {err}", file=sys.stderr)
        return 3

    # 4. Generate Publication Artifacts
    domain_label = "fixture" if (args.allow_fixture or meta.get("is_fixture", False)) else "real"
    try:
        artifacts = export_evaluation_artifacts(
            costmap=costmap,
            uniform_result=uniform_result,
            dino_result=dino_result,
            output_dir=args.output,
            resolution=args.resolution,
            dpi=args.dpi,
            domain=domain_label,
            model=args.model,
            metric_evaluated=args.metric,
            beta=args.beta,
            start=args.start,
            goal=args.goal,
        )
    except Exception as err:
        print(f"[ERROR] Artifact export failed: {err}", file=sys.stderr)
        return 1

    # 5. Summary Display
    u_len = uniform_result["path_length_m"]
    u_cost = uniform_result["cumulative_terrain_cost"]
    d_len = dino_result["path_length_m"]
    d_cost = dino_result["cumulative_terrain_cost"]

    cost_red = ((u_cost - d_cost) / u_cost * 100.0) if u_cost > 0 else 0.0
    len_inc = ((d_len - u_len) / u_len * 100.0) if u_len > 0 else 0.0

    print("\n" + "-" * 70)
    print(f"Uniform Baseline Path: Length = {u_len:.2f} m, Cumulative Terrain Cost = {u_cost:.2f}")
    print(f"DINO-Aware Path:       Length = {d_len:.2f} m, Cumulative Terrain Cost = {d_cost:.2f}")
    print(f"Results: Cost Reduction = {cost_red:.1f}% | Length Increase = {len_inc:+.1f}%")
    print("-" * 70)
    print("Generated Artifacts:")
    for name, path in artifacts.items():
        print(f"  - [{name.upper()}] {path}")
    print("=" * 70)
    print("WP5 Evaluation Completed Successfully.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
