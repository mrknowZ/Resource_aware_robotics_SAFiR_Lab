#!/usr/bin/env python3
"""Bake a 16-bit Unreal Landscape heightmap with REAL, measured surface roughness.

WHY A LANDSCAPE, AND NOT MESHES
-------------------------------
Every environment this project has used gave the robot a flat collision surface.
The previous forest builder describes its ground as a continuous collision plane,
and an attempt to add roughness by half-burying meshes in that plane ejected the
vehicle at 170 m/s: the wheel contacted a point inside two overlapping static
bodies and the solver applied a huge depenetration impulse. The driver was fine
for 11.6 s at 0.87 m/s and broke the instant it entered the first band with
bumps.

A Landscape is a heightfield -- the physics engine's native terrain primitive.
It cannot interpenetrate itself, collision follows the surface exactly, and the
failure mode above is structurally impossible.

WHERE THE ROUGHNESS COMES FROM
------------------------------
Not invented noise: the displacement channel of CC0 photoscanned surfaces in
simulation/hercules/assets_cc0. Measured standard deviation over each map:

    Ground054  0.104      Grass004   0.144
    Gravel023  0.150      Rock030    0.220

so the roughness ordering is a property of real scanned ground rather than a
number chosen to make the experiment work. The same scans supply the colour and
normal maps the aerial camera sees, so appearance and geometry come from one
source and genuinely correspond.

Grass and Gravel are close (0.144 vs 0.150). --separation stretches the zones
apart if you want them cleanly distinguishable; leaving it at 1.0 keeps the
scans honest and accepts that two surfaces may be genuinely hard to tell apart,
which is a finding rather than a fault.

LAYOUT
------
Transverse zones across the driving direction, so one straight run crosses every
surface repeatedly. Two spatial scales are summed:

  * coarse relief -- metre-scale undulation, keeps the terrain drivable and
    stops the label being a pure texture measurement
  * surface detail -- the photoscan, tiled and scaled so its structure lands in
    the centimetre range a 333 Hz IMU integrates over the 1-30 Hz band

Output is a 16-bit greyscale PNG sized to an Unreal landscape resolution
(505, 1009, 2017 ... = n*127+1 quads plus one), plus a JSON manifest recording
the zone boundaries in metres so labels can be checked against ground truth.

IMPORTING (one step, in the editor)
-----------------------------------
  Landscape mode -> New -> Import from File -> pick the PNG
  Scale X/Y = 25   (0.25 m per quad: sub-metre bumps cannot exist at the
                    default 100, which is why they must be set here)
  Scale Z  = as printed by this script
  Then on the Landscape actor: Collision Mip Level = 0, or the physics surface
  is coarser than the visible one and the wheels feel a smoothed version of
  what the camera sees.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image

ASSETS = Path(__file__).resolve().parents[1] / "assets_cc0"

# name, asset id, vertical gain applied to its displacement
ZONES = [
    ("Ground", "Ground054", 1.0),
    ("Grass",  "Grass004",  1.0),
    ("Gravel", "Gravel023", 1.0),
    ("Rock",   "Rock030",   1.0),
]


def load_displacement(asset: str) -> np.ndarray:
    """Return the photoscan displacement as float in 0..1."""
    p = ASSETS / asset / f"{asset}_1K-PNG_Displacement.png"
    if not p.is_file():
        raise SystemExit(f"missing displacement map: {p}")
    im = Image.open(p)
    d = np.asarray(im, dtype=np.float64)
    if d.ndim == 3:
        d = d.mean(axis=2)
    d /= 65535.0 if im.mode in ("I;16", "I") else 255.0
    return d - d.mean()          # zero-mean: gain then sets amplitude directly


def tile_to(src: np.ndarray, shape: tuple[int, int]) -> np.ndarray:
    ry = int(np.ceil(shape[0] / src.shape[0]))
    rx = int(np.ceil(shape[1] / src.shape[1]))
    return np.tile(src, (ry, rx))[:shape[0], :shape[1]]


def coarse_relief(shape, quad_m: float, amp_m: float, seed: int) -> np.ndarray:
    """Smooth metre-scale undulation, summed over a few octaves."""
    rng = np.random.default_rng(seed)
    out = np.zeros(shape)
    total = 0.0
    for wavelength_m, weight in ((60.0, 1.0), (25.0, 0.5), (11.0, 0.25)):
        n = max(2, int(min(shape) * quad_m / wavelength_m))
        low = rng.standard_normal((n, n))
        img = Image.fromarray(low.astype(np.float32), mode="F").resize(
            (shape[1], shape[0]), Image.BICUBIC)
        out += weight * np.asarray(img, dtype=np.float64)
        total += weight
    out /= total
    s = out.std()
    return out / s * amp_m if s > 0 else out


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", default=str(Path(__file__).with_name("landscape_heightmap.png")))
    ap.add_argument("--size", type=int, default=1009,
                    help="landscape resolution; n*63+1 or n*127+1 (505, 1009, 2017)")
    ap.add_argument("--quad-m", type=float, default=0.25,
                    help="ground size of one quad; 0.25 m lets centimetre bumps exist")
    ap.add_argument("--zone-m", type=float, default=15.0, help="width of each surface band")
    ap.add_argument("--detail-amp-m", type=float, default=0.045,
                    help="peak-ish amplitude of the photoscan detail, in metres")
    ap.add_argument("--relief-amp-m", type=float, default=0.55,
                    help="amplitude of the coarse drivable undulation, in metres")
    ap.add_argument("--separation", type=float, default=1.0,
                    help=">1 stretches the zones apart in roughness; 1.0 keeps the "
                         "scans as measured")
    ap.add_argument("--detail-tile-m", type=float, default=2.0,
                    help="ground size one photoscan tile covers")
    ap.add_argument("--seed", type=int, default=20260923)
    a = ap.parse_args()

    # Unreal landscape resolutions are (components * quads_per_component) + 1,
    # and quads_per_component is 63 or 127. 505 = 8*63+1, 1009 = 16*63+1,
    # 1017 = 8*127+1, 2017 = 32*63+1.
    if (a.size - 1) % 63 and (a.size - 1) % 127:
        raise SystemExit(f"--size must be n*63+1 or n*127+1 (got {a.size}); "
                         f"try 505, 1009, 1017 or 2017")
    shape = (a.size, a.size)
    extent_m = a.size * a.quad_m
    print(f"landscape {a.size}x{a.size} quads at {a.quad_m} m = {extent_m:.1f} m square")

    # Photoscan detail, resampled so one tile covers detail_tile_m of ground.
    px_per_tile = max(8, int(a.detail_tile_m / a.quad_m))
    disp = {}
    for name, asset, gain in ZONES:
        d = load_displacement(asset)
        small = np.asarray(Image.fromarray(d.astype(np.float32), mode="F")
                           .resize((px_per_tile, px_per_tile), Image.BILINEAR),
                           dtype=np.float64)
        disp[name] = (tile_to(small, shape), gain, float(d.std()))

    # Rank zones by measured roughness so the ordering is the scans', not mine.
    order = sorted(ZONES, key=lambda z: disp[z[0]][2])
    base_std = np.mean([disp[n][2] for n, _, _ in ZONES])

    height = coarse_relief(shape, a.quad_m, a.relief_amp_m, a.seed)

    n_zones = int(np.ceil(extent_m / a.zone_m))
    zone_px = max(1, int(a.zone_m / a.quad_m))
    manifest = []
    detail = np.zeros(shape)
    for z in range(n_zones):
        y0, y1 = z * zone_px, min(shape[0], (z + 1) * zone_px)
        if y0 >= shape[0]:
            break
        name, asset, gain = order[z % len(order)]
        d, g, sd = disp[name]
        # separation stretches each zone's amplitude away from the mean
        amp = a.detail_amp_m * g * (1.0 + (sd / base_std - 1.0) * a.separation)
        detail[y0:y1, :] = d[y0:y1, :] / max(sd, 1e-9) * amp
        manifest.append({
            "zone": z, "surface": name, "asset": asset,
            "y_start_m": round(y0 * a.quad_m - extent_m / 2, 3),
            "y_end_m": round(y1 * a.quad_m - extent_m / 2, 3),
            "scan_displacement_std": round(sd, 4),
            "applied_amplitude_m": round(amp, 4),
        })

    height = height + detail

    lo, hi = float(height.min()), float(height.max())
    span = max(hi - lo, 1e-6)
    # Unreal maps 0..65535 onto +/-256 * ScaleZ/100 around the midpoint.
    scale_z = span / 512.0 * 100.0
    u16 = np.clip((height - lo) / span * 65535.0, 0, 65535).astype(np.uint16)
    Image.fromarray(u16, mode="I;16").save(a.out)

    man = {
        "heightmap": a.out, "size_px": a.size, "quad_m": a.quad_m,
        "extent_m": round(extent_m, 2),
        "height_range_m": [round(lo, 4), round(hi, 4)],
        "import_scale_xy": a.quad_m * 100.0,
        "import_scale_z": round(scale_z, 6),
        "detail_amp_m": a.detail_amp_m, "relief_amp_m": a.relief_amp_m,
        "separation": a.separation, "zone_m": a.zone_m,
        "roughness_order_smoothest_first": [n for n, _, _ in order],
        "zones": manifest,
    }
    mp = Path(a.out).with_suffix(".json")
    mp.write_text(json.dumps(man, indent=2) + "\n")

    print(f"height range {lo:+.3f} .. {hi:+.3f} m (span {span:.3f} m)")
    print(f"zones of {a.zone_m} m, order: {' < '.join(n for n, _, _ in order)}")
    for m in manifest[:len(order)]:
        print(f"  {m['surface']:<7} y {m['y_start_m']:8.2f}..{m['y_end_m']:8.2f} m   "
              f"scan std {m['scan_displacement_std']:.4f}  amplitude {m['applied_amplitude_m']:.4f} m")
    print()
    print("IMPORT SETTINGS -- Landscape mode > New > Import from File")
    print(f"  heightmap     {a.out}")
    print(f"  Scale X / Y   {a.quad_m * 100.0:.1f}")
    print(f"  Scale Z       {scale_z:.6f}")
    print("  then set Collision Mip Level = 0 on the Landscape actor")
    print(f"wrote manifest {mp}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
