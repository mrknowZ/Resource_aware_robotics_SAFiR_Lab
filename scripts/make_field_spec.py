#!/usr/bin/env python3
"""Write a build_test_track.py spec for a FIELD of scattered terrain patches (paper Fig. 5 style test), not lanes.

The paper's field demonstration (Fortin et al., Sec. IV-C) surveys unseen ground and plans across it. Our tracks are
three parallel strips; a field tests the same models and planner on an arrangement they have never seen: round
patches ("blobs", regular polygons) of coarse rock and fine gravel placed at random (seeded), not overlapping, inside a
box, with bare ground between them. Fills (object types, sizes, densities) are the track's own
(build_test_track.SURFACE_FILLS), so the surfaces are the ones the models were trained on.

  make_field_spec.py --box N0 N1 E0 E1 --rock 3 --gravel 3 --radius 3.2 --gap 2.5 --seed 4 --out spec.json

Pure geometry; imports build_test_track only for SURFACE_FILLS (herculesvenv, no simulator connection).
Tests: scripts/tests/test_make_field_spec.py.
"""

if __package__:
    from .field.output_safety import guard_outputs, add_overwrite_argument
else:
    try:
        from field.output_safety import guard_outputs, add_overwrite_argument
    except ModuleNotFoundError:  # file-based test imports from the repository root
        from scripts.field.output_safety import guard_outputs, add_overwrite_argument
import argparse
import json
import math
import random
import sys
from pathlib import Path

SIDES = 16


def blob(n, e, r, sides=SIDES):
    """Regular polygon [[n, e], ...] approximating a circle of radius r centred at (n, e)."""
    return [[round(n + r * math.cos(2 * math.pi * k / sides), 3), round(e + r * math.sin(2 * math.pi * k / sides), 3)]
            for k in range(sides)]


def place_blobs(box, counts, radius, gap, seed, tries=20000):
    """Random non-overlapping centres inside box (n0, n1, e0, e1), each blob fully inside, centre distance >=
    2 * radius + gap. counts: [(surface, k), ...]. Returns [(surface, n, e)] or raises if it cannot fit them."""
    n0, n1, e0, e1 = box
    rng = random.Random(seed)
    want = [s for s, k in counts for _ in range(k)]
    rng.shuffle(want)
    out = []
    for s in want:
        for _ in range(tries):
            n = rng.uniform(n0 + radius, n1 - radius); e = rng.uniform(e0 + radius, e1 - radius)
            if all(math.hypot(n - a, e - b) >= 2 * radius + gap for _, a, b in out):
                out.append((s, n, e))
                break
        else:
            raise SystemExit(f"could not fit {len(want)} blobs of radius {radius} m with gap {gap} m in {box}")
    return out


def make_spec(box, n_rock, n_gravel, radius, gap, seed, fills):
    blobs = place_blobs(box, [("coarse_rock", n_rock), ("fine_gravel", n_gravel)], radius, gap, seed)
    strips = [{"name": f"B{i + 1}", "surface": s, "polygon_ne_m": blob(n, e, radius), "fill": fills[s]}
              for i, (s, n, e) in enumerate(blobs)]
    return {"name": f"field_seed{seed}_r{radius:g}_rock{n_rock}_gravel{n_gravel}", "box_ne_m": list(box),
            "strips": strips}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--box", type=float, nargs=4, required=True, metavar=("N0", "N1", "E0", "E1"))
    ap.add_argument("--rock", type=int, default=3)
    ap.add_argument("--gravel", type=int, default=3)
    ap.add_argument("--radius", type=float, default=3.2, help="blob radius (m); 3.2 m -> ~32 m2, 3 blobs ~ one strip")
    ap.add_argument("--gap", type=float, default=2.5, help="minimum bare ground between blobs (m)")
    ap.add_argument("--seed", type=int, required=True)
    ap.add_argument("--out", type=Path, required=True)
    add_overwrite_argument(ap)
    a = ap.parse_args()
    guard_outputs([a.out], overwrite=a.overwrite)
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from build_test_track import SURFACE_FILLS
    spec = make_spec(tuple(a.box), a.rock, a.gravel, a.radius, a.gap, a.seed, SURFACE_FILLS)
    a.out.write_text(json.dumps(spec, indent=1))
    for st in spec["strips"]:
        c = st["polygon_ne_m"]; n = sum(p[0] for p in c) / len(c); e = sum(p[1] for p in c) / len(c)
        print(f"{st['name']} {st['surface']:12s} centre N {n:.1f} E {e:.1f}")
    print(f"wrote {a.out}")


if __name__ == "__main__":
    main()
