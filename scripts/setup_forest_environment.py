#!/usr/bin/env python3
"""Forest Environment Setup and Verification Script for HERCULES.

Verifies the installation of the photorealistic Forest asset pack
(Epic Fab Chestnuts Pack / Aesculus hippocastanum) for HERCULES in Blocks.uproject.
"""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

HERCULES_WS = Path("/home/holetown/hercules_ws")
BLOCKS_CONTENT = HERCULES_WS / "HERCULES/Unreal/Environments/Blocks/Content"
FOREST_PACK_DIR = BLOCKS_CONTENT / "Chestnuts_Pack"
FAB_LISTING_URL = "https://www.fab.com/listings/d35f1b79-cc72-485c-947c-fbe524273254"


def check_forest_pack() -> tuple[bool, list[Path]]:
    """Check if Chestnuts_Pack directory exists and locate any .umap levels."""
    if not FOREST_PACK_DIR.exists():
        return False, []
    
    umaps = list(FOREST_PACK_DIR.rglob("*.umap"))
    return True, umaps


def scan_downloads_for_pack() -> list[Path]:
    """Check common download locations for potential forest archive files."""
    download_dirs = [
        Path.home() / "Downloads",
        Path.home() / "Downloads/Fab",
        Path("/media/holetown/F0FD-3C17"),
    ]
    candidates = []
    for d in download_dirs:
        if d.exists():
            for p in d.glob("*[Cc]hestnut*"):
                candidates.append(p)
            for p in d.glob("*[Ff]orest*"):
                candidates.append(p)
    return candidates


def main() -> int:
    parser = argparse.ArgumentParser(description="HERCULES Forest Environment Setup & Verifier")
    parser.add_argument("--check", action="store_true", help="Check status of forest pack installation")
    args = parser.parse_args()

    exists, umaps = check_forest_pack()

    print("=" * 60)
    print(" HERCULES Photorealistic Forest Environment Status")
    print("=" * 60)
    print(f"Target Directory: {FOREST_PACK_DIR}")

    if exists:
        print("\n[OK] Chestnuts_Pack directory found.")
        if umaps:
            print(f"Found {len(umaps)} map(s) inside Chestnuts_Pack:")
            for m in umaps:
                rel = m.relative_to(BLOCKS_CONTENT)
                print(f"  - /Game/{rel.as_posix()[:-5]}")
        else:
            print("[INFO] No .umap files directly found in Chestnuts_Pack (assets only).")
            print("You can place assets into a custom landscape map or load the pack's demo map.")
        return 0
    else:
        print("\n[NOT FOUND] Chestnuts_Pack is not installed yet.")
        print(f"\nOfficial HERCULES listing on Epic Fab:")
        print(f"  URL: {FAB_LISTING_URL}")
        print("  Price: Free (requires Epic Games account)")
        print("\nRequired Installation Path:")
        print(f"  {FOREST_PACK_DIR}")

        candidates = scan_downloads_for_pack()
        if candidates:
            print("\nPotential candidate archives found on system:")
            for c in candidates:
                print(f"  - {c}")
            print("\nIf one of these is your downloaded pack, extract it to:")
            print(f"  {FOREST_PACK_DIR}")
        else:
            print("\nNo forest archive detected in ~/Downloads.")
            print("\nTo set up the environment:")
            print("  1. Open the listing: https://www.fab.com/listings/d35f1b79-cc72-485c-947c-fbe524273254")
            print("  2. Click 'Add to My Library' with your Epic Games account.")
            print("  3. Download via Epic Games Launcher on Windows/macOS (target UE 5.2 or closest).")
            print(f"  4. Copy the 'Chestnuts_Pack' folder to:\n     {FOREST_PACK_DIR}")
            print("  5. Re-run this check script: python3 scripts/setup_forest_environment.py --check")
        return 1


if __name__ == "__main__":
    sys.exit(main())
