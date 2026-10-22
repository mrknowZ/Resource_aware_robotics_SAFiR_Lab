#!/usr/bin/env python3
"""10-slide deck for the professor in the Week-10 style (edits the user's own Week-10 file): front page, 8 one-picture
slides (input/output, UAV image -> model, reference trajectory, predictions, evidence, planner, planner result,
improvement), Thanks. Very few words; numbers from the repository (SIMULATION)."""
import copy
from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt
from lxml import etree
from pptx.oxml.ns import qn

D = Path(__file__).resolve().parent
F = D.parent / "deck/fig"
R = Path("/home/holetown/resource_aware_exploration")
RUN = R / "experiments/20261019_155148_explore_B4_lidarmap_test"
NAVY, GOLD, INK, GREY = RGBColor(0x0E, 0x1E, 0x35), RGBColor(0xC5, 0xA3, 0x44), RGBColor(0x1A, 0x1A, 0x1A), RGBColor(0x9A, 0x9A, 0x9A)
BLUE, GREEN, RED, AMBER, WHITE = RGBColor(0x2A, 0x78, 0xD6), RGBColor(0x2B, 0x9B, 0x43), RGBColor(0xC0, 0x39, 0x2B), RGBColor(0xC9, 0x7C, 0x00), RGBColor(0xFF, 0xFF, 0xFF)
LIGHT = RGBColor(0xEE, 0xF2, 0xF8)

prs = Presentation(D / "week10.pptx")
slides = list(prs.slides)
front, tmpl, thanks = slides[0], slides[3], slides[-1]
title_el = next(sh for sh in tmpl.shapes if sh.name == "Text 0")._element
num_el = next(sh for sh in tmpl.shapes if sh.name == "Text 1")._element
logo = next(sh for sh in tmpl.shapes if sh.name == "Image 0")
logo_file = D / f"logo.{logo.image.ext}"; logo_file.write_bytes(logo.image.blob)
logo_pos = (logo.left, logo.top, logo.width, logo.height)

for sh in front.shapes:                                       # front page: same, today's date
    if sh.has_text_frame and sh.text_frame.text.strip() == "13-Oct-2026":
        sh.text_frame.paragraphs[0].runs[0].text = "20-Oct-2026"


def tb(s, x, y, w, h, t, size=14, color=INK, bold=False, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP):
    b = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h)); tf = b.text_frame; tf.word_wrap = True
    tf.vertical_anchor = anchor
    lines = t if isinstance(t, list) else [t]
    for k, line in enumerate(lines):
        p = tf.paragraphs[0] if k == 0 else tf.add_paragraph(); p.alignment = align
        r = p.add_run(); r.text = line; r.font.size = Pt(size); r.font.bold = bold; r.font.color.rgb = color; r.font.name = "Arial"
    return b


def chip(s, x, y, w, label, fill=NAVY, color=WHITE, size=15, h=0.5, sub=None):
    b = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    b.fill.solid(); b.fill.fore_color.rgb = WHITE; b.line.color.rgb = INK; b.line.width = Pt(1.25); b.shadow.inherit = False
    color = INK
    b.adjustments[0] = 0.2
    tf = b.text_frame; tf.margin_left = tf.margin_right = Inches(0.05); tf.vertical_anchor = MSO_ANCHOR.MIDDLE; tf.word_wrap = True
    p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
    r = p.add_run(); r.text = label; r.font.size = Pt(size); r.font.bold = True; r.font.color.rgb = color; r.font.name = "Arial"
    if sub:
        p2 = tf.add_paragraph(); p2.alignment = PP_ALIGN.CENTER
        r2 = p2.add_run(); r2.text = sub; r2.font.size = Pt(size - 4); r2.font.color.rgb = color; r2.font.name = "Arial"
    return b


def arrow(s, x1, y1, x2, y2, color=INK, w=1.5):
    c = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    c.line.color.rgb = color; c.line.width = Pt(w)
    ln = c.line._get_or_add_ln()
    from lxml import etree
    from pptx.oxml.ns import qn
    tail = etree.SubElement(ln, qn("a:tailEnd")); tail.set("type", "triangle")
    return c


def pic(s, path, x, y, w, h):
    im = Image.open(path); a = im.width / im.height
    pw, ph = (h * a, h) if w / h > a else (w, w / a)
    return s.shapes.add_picture(str(path), Inches(x + (w - pw) / 2), Inches(y + (h - ph) / 2), Inches(pw), Inches(ph))


def page(title, n, evidence):
    s = prs.slides.add_slide(tmpl.slide_layout)
    t = copy.deepcopy(title_el); s.shapes._spTree.append(t)
    num = copy.deepcopy(num_el); s.shapes._spTree.append(num)
    s.shapes.add_picture(str(logo_file), *logo_pos)
    for sh in s.shapes:
        if sh._element is t: sh.text_frame.paragraphs[0].runs[0].text = title
        if sh._element is num: sh.text_frame.paragraphs[0].runs[0].text = str(n)
    tb(s, 0.4, 7.08, 11.5, 0.3, "Evidence: " + evidence, size=9, color=INK)
    return s


# 2. Input and output (updated)
s = page("Input and Output", 2, "docs/field/PAPER_INPUTS_OUTPUTS.md · ml/exploration/planner.py, explorer.py · simulation (HERCULES, Husky)")
tb(s, 0.5, 1.0, 3.0, 0.4, "INPUTS", size=14, bold=True, color=INK)
tb(s, 9.6, 1.0, 3.0, 0.4, "OUTPUTS (per path)", size=14, bold=True, color=INK)
ins = [("UAV image", "photo + depth"), ("Reference trajectory", "path x · speed ẋ"), ("Robot", "pose · energy · LiDAR")]
for k, (h, sub) in enumerate(ins):
    chip(s, 0.5, 1.5 + k * 1.15, 3.2, h, sub=sub, h=0.95, size=16)
    arrow(s, 3.75, 1.97 + k * 1.15, 5.05, 2.9)
m = chip(s, 5.1, 2.25, 2.9, "Model f", fill=WHITE, color=NAVY, size=22, h=1.3, sub="per 2.5 m segment")
m.line.color.rgb = INK; m.line.width = Pt(2)
outs = [("Time", "s"), ("Energy", "kJ"), ("Discovered area", "m²"), ("Traversability", "vibration Mz · ΔV"), ("Risk", "slope · d_min")]
for k, (h, sub) in enumerate(outs):
    chip(s, 9.6, 1.45 + k * 0.78, 3.2, h, fill=BLUE if h != "Risk" else RED, sub=sub, h=0.68, size=14)
    arrow(s, 8.05, 2.9, 9.55, 1.79 + k * 0.78)
p = chip(s, 5.1, 5.15, 2.9, "Planner", fill=GOLD, color=NAVY, size=20, h=0.8, sub="safety · battery · score")
arrow(s, 11.2, 5.4, 8.05, 5.55)
arrow(s, 6.55, 3.6, 6.55, 5.1)
c = chip(s, 0.5, 5.15, 3.2, "Chosen path", fill=GREEN, size=17, h=0.8, sub="drive → measure → learn")
arrow(s, 5.05, 5.55, 3.75, 5.55)
tb(s, 0.5, 6.25, 12.3, 0.4, "ΔV measured, not predicted (speed held: ≈ 0)   ·   tip-over through max slope", size=11, color=INK)

# 3. UAV image -> model
s = page("UAV image → model", 3, "experiments/20261014_lake_survey/C/ · results/20261014_sim_readings/lake/ · results/20261015_explorer/world.npz (height checked 4.4–7.9 cm)")
pic(s, R / "experiments/20261014_lake_survey/C/top_scene.png", 0.4, 1.1, 3.6, 4.9)
chip(s, 1.3, 6.15, 1.8, "Photo")
arrow(s, 4.1, 3.5, 4.6, 3.5, w=3)
pic(s, R / "results/20261014_sim_readings/lake/surface_map_preview.png", 4.7, 1.2, 4.6, 2.3)
chip(s, 5.95, 3.6, 2.1, "Segmentation", size=14)
for k, (lab, col) in enumerate([("Water", RGBColor(0x29, 0x59, 0xDB)), ("Sand", RGBColor(0xC8, 0xA0, 0x6E)), ("Grass", RGBColor(0x5E, 0x9E, 0x55)), ("Tree", RGBColor(0x5A, 0x3D, 0x28))]):
    chip(s, 4.7 + k * 1.17, 4.25, 1.07, lab, fill=col, size=12, h=0.42)
arrow(s, 9.4, 3.5, 9.9, 3.5, w=3)
pic(s, F / "v_height.png", 10.0, 1.2, 3.0, 2.0)
chip(s, 10.75, 3.25, 1.5, "Height", size=13, h=0.42)
pic(s, F / "v_slope.png", 10.0, 3.85, 3.0, 2.0)
chip(s, 10.75, 5.9, 1.5, "Slope", size=13, h=0.42)

# 4. Reference trajectory
s = page("Reference trajectory → model", 4, "experiments/20261019_155148_explore_B4_lidarmap_test/inputs_dec01.png (decision 1)")
pic(s, F / "v_path.jpg", 0.4, 1.1, 5.4, 5.6)
chip(s, 6.2, 1.2, 1.4, "x", size=20)
chip(s, 7.8, 1.2, 2.3, "ẋ = 0.7 m/s", size=16)
chip(s, 10.3, 1.2, 2.3, "2.5 m", fill=GOLD, color=NAVY, size=16)
pic(s, F / "v_segments.jpg", 6.2, 2.05, 6.6, 4.6)

# 5. What the model predicts
s = page("Model prediction", 5, "inputs_dec01.png, decision 1 · ml/exploration/planner.py (path_outcomes)")
pic(s, F / "v_bars.jpg", 0.4, 1.1, 7.2, 3.0)
chip(s, 2.9, 4.25, 2.2, "per 2.5 m", fill=GOLD, color=NAVY, size=14, h=0.45)
vals = [("18.9 s", "Time"), ("1.95 kJ", "Energy"), ("0.093", "Vibration"), ("445 m²", "New area"), ("1.8°", "Max slope")]
for k, (v, lab) in enumerate(vals):
    x = 0.4 + k * 2.55
    chip(s, x, 5.0, 2.35, v, fill=BLUE if lab != "Max slope" else RED, size=22, h=0.85)
    tb(s, x, 5.9, 2.35, 0.4, lab, size=13, color=INK, bold=True, align=PP_ALIGN.CENTER)
chip(s, 8.0, 1.5, 4.8, "13.2 m path", fill=NAVY, size=18, h=0.7)
chip(s, 8.0, 2.4, 4.8, "Whole path = sum of segments", fill=LIGHT, color=NAVY, size=14, h=0.6)

# 6. How I know
s = page("Predicted vs measured", 6, "experiments/20261019_155148_explore_B4_lidarmap_test/legs.csv (5 driven legs, simulation, energy modelled on real motion)")
pic(s, F / "v_evidence.png", 0.4, 1.1, 12.5, 4.2)
for k, (v, lab) in enumerate([("0–10 %", "time error"), ("3–28 %", "energy error"), ("LiDAR", "area measured")]):
    chip(s, 1.3 + k * 4.0, 5.55, 3.0, v, fill=NAVY, size=20, h=0.7)
    tb(s, 1.3 + k * 4.0, 6.3, 3.0, 0.4, lab, size=13, bold=True, align=PP_ALIGN.CENTER)

# 7. Planner
s = page("Planner", 7, "ml/exploration/explorer.py · decision 1 recomputed from lidar_start.npz + world.npz (same goal as the live run)")
pic(s, F / "v_planner_zoom.png", 0.4, 1.1, 6.6, 5.8)
for k, (lab, col) in enumerate([("1  Safety", RED), ("2  Battery", AMBER), ("3  Score U", GREEN)]):
    chip(s, 7.4, 1.3 + k * 0.85, 2.6, lab, fill=col, size=17, h=0.65)
chip(s, 10.25, 1.3, 2.6, "dashed = candidate", fill=LIGHT, color=NAVY, size=12, h=0.65)
chip(s, 10.25, 2.15, 2.6, "yellow = chosen", fill=RGBColor(0xF5, 0xD3, 0x00), color=NAVY, size=12, h=0.65)
pic(s, F / "v_gates.jpg", 7.4, 4.0, 5.5, 1.4)

# 8. Planner result
s = page("Planner result", 8, "results/20261015_explorer/PROTOCOL.md, fig_paths_L8_60kJ.png · 48 offline missions (8 starts × 2 allowances × 3 explorers)")
pic(s, R / "results/20261015_explorer/fig_paths_L8_60kJ.png", 0.4, 1.1, 6.6, 5.8)
rows = [["", "Home", "Water", "m²/kJ"], ["B1", "4/16", "11/16", "68"], ["B3", "4/16", "0/16", "71"], ["B4", "16/16", "0/16", "84"]]
gt = s.shapes.add_table(4, 4, Inches(7.4), Inches(1.4), Inches(5.4), Inches(2.4)).table
gt._tbl.tblPr.set("firstRow", "0"); gt._tbl.tblPr.set("bandRow", "0")
for i, row in enumerate(rows):
    for j, v in enumerate(row):
        cell = gt.cell(i, j); cell.fill.solid(); cell.fill.fore_color.rgb = WHITE
        p = cell.text_frame.paragraphs[0]; p.alignment = PP_ALIGN.CENTER; r = p.add_run(); r.text = v; r.font.name = "Arial"
        r.font.size = Pt(18); r.font.bold = i == 0 or j == 0 or i == 3; r.font.color.rgb = INK
        tcPr = cell._tc.get_or_add_tcPr()
        for k_, side in enumerate(("a:lnL", "a:lnR", "a:lnT", "a:lnB")):   # borders must precede the cell fill
            ln = etree.Element(qn(side)); ln.set("w", "12700"); tcPr.insert(k_, ln)
            sf = etree.SubElement(ln, qn("a:solidFill")); c_ = etree.SubElement(sf, qn("a:srgbClr")); c_.set("val", "1A1A1A")
for k, (lab, sub) in enumerate([("B1", "geometry"), ("B3", "+ UAV safety"), ("B4", "+ time · energy")]):
    chip(s, 7.4 + k * 1.85, 4.3, 1.7, lab, fill=GOLD if k == 2 else NAVY, color=NAVY if k == 2 else WHITE, sub=sub, size=15, h=0.9)

# 9. Model improves
s = page("Model improves", 9, "results/20261016_online_learning/learning.png · ml/exploration/online.py · 3 starts, learning off vs on")
pic(s, R / "results/20261016_online_learning/learning.png", 0.4, 1.1, 8.8, 4.6)
chip(s, 9.5, 1.5, 3.3, "13.5 % → 5.7 %", fill=GREEN, size=22, h=0.9, sub="energy error")
chip(s, 9.5, 2.65, 3.3, "2.7 % → 2.3 %", fill=NAVY, size=20, h=0.9, sub="time error")
chip(s, 9.5, 3.8, 3.3, "3 / 3 home", fill=LIGHT, color=NAVY, size=18, h=0.7)
chip(s, 0.4, 5.9, 8.8, "measured / predicted → per-surface factor → next leg", fill=LIGHT, color=NAVY, size=15, h=0.6)

# order: front, new pages, thanks; drop the rest
lst = prs.slides._sldIdLst
ids = list(lst)
keep_front, keep_thanks = ids[0], ids[slides.index(thanks)]
new = ids[len(slides):]
for el in ids:
    if el not in [keep_front, keep_thanks] + new:
        prs.part.drop_rel(el.rId); lst.remove(el)
lst.remove(keep_thanks); lst.append(keep_thanks)
for sh in thanks.shapes:
    if sh.has_text_frame and sh.text_frame.text.strip() == "19":
        sh.text_frame.paragraphs[0].runs[0].text = "10"
out = D / "prof_deck.pptx"
prs.save(out)
print("saved", out, len(prs.slides), "slides")
