"""Render the model-input sheet for one candidate path (PIL only; SIMULATION, 2026-10-15).

Shows how the supervisor's inputs reach the explorer's model and what comes out:
  INPUTS   drone survey photo (the UAV view) -> surface map + elevation map, the planned path x and speed x-dot
  MODEL    per 2.5 m segment: time = length / speed; modelled battery energy from slope + surface (Husky A200 model);
           vibration from the surface table; risk = slope and clearance; new area from what the sensor would see
  OUTPUTS  totals, risk gate, battery check (B4) and the score.
The drone patches are displayed so the reader sees the ground under each segment; in the explorer they enter only
through the surface and elevation maps built from the same survey (the image model of the predictor study added
little, results/20261015_predictor/RESULTS.md).
"""
import json
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFont

from .planner import path_outcomes

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONTB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
BG, FG, MUTED, ACC, BAD, OK = (32, 34, 38), (235, 235, 235), (160, 165, 175), (250, 220, 60), (235, 90, 80), (110, 200, 120)
SURF_COL = {"water": (40, 90, 220), "sand": (240, 205, 160), "grass": (120, 170, 110), "obstacle": (90, 60, 40)}


def font(size, bold=False):
    try:
        return ImageFont.truetype(FONTB if bold else FONT, size)
    except OSError:
        return ImageFont.load_default()


class SurveyImagery:
    """The pre-drive survey photos (north up, east right) with their metres-per-pixel."""

    def __init__(self, survey_dir, points="CEW", gain=2.0):
        self.ph = {}
        for p in points:
            d = Path(survey_dir) / p
            m = json.loads((d / "top_meta.json").read_text())
            mpp = 2 * m["alt_above_husky"] * math.tan(math.radians(m.get("fov_deg", 60)) / 2) / m["scene_wh"][0]
            img = ImageEnhance.Brightness(Image.open(d / "top_scene.png").convert("RGB")).enhance(gain)  # display only
            self.ph[p] = (img, m["drone_global"][0], m["drone_global"][1], mpp, m["scene_wh"][0])

    def locate(self, n, e, margin_px=0):
        best = None
        for p, (img, x0, y0, mpp, w) in self.ph.items():
            c, r = w / 2 + (e - y0) / mpp, w / 2 - (n - x0) / mpp
            if margin_px <= c <= w - margin_px and margin_px <= r <= w - margin_px:
                d = math.hypot(c - w / 2, r - w / 2)
                if best is None or d < best[0]:
                    best = (d, p, c, r)
        return best

    def patch(self, n, e, yaw, size_m=4.0, px=96):
        loc = self.locate(n, e, margin_px=60)
        if loc is None:
            return None
        _, p, c, r = loc
        img, _, _, mpp, _ = self.ph[p]
        half = size_m * math.sqrt(2) / 2 / mpp + 2
        big = img.crop((int(c - half), int(r - half), int(c + half), int(r + half))).rotate(math.degrees(yaw), resample=Image.BILINEAR)
        k = size_m / mpp / 2
        cx, cy = big.width / 2, big.height / 2
        return big.crop((int(cx - k), int(cy - k), int(cx + k), int(cy + k))).resize((px, px), Image.BILINEAR)

    def route_view(self, ne, size=460, margin_m=6.0):
        """Crop of the photo that holds the path, with the path drawn; None if the path spans photos."""
        locs = [self.locate(n, e) for n, e in ne]
        if any(l is None for l in locs) or len({l[1] for l in locs}) != 1:
            return None
        p = locs[0][1]
        img, _, _, mpp, w = self.ph[p]
        cs, rs = [l[2] for l in locs], [l[3] for l in locs]
        m = margin_m / mpp
        x0, x1, y0, y1 = min(cs) - m, max(cs) + m, min(rs) - m, max(rs) + m
        side = max(x1 - x0, y1 - y0)
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        box = (int(cx - side / 2), int(cy - side / 2), int(cx + side / 2), int(cy + side / 2))
        crop = img.crop(box).resize((size, size), Image.BILINEAR)
        s = size / side
        pts = [((c - box[0]) * s, (r - box[1]) * s) for c, r in zip(cs, rs)]
        return crop, pts, mpp / s


def segments(world, path, v_plan, mz, seg_m=2.5):
    """Split the path into ~seg_m pieces; per piece: cells, midpoint, heading, surface, grade, predicted outcomes."""
    P = np.array(path)
    ne = np.c_[world.north[0] + P[:, 0] * world.res, world.east[0] + P[:, 1] * world.res]
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(ne, axis=0).T))]
    out, a = [], 0
    while a < len(path) - 1:
        b = int(np.searchsorted(s, s[a] + seg_m))
        b = min(max(b, a + 1), len(path) - 1)
        sub = path[a:b + 1]
        o = path_outcomes(world, sub, v_plan, mz)
        cells = P[a:b + 1]
        surf = [world.surface(i, j) for i, j in cells]
        maj = max(set(surf), key=surf.count)
        z = world.elev[cells[:, 0], cells[:, 1]]
        grade = math.degrees(math.atan2(float(np.nanmean(z[-2:]) - np.nanmean(z[:2])), max(o["L"], 1e-6)))
        yaw = math.atan2(ne[b, 1] - ne[a, 1], ne[b, 0] - ne[a, 0])
        out.append({"mid": tuple(ne[(a + b) // 2]), "yaw": yaw, "surface": maj, "grade_deg": grade, "L": o["L"],
                    "T": o["T"], "E": o["E"], "V": o["V"], "max_slope": o["max_slope"],
                    "clear_obst": o["min_clear_obst"], "clear_water": o["min_clear_water"]})
        a = b
    return out


def render(world, imagery, cand, *, k, policy, v_plan, E_used, budget_j, reserve_j, weights, scales, mz,
           limits=(15.0, 1.0, 2.0), max_segments=10, learned=None):
    """One sheet (PIL RGB image) for the chosen candidate."""
    W, H = 1500, 930
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    o = cand["o"]
    segs = segments(world, cand["path"], v_plan, mz)
    d.text((24, 16), f"Decision {k}  ·  explorer {policy}  ·  chosen candidate (score {cand['score']:.2f})", font=font(26, True), fill=FG)
    d.text((24, 52), "SIMULATION · simulated Husky · energy is MODELLED (Husky A200 battery model) · not a Jackal result",
           font=font(15), fill=MUTED)
    # flow banner
    boxes = [("INPUTS", "UAV view (→ surface + height map); robot, sensors fixed\ntrajectory reference: path x, speed ẋ"),
             ("MODEL f", "per 2.5 m segment, summed along the path\n(D-018 contract)"),
             ("OUTPUTS", "1 time · 2 energy + battery left · 3 new area\n4 traversability · 5 risk (gate)")]
    bx = 24
    for i, (t, sub) in enumerate(boxes):
        w = 455
        d.rounded_rectangle((bx, 84, bx + w, 152), 10, outline=ACC if i == 1 else MUTED, width=2)
        d.text((bx + 14, 92), t, font=font(18, True), fill=ACC if i == 1 else FG)
        d.multiline_text((bx + 14, 116), sub, font=font(14), fill=MUTED, spacing=2)
        if i < 2:
            d.polygon([(bx + w + 6, 112), (bx + w + 22, 118), (bx + w + 6, 124)], fill=FG)
        bx += w + 30
    # left: route on the survey photo
    d.text((24, 170), "1  UAV view: path on the survey photo", font=font(17, True), fill=FG)
    ne = [world.to_ne(i, j) for i, j in cand["path"]]
    rv = imagery.route_view(ne)
    if rv:
        crop, pts, m_per_px = rv
        dd = ImageDraw.Draw(crop)
        dd.line(pts, fill=ACC, width=4)
        dd.ellipse((pts[0][0] - 7, pts[0][1] - 7, pts[0][0] + 7, pts[0][1] + 7), outline=(255, 60, 60), width=3)
        dd.ellipse((pts[-1][0] - 7, pts[-1][1] - 7, pts[-1][0] + 7, pts[-1][1] + 7), fill=ACC)
        bar = 10.0 / m_per_px
        dd.line((14, crop.height - 16, 14 + bar, crop.height - 16), fill=FG, width=3)
        dd.text((14, crop.height - 38), "10 m", font=font(13), fill=FG)
        im.paste(crop, (24, 198))
        d.text((24, 664), "red ring = robot now · yellow = path · dot = frontier goal · north up", font=font(13), fill=MUTED)
    else:
        d.text((24, 220), "(path spans two survey photos: route view not drawn)", font=font(14), fill=MUTED)
    # right: per-segment inputs and outputs
    x0, y0 = 510, 170
    d.text((x0, y0), "2  Inputs per 2.5 m segment (drone patch under the segment, travel direction up)", font=font(17, True), fill=FG)
    show = segs[:max_segments]
    cw = 96
    for i, s in enumerate(show):
        x = x0 + i * (cw + 4)
        p = imagery.patch(*s["mid"], s["yaw"], px=cw)
        if p is not None:
            im.paste(p, (x, y0 + 30))
        d.rectangle((x, y0 + 30 + cw, x + cw, y0 + 36 + cw), fill=SURF_COL.get(s["surface"], MUTED))
        d.text((x + 4, y0 + 40 + cw), f"seg {i + 1}", font=font(13, True), fill=FG)
        d.text((x + 4, y0 + 57 + cw), s["surface"], font=font(13), fill=FG)
        d.text((x + 4, y0 + 74 + cw), f"slope {s['grade_deg']:+.1f}°", font=font(13), fill=FG)
        d.text((x + 4, y0 + 91 + cw), f"speed {v_plan:.2f}", font=font(13), fill=FG)
    if len(segs) > max_segments:
        d.text((x0, y0 + 112 + cw), f"… {len(segs) - max_segments} more segments (all are in the totals)", font=font(13), fill=MUTED)
    # per-segment outputs as bars
    y1 = y0 + 160 + cw
    d.text((x0, y1), "3  Model f per segment → predicted outputs", font=font(17, True), fill=FG)
    rows = [("time (s)", "T", 1.0, "{:.1f}"), ("energy (kJ)", "E", 1e-3, "{:.2f}"), ("vibration Mz", "V", 1.0, "{:.3f}")]
    for r, (lab, key, mul, fmt) in enumerate(rows):
        yy = y1 + 34 + r * 58
        d.text((x0, yy + 14), lab, font=font(14), fill=MUTED)
        vals = [s[key] * mul for s in show]
        vmax = max(vals) if vals and max(vals) > 0 else 1
        for i, v in enumerate(vals):
            x = x0 + 110 + i * 86
            h = 40 * v / vmax
            d.rounded_rectangle((x, yy + 44 - h, x + 60, yy + 44), 3, fill=(120, 150, 220))
            d.text((x, yy + 46), fmt.format(v), font=font(12), fill=FG)
    # totals, risk, battery, score
    y2 = y1 + 230
    d.text((x0, y2), "4  Outputs for the whole path and the decision", font=font(17, True), fill=FG)
    left = budget_j - E_used - o["E"]
    tot = (f"length {o['L']:.1f} m  ·  1 time {o['T']:.1f} s  ·  2 energy {o['E'] / 1000:.2f} kJ, battery left "
           f"{left / 1000:.1f} of {budget_j / 1000:.0f} kJ  ·  3 new area {cand['gain_m2']:.0f} m² (seen from the goal)\n"
           f"4 traversability: vibration {o['V']:.3f} (Δv not predicted)")
    d.multiline_text((x0, y2 + 26), tot, font=font(15), fill=FG, spacing=2)
    smax, cob, cwa = limits
    ok_s, ok_o, ok_w = o["max_slope"] <= smax, o["min_clear_obst"] >= cob, o["min_clear_water"] >= cwa
    gate = [(f"max slope {o['max_slope']:.1f}° (limit {smax:g}°)", ok_s),
            (f"closest obstacle {o['min_clear_obst']:.1f} m (min {cob:g} m)", ok_o),
            (f"closest water {o['min_clear_water']:.1f} m (min {cwa:g} m)", ok_w)]
    for i, (t, ok) in enumerate(gate):
        c = OK if ok else BAD
        d.ellipse((x0, y2 + 74 + i * 22, x0 + 12, y2 + 86 + i * 22), fill=c)
        d.text((x0 + 20, y2 + 71 + i * 22), ("5 risk gate (map proxies): " if i == 0 else "") + t, font=font(14), fill=FG)
    yb = y2 + 144
    if policy == "B4" and cand.get("E_back") is not None:
        need = E_used + o["E"] + cand["E_back"] + reserve_j
        c = OK if need <= budget_j else BAD
        d.text((x0, yb), f"battery check: used {E_used / 1000:.1f} + go {o['E'] / 1000:.2f} + return {cand['E_back'] / 1000:.2f} "
                         f"+ reserve {reserve_j / 1000:.1f} = {need / 1000:.1f} kJ  ≤  allowance {budget_j / 1000:.0f} kJ",
               font=font(14), fill=c)
        terms = [(weights["A"] * cand["gain_m2"] / scales["A"], f"+{weights['A']:g}·A/{scales['A']:g}"),
                 (-weights["T"] * o["T"] / scales["T"], f"−{weights['T']:g}·T/{scales['T']:g}"),
                 (-weights["E"] * o["E"] / scales["E"], f"−{weights['E']:g}·E/{scales['E'] / 1000:g}k"),
                 (-weights["V"] * o["V"] / scales["V"], f"−{weights['V']:g}·V/{scales['V']:g}")]
        d.text((x0, yb + 26), "score U = " + "   ".join(f"{lab} ({v:+.2f})" for v, lab in terms) + f"   =  {cand['score']:.2f}",
               font=font(14), fill=ACC)
    else:
        d.text((x0, yb), f"{policy} score = new area / path length = {cand['gain_m2']:.0f} / {o['L']:.1f} = {cand['score']:.2f} m²/m"
                         f"   ({'no battery model' if policy != 'B4' else ''})", font=font(14), fill=ACC)
    if learned:
        y = 700
        d.rounded_rectangle((24, y, 484, y + 150), 10, outline=ACC, width=2)
        d.text((38, y + 10), f"Learned from {learned['legs']} driven legs (prior = unlearned model)", font=font(15, True), fill=ACC)
        for i, s in enumerate(("grass", "sand")):
            d.text((38, y + 40 + i * 24), f"{s:5s}  time x{learned['k_T'][s]:.2f}   energy x{learned['k_E'][s]:.2f}   "
                                          f"Mz {learned['mz'][s]:.4f} ({learned['mz_segments'][s]} seg)", font=font(14), fill=FG)
        d.text((38, y + 96), "predictions on this sheet already use these factors", font=font(13), fill=MUTED)
    d.text((24, H - 34), "How the drone view is used: the survey photo and its depth give the surface map (water / sand / grass /"
                          " trees) and the elevation map; the model reads surface and slope from them. Patches are shown for reference.",
           font=font(13), fill=MUTED)
    return im
