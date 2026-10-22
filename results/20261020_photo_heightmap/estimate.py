#!/usr/bin/env python3
"""Height map from the UAV photo alone (Depth Anything V2) vs from the UAV depth image, under PROTOCOL.md (SIMULATION, 2026-10-20).

Per survey photo C/E/W (experiments/20261014_lake_survey): Depth Anything V2 Large (GPU, pinned revision) -> relative
inverse depth d on the 1280 px photo -> resampled to 0.25 m -> trees removed by grey opening (15 m, as the true DEM)
-> sampled onto the world.npz grid; each cell from the photo whose centre is nearest.
Height h = s*d + t: A oracle (s, t per photo vs the true DEM), B transfer (s from photo C; only the mean matched).
Outputs (this folder): photo_dem.npz, metrics.json, dem_features_{A,B}/dem_features.npz, fig_photo_to_heightmap.png
Run: .venv-terrain/bin/python results/20261020_photo_heightmap/estimate.py
"""
import importlib.util
import json
import math
from pathlib import Path

import numpy as np
import torch
from PIL import Image
from scipy.ndimage import grey_opening, map_coordinates, uniform_filter

OUT = Path(__file__).resolve().parent
REPO = OUT.parents[1]
SURV = REPO / "experiments/20261014_lake_survey"
WORLD = REPO / "results/20261015_explorer/world.npz"
MODEL, REV = "depth-anything/Depth-Anything-V2-Large-hf", "7581137eff8d4e94f6e796d3baea0e9fa79b22d2"
RES, WIN_M, INPUT_PX = 0.25, 15.0, 1036          # 1036 = 74 x 14 (ViT patch)


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


def disparity(model, proc, img, dev):
    x = proc(images=img, return_tensors="pt", size={"height": INPUT_PX, "width": INPUT_PX},
             do_resize=True, keep_aspect_ratio=False).to(dev)
    with torch.no_grad():
        d = model(**x).predicted_depth                                  # (1, h, w) relative inverse depth
    d = torch.nn.functional.interpolate(d[None], size=img.size[::-1], mode="bicubic", align_corners=False)[0, 0]
    return d.float().cpu().numpy()


def slope_deg(elev):
    k = int(round(2.0 / RES))
    ef = np.where(np.isfinite(elev), elev, np.nanmean(elev))
    gn, ge = np.gradient(uniform_filter(ef, k), RES)
    s = np.degrees(np.arctan(np.hypot(gn, ge))); s[~np.isfinite(elev)] = np.nan
    return s


def stats(a, b):
    ok = np.isfinite(a) & np.isfinite(b)
    a, b = a[ok], b[ok]
    return {"n": int(ok.sum()), "rmse": float(np.sqrt(np.mean(((a - a.mean()) - (b - b.mean())) ** 2))),
            "r": float(np.corrcoef(a, b)[0, 1])}


def main():
    from transformers import AutoImageProcessor, AutoModelForDepthEstimation
    dev = "cuda" if torch.cuda.is_available() else "cpu"
    print("device:", dev)
    if dev != "cuda":
        print("WARNING: falling back to CPU (no CUDA)")
    proc = AutoImageProcessor.from_pretrained(MODEL, revision=REV)
    model = AutoModelForDepthEstimation.from_pretrained(MODEL, revision=REV).to(dev).eval()
    w = dict(np.load(WORLD))
    north, east, cls, true = w["north"], w["east"], w["cls"], w["elev"]
    NN, EE = np.meshgrid(north, east, indexing="ij")
    land = (cls == 1) | (cls == 2)
    dgrid = np.full(true.shape, np.nan); owner = np.full(true.shape, "", "<U1"); best = np.full(true.shape, np.inf)
    raw = {}
    for p in "CEW":
        m = json.loads((SURV / p / "top_meta.json").read_text())
        img = Image.open(SURV / p / "top_scene.png").convert("RGB")
        W = img.size[0]
        mpp = 2 * m["alt_above_husky"] * math.tan(math.radians(m.get("fov_deg", 60)) / 2) / W
        d = disparity(model, proc, img, dev)
        raw[p] = d
        # resample the photo to 0.25 m, remove trees (opening of the height-like disparity), then to the world grid
        k = RES / mpp
        n_px = int(W / k)
        d25 = np.asarray(Image.fromarray(d).resize((n_px, n_px), Image.BILINEAR))
        win = max(5, int(round(WIN_M / RES)) | 1)
        g25 = grey_opening(d25, size=(win, win))
        c = (W / 2 + (EE - m["drone_global"][1]) / mpp) / k
        r = (W / 2 - (NN - m["drone_global"][0]) / mpp) / k
        inside = (c >= 0) & (c <= n_px - 1) & (r >= 0) & (r <= n_px - 1)
        val = map_coordinates(g25, [np.clip(r, 0, n_px - 1), np.clip(c, 0, n_px - 1)], order=1)
        dist = np.hypot(NN - m["drone_global"][0], EE - m["drone_global"][1])
        take = inside & (dist < best)
        dgrid[take] = val[take]; owner[take] = p; best[take] = dist[take]
        print(f"{p}: disparity range {d.min():.2f}..{d.max():.2f}, {mpp:.4f} m/px")
    # scale/offset fits on land cells with a true height
    fit = {}
    for p in "CEW":
        sel = (owner == p) & land & np.isfinite(true) & np.isfinite(dgrid)
        A = np.c_[dgrid[sel], np.ones(sel.sum())]
        s, t = np.linalg.lstsq(A, true[sel], rcond=None)[0]
        fit[p] = {"s_oracle": float(s), "t_oracle": float(t), "n": int(sel.sum()),
                  "mean_true": float(true[sel].mean()), "mean_d": float(dgrid[sel].mean())}
    elevA = np.full(true.shape, np.nan); elevB = np.full(true.shape, np.nan)
    sC = fit["C"]["s_oracle"]
    for p in "CEW":
        o = owner == p
        elevA[o] = fit[p]["s_oracle"] * dgrid[o] + fit[p]["t_oracle"]
        elevB[o] = sC * dgrid[o] + (fit[p]["mean_true"] - sC * fit[p]["mean_d"])
    flat = np.where(np.isfinite(true), np.nanmean(true), np.nan)                 # flat-ground reference
    sl_true, sl_A, sl_B = slope_deg(true), slope_deg(elevA), slope_deg(elevB)
    metrics = {"model": MODEL, "revision": REV, "input_px": INPUT_PX, "fit": fit, "height": {}, "slope": {}}
    for name, e, s in (("A_oracle", elevA, sl_A), ("B_transfer", elevB, sl_B)):
        metrics["height"][name] = {"land_all": stats(e[land], true[land]),
                                   **{f"land_{p}": stats(e[land & (owner == p)], true[land & (owner == p)]) for p in "CEW"},
                                   "water": stats(e[cls == 0], true[cls == 0])}
        ok = land & np.isfinite(s) & np.isfinite(sl_true)
        metrics["slope"][name] = {"mae_deg": float(np.mean(np.abs(s[ok] - sl_true[ok]))),
                                  "r": float(np.corrcoef(s[ok], sl_true[ok])[0, 1]),
                                  "median_true_deg": float(np.median(sl_true[ok])), "median_est_deg": float(np.median(s[ok]))}
    metrics["height"]["flat_ground"] = {"land_all_rmse": float(np.sqrt(np.nanmean((true[land] - np.nanmean(true[land])) ** 2)))}
    # segment features (same 4 m travel-up patch as results/20261020_predictor_dem) for each height map
    bd = load_module("bd", REPO / "results/20261020_predictor_dem/build_dem_inputs.py")
    import csv
    lanes = {l["lane"]: l for l in json.loads((bd.LAKE / "lanes.json").read_text())["lanes"]}
    segs = list(csv.DictReader((bd.LAKE / "readings_segments.csv").open()))
    metrics["segment_grade"] = {}
    for name, e in (("true", true), ("A_oracle", elevA), ("B_transfer", elevB)):
        ww = {"north": north, "east": east, "elev": e}
        ids, F, P = [], [], []
        for s in segs:
            l = lanes[s["lane"]]
            yaw = math.atan2(l["end"][1] - l["start"][1], l["end"][0] - l["start"][0])
            z, fwd, rgt = bd.dem_patch(ww, float(s["in_n_mid"]), float(s["in_e_mid"]), yaw)
            ids.append(f"{s['drive']}_k{int(s['k']):02d}"); F.append(bd.features(z, fwd, rgt)); P.append(z.astype(np.float32))
        F = np.array(F)
        meas = np.array([float(s["out_grade_deg"] or "nan") for s in segs])
        cr = np.array([s["phase"] == "cruise" for s in segs]) & np.isfinite(F).all(1) & np.isfinite(meas)
        metrics["segment_grade"][name] = {"n": int(cr.sum()), "r": float(np.corrcoef(F[cr, 0], meas[cr])[0, 1]),
                                          "rmse_deg": float(np.sqrt(np.mean((F[cr, 0] - meas[cr]) ** 2))),
                                          "n_nan_patches": int((~np.isfinite(F).all(1)).sum())}
        if name != "true":
            d = OUT / f"dem_features_{name[0]}"; d.mkdir(exist_ok=True)
            np.savez_compressed(d / "dem_features.npz", seg_id=np.array(ids), dem4=F, names=np.array(bd.NAMES),
                                patches=np.stack(P), note=f"photo-only DEM ({name}), Depth Anything V2 Large")
    g = np.array([float(s["out_grade_deg"] or "nan") for s in segs if s["phase"] == "cruise"])
    metrics["segment_grade"]["flat_ground_rmse_deg"] = float(np.sqrt(np.nanmean(g ** 2)))     # grade = 0 everywhere
    (OUT / "metrics.json").write_text(json.dumps(metrics, indent=1))
    np.savez_compressed(OUT / "photo_dem.npz", north=north, east=east, elev_A=elevA, elev_B=elevB, disparity=dgrid,
                        owner=owner, note="photo-only DEM, Depth Anything V2 Large; A oracle s,t per photo; B s from C")
    np.savez_compressed(OUT / "raw_disparity.npz", **raw)
    print(json.dumps({k: metrics[k] for k in ("height", "slope", "segment_grade")}, indent=1))


if __name__ == "__main__":
    main()
