#!/usr/bin/env python3
"""Validate a generated Jackal J100 glTF without third-party packages."""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Sequence

from generate_j100_gltf import GenerationError, validate_gltf_files


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("gltf", type=Path, help="generated J100 .gltf file")
    args = parser.parse_args(argv)
    try:
        summary = validate_gltf_files(args.gltf)
    except GenerationError as exc:
        raise SystemExit(f"invalid: {exc}") from exc
    print(
        f"valid J100 rig: {summary['bones']} bones, {summary['primitives']} primitives, "
        f"{summary['triangles']} triangles, {summary['vertices']} vertices"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
