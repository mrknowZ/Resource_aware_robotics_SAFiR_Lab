#!/usr/bin/env python3
"""Build Graphify's VS Code artifacts locally with online summaries disabled."""
from pathlib import Path
import runpy
import sys

from graphify.ai import Summarizer


def main():
    # Graphify 0.4.41 enables remote summaries even for vscode-build AST mode.
    # Use its existing heuristic fallback without modifying the installed engine.
    Summarizer.is_available = lambda self: False
    root = Path(__file__).resolve().parents[1]
    sys.argv = [
        "graphify", "vscode-build", str(root), "--granularity", "low",
        "--entry-points", "main,generate_launch_description",
    ]
    runpy.run_module("graphify", run_name="__main__")


if __name__ == "__main__":
    main()
