#!/usr/bin/env python3
"""Final internship presentation on the SAFIR template (python-pptx). Every number comes from a file in the repository."""
import copy
from pathlib import Path

from lxml import etree
from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Emu, Inches, Pt

D = Path(__file__).resolve().parent
R = Path("/home/holetown/resource_aware_exploration")
AI = Path("/tmp/claude-1000/-home-holetown-resource-aware-exploration/6c741b19-5b33-4208-81df-86656ec89399/images/2.png")
OUT = D / "final_presentation.pptx"

GREEN, GREEN_D, DARK = RGBColor(0x3C, 0xA6, 0x42), RGBColor(0x2B, 0x9B, 0x43), RGBColor(0x39, 0x3D, 0x40)
TINT, GREY_T, MUTED = RGBColor(0xEC, 0xF6, 0xED), RGBColor(0xF2, 0xF3, 0xF3), RGBColor(0x6B, 0x70, 0x75)
AMBER, RED, WHITE = RGBColor(0xC9, 0x7C, 0x00), RGBColor(0xC0, 0x39, 0x2B), RGBColor(0xFF, 0xFF, 0xFF)

prs = Presentation(D / "template.pptx")
for s in list(prs.slides._sldIdLst):                 # start from the template's layouts only
    prs.part.drop_rel(s.rId); prs.slides._sldIdLst.remove(s)
L = {l.name: l for l in prs.slide_layouts}
SW, SH = prs.slide_width, prs.slide_height
FIG = D / "fig"; FIG.mkdir(exist_ok=True)


# ---------- helpers ----------
def crop_to(src, aspect, out, centre_y=0.5):
    im = Image.open(src).convert("RGB"); w, h = im.size
    if w / h > aspect:
        nw = int(h * aspect); x0 = (w - nw) // 2; im = im.crop((x0, 0, x0 + nw, h))
    else:
        nh = int(w / aspect); y0 = int(min(max(centre_y * h - nh / 2, 0), h - nh)); im = im.crop((0, y0, w, y0 + nh))
    im.save(out, quality=90); return out


def text(slide, x, y, w, h, runs, size=14, color=DARK, bold=False, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP,
         margin=0.05, name="Text"):
    """runs: str, or list of paragraphs; a paragraph is a str or a list of (text, {bold, color, size, italic})."""
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h)); tb.name = name
    tf = tb.text_frame; tf.word_wrap = True; tf.vertical_anchor = anchor
    for side in ("margin_left", "margin_right", "margin_top", "margin_bottom"):
        setattr(tf, side, Inches(margin))
    paras = runs if isinstance(runs, list) else [runs]
    for k, para in enumerate(paras):
        p = tf.paragraphs[0] if k == 0 else tf.add_paragraph()
        p.alignment = align
        for t, o in (para if isinstance(para, list) else [(para, {})]):
            r = p.add_run(); r.text = t
            r.font.size = Pt(o.get("size", size)); r.font.bold = o.get("bold", bold)
            r.font.italic = o.get("italic", False); r.font.color.rgb = o.get("color", color)
        if isinstance(para, list) and para and para[0][1].get("space"):
            p.space_after = Pt(para[0][1]["space"])
    return tb


def bullets(slide, x, y, w, h, items, size=15, color=DARK, space=6, name="Bullets"):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h)); tb.name = name
    tf = tb.text_frame; tf.word_wrap = True
    for k, it in enumerate(items):
        p = tf.paragraphs[0] if k == 0 else tf.add_paragraph()
        lvl = 1 if isinstance(it, tuple) and it[0] == 1 else 0
        content = it[1] if isinstance(it, tuple) else it
        pPr = p._p.get_or_add_pPr()
        pPr.set("marL", str(int(Inches(0.25 + 0.25 * lvl)))); pPr.set("indent", str(int(-Inches(0.2))))
        bu = etree.SubElement(pPr, qn("a:buChar")); bu.set("char", "•")
        p.space_after = Pt(space)
        for t, o in (content if isinstance(content, list) else [(content, {})]):
            r = p.add_run(); r.text = t; r.font.size = Pt(o.get("size", size - 1 if lvl else size))
            r.font.bold = o.get("bold", False); r.font.color.rgb = o.get("color", color)
    return tb


def box(slide, x, y, w, h, fill=TINT, line=None, shape=MSO_SHAPE.ROUNDED_RECTANGLE, name="Card", radius=0.06):
    s = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h)); s.name = name
    s.fill.solid(); s.fill.fore_color.rgb = fill
    if line is None: s.line.fill.background()
    else: s.line.color.rgb = line; s.line.width = Pt(1)
    if shape == MSO_SHAPE.ROUNDED_RECTANGLE: s.adjustments[0] = radius
    s.shadow.inherit = False
    s.text_frame.text = ""
    return s


def card(slide, x, y, w, h, head, body, fill=TINT, head_color=GREEN_D, size=13, name="Card"):
    box(slide, x, y, w, h, fill=fill, name=name)
    text(slide, x + 0.15, y + 0.1, w - 0.3, 0.4, head, size=size + 2, bold=True, color=head_color, name=name + " head")
    if isinstance(body, list) and body and isinstance(body[0], (str, tuple)) and not isinstance(body[0], list):
        bullets(slide, x + 0.05, y + 0.52, w - 0.15, h - 0.6, body, size=size, space=3, name=name + " body")
    else:
        text(slide, x + 0.15, y + 0.52, w - 0.3, h - 0.6, body, size=size, name=name + " body")


def badge(slide, x, y, w, label, fill, h=0.32, size=11):
    b = box(slide, x, y, w, h, fill=fill, name="Badge " + label, radius=0.3)
    tf = b.text_frame; tf.margin_left = tf.margin_right = Inches(0.02); tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER; r = p.add_run(); r.text = label
    r.font.size = Pt(size); r.font.bold = True; r.font.color.rgb = WHITE
    return b


def stat(slide, x, y, w, num, label, color=GREEN_D, nsize=36, lsize=12):
    text(slide, x, y, w, 0.7, num, size=nsize, bold=True, color=color, name="Stat " + label[:20])
    text(slide, x, y + 0.72, w, 0.6, label, size=lsize, color=MUTED, name="Stat label")


def picture(slide, path, x, y, w, h, name="Figure", align="center"):
    """Fit inside the box, keep aspect."""
    im = Image.open(path); iw, ih = im.size; a = iw / ih
    bw, bh = w, h
    if bw / bh > a: pw, ph = bh * a, bh
    else: pw, ph = bw, bw / a
    px = x + (bw - pw) / 2 if align == "center" else x
    py = y + (bh - ph) / 2
    pic = slide.shapes.add_picture(str(path), Inches(px), Inches(py), Inches(pw), Inches(ph)); pic.name = name
    return pic


def table(slide, x, y, w, rows, colw=None, size=12, rowh=0.36, head_fill=GREEN, first_bold=True, name="Table"):
    nr, nc = len(rows), len(rows[0])
    gt = slide.shapes.add_table(nr, nc, Inches(x), Inches(y), Inches(w), Inches(rowh * nr)); gt.name = name
    t = gt.table
    tblPr = t._tbl.tblPr; tblPr.set("firstRow", "0"); tblPr.set("bandRow", "0")
    style = tblPr.find(qn("a:tableStyleId"))
    if style is not None: style.text = "{5940675A-B579-460E-94D1-54222C63F5DA}"   # "No Style, Table Grid"
    if colw:
        for k, cw in enumerate(colw): t.columns[k].width = Inches(cw)
    for i, row in enumerate(rows):
        t.rows[i].height = Inches(rowh)
        for j, val in enumerate(row):
            c = t.cell(i, j); c.margin_left = c.margin_right = Inches(0.08)
            c.margin_top = c.margin_bottom = Inches(0.03); c.vertical_anchor = MSO_ANCHOR.MIDDLE
            c.fill.solid(); c.fill.fore_color.rgb = head_fill if i == 0 else (WHITE if i % 2 else GREY_T)
            tf = c.text_frame; tf.word_wrap = True; p = tf.paragraphs[0]
            col = None
            if isinstance(val, tuple): val, col = val
            r = p.add_run(); r.text = str(val); r.font.size = Pt(size)
            r.font.bold = i == 0 or (first_bold and j == 0)
            r.font.color.rgb = WHITE if i == 0 else (col or DARK)
    return gt


def slide_number(slide, layout):
    for ph in layout.placeholders:
        if ph.placeholder_format.type is not None and ph.placeholder_format.idx == 4:
            sp = copy.deepcopy(ph._element); slide.shapes._spTree.append(sp)
            return


def content(section, sub, title, evidence=None, layout="Title"):
    s = prs.slides.add_slide(L[layout])
    for ph in list(s.placeholders):
        idx = ph.placeholder_format.idx
        if idx in (15, 20): ph.text_frame.text = section
        elif idx == 16: ph.text_frame.text = sub
        elif idx == 0:
            ph.text_frame.text = title; ph.left = Inches(0.46); ph.top = Inches(0.95); ph.width = Inches(12.4); ph.height = Inches(0.9)
            ph.text_frame.vertical_anchor = MSO_ANCHOR.TOP; ph.text_frame.word_wrap = True
            for r in ph.text_frame.paragraphs[0].runs: r.font.size = Pt(22)
        else: ph._element.getparent().remove(ph._element)
    slide_number(s, L[layout])
    if evidence:
        text(s, 0.46, 7.06, 11.9, 0.32, "Evidence: " + evidence, size=9, color=MUTED, name="Evidence")
    return s


BAND = crop_to(AI, 13.36 / 4.04, FIG / "band.jpg", centre_y=0.62)
FULL = crop_to(AI, 13.333 / 7.5, FIG / "full.jpg")
LABELS = ["Goal", "Setup", "Aerial prior", "Exploration", "Lessons & next"]


def divider(k, title, subtitle):
    s = prs.slides.add_slide(L["Plan_%d" % k])
    for ph in s.placeholders:
        ph.text_frame.text = LABELS[ph.placeholder_format.idx - 10]
    pic = s.shapes.add_picture(str(BAND), Inches(-0.02), Inches(-0.28), Inches(13.36), Inches(4.04))
    pic.name = "Section photo"
    text(s, 0.5, 0.75, 6.6, 0.8, f"{k}  ·  {title}", size=32, bold=True, color=WHITE, name="Section title")
    text(s, 0.5, 1.6, 6.4, 1.2, subtitle, size=16, color=WHITE, name="Section subtitle")
    return s


# ========== 1. Title ==========
s = prs.slides.add_slide(L["Title Slide"])
for ph in list(s.placeholders): ph._element.getparent().remove(ph._element)
s.shapes.add_picture(str(FULL), 0, 0, SW, SH).name = "Title illustration"
logo = box(s, 0.35, 0.3, 4.75, 0.82, fill=WHITE, name="Logo card", radius=0.15)
tpl = prs.slide_layouts[0]
for sh in tpl.shapes:
    if sh.shape_type == 13 and sh.name in ("Picture 3", "Picture 6"):
        blob = sh.image.blob; fn = FIG / f"logo_{sh.name[-1]}.{sh.image.ext}"; fn.write_bytes(blob)
        picture(s, fn, 0.5 if sh.name == "Picture 3" else 2.85, 0.4, 2.1, 0.62, name="Logo")
text(s, 0.5, 1.75, 6.8, 2.1, "Resource-Aware Off-Road Exploration Using Aerial Traversability Priors",
     size=30, bold=True, color=WHITE, name="Title")
text(s, 0.5, 4.05, 6.3, 0.9, "Exploration robotique hors route consciente des ressources à l'aide de cartes aériennes préalables",
     size=15, color=RGBColor(0xCF, 0xE8, 0xD1), name="Title FR")
text(s, 0.5, 5.15, 6.0, 1.1, [[("Ali Sher Haidari", {"bold": True, "size": 18, "color": WHITE})],
                              [("Final internship presentation  ·  24 Aug – 19 Oct 2026", {"size": 14, "color": WHITE})],
                              [("SAFIR · Université de Sherbrooke  ·  Ali.Sher.Haidari@USherbrooke.ca", {"size": 12, "color": RGBColor(0xCF, 0xE8, 0xD1)})]],
     name="Presenter")
text(s, 0.5, 7.05, 6, 0.3, "Illustration (AI-generated), not a result", size=9, color=RGBColor(0xB0, 0xB5, 0xB8), name="Image note")

# ========== 2. Outline ==========
s = prs.slides.add_slide(L["Plan"])
for ph in s.placeholders: ph.text_frame.text = LABELS[ph.placeholder_format.idx - 10]
s.shapes.add_picture(str(BAND), Inches(-0.02), Inches(-0.28), Inches(13.36), Inches(4.04)).name = "Outline photo"
text(s, 0.5, 0.8, 6.5, 0.8, "Outline", size=36, bold=True, color=WHITE, name="Outline title")
text(s, 0.5, 1.65, 6.2, 1.6, "Three months, five parts: from a safe robot bring-up to an explorer that "
     "spends time, energy and compute wisely", size=16, color=WHITE, name="Outline subtitle")

# ========== Section 1: Goal ==========
divider(1, "Goal", "What should the robot optimise, and what did my supervisor ask for?")

s = content("1 · Goal", "Research question", "Discover the most ground per unit of time, energy and compute, without unsafe risk",
            "docs/plans/RESEARCH_SCOPE.md · decision D-017")
cards = [("Time", "Mission seconds spent driving and deciding"), ("Energy", "Battery used, with enough kept to return home"),
         ("Compute", "CPU / GPU load of perception and planning"), ("Safety", "A hard risk gate: water, steep slopes, obstacles")]
for k, (h, b) in enumerate(cards):
    x = 0.46 + k * 3.12
    box(s, x, 2.0, 2.9, 1.75, fill=TINT if k < 3 else RGBColor(0xFB, 0xEC, 0xEA), name=f"Resource {h}")
    c = box(s, x + 0.15, 2.15, 0.55, 0.55, fill=GREEN if k < 3 else RED, shape=MSO_SHAPE.OVAL, name=f"Icon {h}")
    tf = c.text_frame; tf.margin_left = tf.margin_right = 0; p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
    r = p.add_run(); r.text = h[0]; r.font.size = Pt(18); r.font.bold = True; r.font.color.rgb = WHITE
    text(s, x + 0.8, 2.18, 2.0, 0.5, h, size=18, bold=True, color=GREEN_D if k < 3 else RED, name=f"{h} head")
    text(s, x + 0.15, 2.85, 2.65, 0.85, b, size=13, name=f"{h} body")
text(s, 0.46, 4.05, 12.4, 0.4, "Two sources of information", size=17, bold=True, color=DARK, name="Sub head")
card(s, 0.46, 4.5, 6.1, 2.35, "UAV aerial prior: sees far", ["Drone photo of the area before the robot drives",
     "Predicts terrain cost and risk ahead", "Reproduced from Fortin et al. (ICRA 2025)"], name="Aerial")
card(s, 6.76, 4.5, 6.1, 2.35, "Local LiDAR / camera: sees close", ["What the robot measures while driving",
     "Decides safety and discovered area", "Corrects the prior as the robot learns"], name="Local")

s = content("1 · Goal", "Supervisor's input/output list", "One model scores every candidate path before the robot drives it",
            "docs/field/PAPER_INPUTS_OUTPUTS.md · docs/reports/presentations/io_architecture.png (status per box, 13 Oct)")
picture(s, R / "docs/reports/presentations/io_architecture.png", 0.46, 1.85, 8.6, 5.1, name="IO architecture")
card(s, 9.3, 1.95, 3.55, 2.2, "Inputs", ["Aerial view of the area", "Reference trajectory: path x and speed ẋ",
     "Robot and sensors fixed"], size=12, name="Inputs")
card(s, 9.3, 4.35, 3.55, 2.55, "Outputs per path", ["Time, energy, discovered area", "Traversability: IMU vibration, speed loss ΔV",
     "Risk: closest obstacle, tip-over"], size=12, name="Outputs")

s = content("1 · Goal", "24 Aug – 19 Oct 2026", "Three months at a glance",
            "git log (289 commits) · experiments/ (824 simulated captures, 24 explorer runs) · results/20261012_SAFIR dataset")
phases = [("24 Aug – 2 Sep", "Jackal bring-up", "ROS 2, Nav2 no-motion checks, safe first-motion protocol"),
          ("3 – 26 Sep", "Simulator", "HERCULES on Unreal 5.4, Cesium, capture pipeline, positive control"),
          ("26 Sep – 12 Oct", "Aerial prior", "Paper reproduction in simulation and on the real Jackal"),
          ("13 – 17 Oct", "Explorer", "Battery model, predictor, B1/B3/B4, online learning"),
          ("18 – 19 Oct", "Checks & tools", "LiDAR area check, 3D RViz, mission view")]
y0 = 2.35
line = s.shapes.add_connector(1, Inches(0.7), Inches(y0 + 0.28), Inches(12.6), Inches(y0 + 0.28)); line.line.color.rgb = GREEN; line.line.width = Pt(3)
for k, (d, h, b) in enumerate(phases):
    x = 0.46 + k * 2.5
    dot = box(s, x + 1.0, y0 + 0.08, 0.4, 0.4, fill=GREEN_D, shape=MSO_SHAPE.OVAL, name=f"Phase dot {k}")
    tf = dot.text_frame; tf.margin_left = tf.margin_right = 0; p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
    r = p.add_run(); r.text = str(k + 1); r.font.size = Pt(13); r.font.bold = True; r.font.color.rgb = WHITE
    text(s, x, y0 - 0.45, 2.4, 0.35, d, size=12, color=MUTED, align=PP_ALIGN.CENTER, name=f"Phase date {k}")
    box(s, x + 0.05, y0 + 0.75, 2.3, 1.75, fill=TINT, name=f"Phase card {k}")
    text(s, x + 0.15, y0 + 0.85, 2.1, 0.4, h, size=15, bold=True, color=GREEN_D, name=f"Phase head {k}")
    text(s, x + 0.15, y0 + 1.25, 2.1, 1.2, b, size=12, name=f"Phase body {k}")
for k, (n, lab) in enumerate([("289", "commits, each with problem → cause → fix"), ("3", "real Jackal field sessions"),
                              ("824", "simulated capture folders"), ("887", "paired drone / robot-camera real patches")]):
    stat(s, 0.6 + k * 3.1, 5.35, 2.9, n, lab)

# ========== Section 2: Setup ==========
divider(2, "Setup", "A safe real robot, a working simulator, and tools that make results repeatable")

s = content("2 · Setup", "24 Aug – 2 Sep · real Jackal", "Phase 1: bringing up the Jackal safely, then moving to simulation",
            "git history 26 Aug – 3 Sep (Nav2 no-motion validation, controlled-motion protocol, watchdog) · decision D-012")
steps = [("ROS 2 workspace", "Repository-local ROS 2 Humble build on the desktop"), ("Nav2, no motion", "Bounded runtime validation with the wheels never commanded"),
         ("Motion protocol", "Conservative J100 first-motion profile, isolated command sources"), ("Watchdog", "Stop confirmed after every stage")]
for k, (h, b) in enumerate(steps):
    x = 0.46 + k * 3.12
    ch = box(s, x, 2.0, 2.95, 0.7, fill=GREEN if k % 2 == 0 else GREEN_D, shape=MSO_SHAPE.CHEVRON if k else MSO_SHAPE.PENTAGON, name=f"Step {k}")
    tf = ch.text_frame; p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
    r = p.add_run(); r.text = h; r.font.size = Pt(14); r.font.bold = True; r.font.color.rgb = WHITE
    text(s, x + 0.1, 2.85, 2.75, 1.0, b, size=13, name=f"Step body {k}")
card(s, 0.46, 4.1, 6.1, 2.75, "Decision on 2 Sep", ["Stop physical motion work for now", "Build the research pipeline in simulation first (HERCULES)",
     "Gazebo baseline frozen as evidence, not developed further"], name="Decision")
card(s, 6.76, 4.1, 6.1, 2.75, "Safety rule kept all project long", ["Software never sends motion commands to the real robot",
     "Commands are prepared; a person runs them", "Simulation may be driven automatically"], fill=RGBColor(0xFB, 0xEC, 0xEA), head_color=RED, name="Safety")

s = content("2 · Setup", "3 – 26 Sep · HERCULES simulator", "A simulator where a drone and a ground robot work together",
            "docs/knowledge_base/simulator.md · results/20260929_rural_australia_figures/ · experiments/20261014_lake_survey/")
bullets(s, 0.46, 1.95, 6.2, 5.0, [[("HERCULES on Unreal Engine: ", {"bold": True}), ("drone (Drone1) and Husky (Husky1) in one scene", {})],
        [("Cesium for Unreal on Linux: ", {"bold": True}), ("Sherbrooke smoke test passed", {})],
        [("Port to UE 5.4; ", {"bold": True}), ("maps Rural Australia and Lake_Showcase", {})],
        [("Faults found and fixed:", {"bold": True})],
        (1, "every sensor stream on one simulator clock"), (1, "drone and Husky poses are per-vehicle: patches were 3 m off"),
        (1, "ray-tracing Vulkan crash; Fab download crash (KeepSwapChain=0)"), (1, "no brake, then a shaking brake (section 4)"),
        [("Capture pipeline: ", {"bold": True}), ("IMU, pose, LiDAR, drone images and checks per drive", {})]], size=15, name="Sim bullets")
picture(s, R / "results/20260929_rural_australia_figures/ra_camera_views.png", 6.9, 1.95, 5.95, 2.3, name="RA views")
picture(s, R / "experiments/20261014_lake_survey/C/top_scene.png", 6.9, 4.4, 2.9, 2.5, name="Lake survey")
picture(s, D / "fig/crop_rviz_husky_model.jpg", 9.95, 4.4, 2.9, 2.5, name="Husky in RViz")

s = content("2 · Setup", "Real vs simulated robot", "Two robots: their numbers are never mixed",
            "docs/field/JACKAL_REFERENCE.md · docs/reference/HUSKY_SIM_REFERENCE.md")
table(s, 0.46, 2.0, 12.4, [["", "Real Jackal j100_0751", "Simulated Husky (HERCULES)", "Real Husky A200 (spec)"],
      ["Used for", "Field sessions 1–3", "All simulation work", "Battery model parameters"],
      ["Speed", "0.53–0.54 m/s driven (one speed)", "0.85 m/s engine cap", "1.0 m/s"],
      ["Mass", "—", "500 kg", "50 kg"],
      ["IMU", "50 Hz (Mz band 1–20 Hz)", "Simulated", "—"],
      ["Battery", "Power 1 Hz; motor current 50 Hz proxy", "None: modelled", "24 V, ≈ 480 Wh"],
      ["Camera", "D435, 0.452 m high, 3.7° up", "Front + drone cameras", "—"]], colw=[1.8, 3.6, 3.5, 3.5], size=13, rowh=0.5, name="Robots")
text(s, 0.46, 5.85, 12.4, 0.9, [[("Rule: ", {"bold": True, "color": GREEN_D}), ("simulation numbers describe the simulated Husky. "
     "A Jackal claim needs Jackal data.", {})]], size=16, name="Rule")

s = content("2 · Setup", "Way of working", "Tools that make every result repeatable and checkable",
            "tools/rae · docs/knowledge_base/ · graphify-out/ · results/*/PROTOCOL.md")
grid = [("rae: one command", ["Start simulator and RViz, survey, capture, explore", "rae status / rae clean before every start"]),
        ("Knowledge base", ["Every solved problem: symptom → cause → fix → evidence", "MISTAKES_AND_LESSONS: rule from each mistake"]),
        ("Preregistered tests", ["Pass/fail rules written and committed before running", "Always against simple baselines"]),
        ("Run records", ["Date, commit, settings, time, energy, CPU/GPU/RAM", "Screen and drone video per mission"])]
for k, (h, b) in enumerate(grid):
    card(s, 0.46 + (k % 2) * 6.3, 1.95 + (k // 2) * 2.5, 6.1, 2.3, h, b, size=14, name=f"Tool {k}")

# ========== Section 3: Aerial prior ==========
divider(3, "Aerial prior", "Reproducing Fortin et al. (ICRA 2025): first in simulation, then on the real Jackal")

s = content("3 · Aerial prior", "Paper method", "Learn terrain cost from drone images, labelled by what the robot felt",
            "docs/paper/PAPER_LINE_BY_LINE_CHECK_2026-10-11.md · results/20261012_SAFIR dataset (paired patches)")
flow = [("Drone patch", "1.5 m patch under the robot's path"), ("Frozen backbone", "ResNet18, DINOv2 or DINOv3 features"),
        ("Small head", "Predicts the robot's labels"), ("Cost map", "Every cell of the drone image"), ("Planner", "Cheapest path (Dijkstra)")]
for k, (h, b) in enumerate(flow):
    x = 0.46 + k * 2.5
    ch = box(s, x, 2.0, 2.4, 0.75, fill=GREEN if k % 2 == 0 else GREEN_D, shape=MSO_SHAPE.CHEVRON if k else MSO_SHAPE.PENTAGON, name=f"Flow {k}")
    p = ch.text_frame.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
    r = p.add_run(); r.text = h; r.font.size = Pt(13); r.font.bold = True; r.font.color.rgb = WHITE
    text(s, x + 0.1, 2.85, 2.25, 0.8, b, size=12, name=f"Flow body {k}")
card(s, 0.46, 3.85, 5.4, 3.05, "Labels from the robot's IMU", ["Self-supervised: no human labelling", "Mz: vertical vibration, per 1.5 m",
     "Mω: bumpiness, roll and pitch rates", "Mp: power drawn"], size=14, name="Labels")
picture(s, D / "w10/s06_3.jpg", 6.1, 3.85, 3.3, 3.05, name="Drone frame")
picture(s, D / "w10/s06_2.jpg", 9.55, 3.85, 3.3, 3.05, name="Front frame")

s = content("3 · Aerial prior", "Simulation · planning", "Simulation: drone cost maps steer the robot off rough ground",
            "results/20260930_costmap_drive_test/ · results/20261002_second_location/, _third_location/ · results/20261006_planner_models/")
picture(s, R / "results/20260930_costmap_drive_test/drive_test.png", 0.46, 1.9, 7.3, 5.0, name="Drive test")
stat(s, 8.1, 1.95, 4.7, "−95 %", "vibration on the planned path vs straight (1.22 vs 24.07 Mz·m), 21 % longer")
bullets(s, 8.0, 3.45, 4.85, 3.5, ["Positive control first: spawned rocks the robot really feels; models learn them and transfer to a re-arranged track",
        "Replicated at two more locations: −92 % and −87 %", "Same with ResNet18 and DINOv3 maps: about −95 %",
        "Only 2–3 drives per case, no confidence intervals"], size=13, space=5, name="Plan bullets")

s = content("3 · Aerial prior", "Simulation · the paper's experiments", "Simulation: the paper's results, and what I corrected",
            "results/20261003_gimbal_experiment/e1_S/table1/TABLE1.md · results/20261003_blur_investigation/ · results/20261006_sprint/ENERGY_VERDICT.md")
table(s, 0.46, 1.95, 7.6, [["Paper result", "First finding", "After checking"],
      ["Table I: drone beats robot camera", "Inverted", ("Drone camera had no gimbal; with one: drone +19 to +27 %", GREEN_D)],
      ["Fig. 3: robot camera only good up close", "Reproduced (DINO)", ("Drone better from 5–6 m", GREEN_D)],
      ["Fig. 4: blur hurts the drone model", "Blur helped", ("Data leak: split by patch; no effect when split by drive", AMBER)],
      ["Fig. 5: paths avoid rough ground", "Reproduced", ("Unseen field: 12 / 12 drives", GREEN_D)],
      ["Power Mp", "Followed the speed controller", ("Wheel energy failed physics tests: not available", RED)]],
      colw=[2.5, 1.9, 3.2], size=12, rowh=0.72, name="Paper table")
picture(s, D / "w10/s04_2.png", 8.3, 1.95, 4.55, 3.2, name="Field E map")
text(s, 8.3, 5.25, 4.55, 1.6, [[("Lesson: ", {"bold": True, "color": GREEN_D}),
     ("split train and test by drive or location, never by patch. Neighbouring patches 0.3 m apart leak the answer.", {})]], size=13, name="Lesson")

s = content("3 · Aerial prior", "Simulation · outcome model", "Simulation test of the trajectory-outcome model: some outputs pass, some fail",
            "results/20261006_trajectory_test/ · results/20261007_time_area_gate/RESULTS.md · docs/knowledge_base/evaluation.md")
rows = [("Vibration Mz, bumpiness Mω, max tilt", "Image head beats constant and speed-only (Mz 0.148 vs 0.273)", "PASS", GREEN),
        ("Closest obstacle d_min", "9 / 10 drives within 0.75 m", "PARTIAL", AMBER),
        ("Time and speed loss", "Not better than speed alone (MAE 3.11 vs 2.45 s)", "FAIL", RED),
        ("Discovered area", "Under-predicted 15–24 %: label counted cells outside the drone survey", "FAIL", RED),
        ("Stall risk (seed-4)", "Brier 0.321 vs constant 0.066", "FAIL", RED),
        ("Energy", "Simulated wheel energy not validated", "NOT TESTED", MUTED)]
for k, (h, b, lab, col) in enumerate(rows):
    y = 2.0 + k * 0.8
    box(s, 0.46, y, 12.4, 0.68, fill=GREY_T if k % 2 else WHITE, name=f"Row {k}")
    badge(s, 0.6, y + 0.18, 1.45, lab, col)
    text(s, 2.2, y + 0.12, 4.0, 0.5, h, size=14, bold=True, name=f"Row head {k}")
    text(s, 6.3, y + 0.12, 6.45, 0.5, b, size=13, name=f"Row body {k}")
text(s, 0.46, 6.85 - 0.05, 12.4, 0.3, "10 fresh held-out drives, predictions frozen before driving", size=11, color=MUTED, name="Note")

s = content("3 · Aerial prior", "26 Sep – 12 Oct · real Jackal", "Real data: three field sessions and the SAFiR dataset",
            "results/20260926_jackal_outdoor_s1/ · experiments/20261004_jackal_outdoor_s2/ · datasets/20261012_SAFIR_dataset (7.8 GB)")
table(s, 0.46, 1.95, 6.6, [["Session", "Surface", "What was recorded"], ["S1 · 26 Sep", "Asphalt", "3 passes, robot sensors, 137 GB"],
      ["S2 · 4 Oct", "Grass, slope", "5 passes, uphill and downhill"], ["S3 · 7 Oct", "Asphalt, grass, gravel", "Drone video over the robot"]],
      colw=[1.5, 1.9, 3.2], size=13, rowh=0.5, name="Sessions")
for k, (n, lab) in enumerate([("887", "paired drone + robot-camera patches"), ("2 068", "labels Mz, Mω, Mp per 1.5 m"), ("91 962", "robot-camera frames")]):
    stat(s, 0.5 + k * 2.2, 4.3, 2.1, n, lab, nsize=30)
text(s, 0.46, 5.75, 6.6, 1.1, "Verified frame by frame; camera mount measured from depth (0.452 m, 3.7° up); robot clock fitted to GPS time",
     size=13, color=MUTED, name="Verified note")
picture(s, D / "w10/s07_2.jpg", 7.3, 1.95, 5.55, 3.1, name="Drone over Jackal")
picture(s, R / "results/20260926_jackal_outdoor_s1/fig2_gnss_track.png", 7.3, 5.1, 2.6, 1.85, name="GNSS track")
picture(s, D / "w10/s10_2.jpg", 10.1, 5.1, 2.75, 1.85, name="Patch pairs")

s = content("3 · Aerial prior", "Real data · labels", "Real data: what the Jackal felt depends on surface and slope",
            "results/20261004_jackal_s1_s2_labels/grass_vs_asphalt.md · results/20261012_SAFIR dataset label graphs")
picture(s, D / "w10/s08_2.png", 0.46, 1.9, 7.4, 5.05, name="Labels per surface")
stat(s, 8.15, 1.95, 2.3, "2.2×", "vibration Mz, grass vs asphalt", nsize=32)
stat(s, 10.55, 1.95, 2.3, "+60 %", "motor energy, grass vs asphalt", nsize=32)
bullets(s, 8.05, 3.45, 4.8, 3.4, ["Grass is the bumpiest (Mω)", "Gravel vibrates the most (Mz)", "Energy follows slope: uphill +113 J per 2.5 m",
        "Limits: one site per surface, one speed, few passes"], size=14, space=6, name="Label bullets")

s = content("3 · Aerial prior", "Real data · models", "Real data: the drone's advantage was not reproduced; no backbone wins everywhere",
            "results/20261012_* Table I (measured mount) · Addendum N (ResNet18 vs DINOv2 vs DINOv3) · Fig. 3 real (13 Oct)")
stat(s, 0.6, 1.95, 2.8, "−1 %", "drone vs robot camera (paper: +21 %)", color=RED, nsize=34)
stat(s, 3.5, 1.95, 2.8, "> 7 m", "only beyond this is the drone reliably better", nsize=34)
bullets(s, 0.46, 3.45, 5.9, 3.4, ["Models beat a constant, but never the surface-type oracle: they recognise the surface, nothing finer",
        "Robot camera is sharp up close; the drone wins far ahead", "DINO appearance clusters: no extra skill on other days"], size=14, space=6, name="Model bullets")
table(s, 6.6, 1.95, 6.25, [["Error (lower is better)", "ResNet18", "DINOv2", "DINOv3"],
      ["Patch, same site: Mz", ("0.195", GREEN_D), "0.207", "0.206"], ["Whole frame, same site: Mz", "0.173", ("0.157", GREEN_D), "0.166"],
      ["New field: Mz", ("0.207", GREEN_D), "0.274", "0.270"], ["New field: Mω", "0.043", "0.035", ("0.034", GREEN_D)]],
      colw=[2.65, 1.2, 1.2, 1.2], size=13, rowh=0.55, name="Backbones")
text(s, 6.6, 4.9, 6.25, 1.9, [[("Best per row in green. ", {"bold": True, "color": GREEN_D}),
     ("No backbone ranking is claimed: the winner changes with the test.", {})]], size=14, name="Backbone note")

s = content("3 · Aerial prior", "Real data · energy and route choice", "Real data: energy per path within 3–9 %, and a less bumpy route",
            "results/20261012_* battery Mp per path · route choice on real drone images (Week 10)")
picture(s, D / "w10/s14_2.png", 0.46, 1.95, 6.6, 2.0, name="Energy per path")
bullets(s, 0.46, 4.1, 6.6, 2.8, ["Battery energy per driven path: 3–9 % error", "Per 1.5 m patch: no skill, the battery reads only 1 Hz",
        "Route choice on a real drone image: candidates, drop beaten routes, mission weights pick one"], size=14, space=6, name="Energy bullets")
picture(s, D / "w10/s16_2.png", 7.3, 1.95, 3.6, 4.9, name="Route choice")
stat(s, 11.05, 2.3, 1.85, "−17 %", "bumpiness, same 19.7 m length", nsize=30)
text(s, 11.05, 4.0, 1.85, 2.5, "Offline on real images; not driven", size=12, color=MUTED, name="Route note")

# ========== Section 4: Exploration ==========
divider(4, "Exploration", "Turning the aerial prior into an explorer that manages time, energy and safety")

s = content("4 · Exploration", "13 Oct · decision D-017", "The aerial prior became one part of an exploration system",
            "docs/status/DECISIONS.md (D-017) · docs/plans/PROJECT_PLAN.md · docs/status/CURRENT_STATUS.md")
ms = [("R0", "Aerial prior", "Exists, with limits", AMBER), ("R1", "Resource monitor", "CPU/GPU/RAM/temp logged", AMBER),
      ("R2", "Map and discovered area", "Ray-cast; LiDAR check done", AMBER), ("R3", "Frontiers and B1", "Done (simulation)", GREEN),
      ("R4", "Terrain-aware utility B3/B4", "Done (simulation)", GREEN), ("R5", "Energy/compute terms, degraded modes", "Compute not in score yet", RED),
      ("R6", "HERCULES B0–B4 ablation", "B2 and full ablation open", AMBER), ("R7", "Supervised Jackal validation", "Not started", MUTED)]
for k, (c, h, st, col) in enumerate(ms):
    x = 0.46 + (k % 4) * 3.12; y = 2.0 + (k // 4) * 2.35
    box(s, x, y, 2.95, 2.1, fill=TINT, name=f"Milestone {c}")
    text(s, x + 0.15, y + 0.1, 1.0, 0.5, c, size=24, bold=True, color=GREEN_D, name=f"{c} code")
    text(s, x + 0.15, y + 0.65, 2.7, 0.75, h, size=14, bold=True, name=f"{c} name")
    badge(s, x + 0.15, y + 1.55, 2.65, st, col, size=10)

s = content("4 · Exploration", "14 Oct · simulation setup", "Lake_Showcase map, a battery model and a resource log",
            "results/20261014_sim_readings/lake/ · ml/energy/drive_power.py, battery.py · scripts/monitoring/resource_logger.py")
picture(s, R / "results/20261014_sim_readings/lake/surface_map_preview.png", 0.46, 1.95, 6.3, 2.4, name="Surface map")
bullets(s, 0.46, 4.5, 6.3, 2.4, ["Woodland rejected: the drone saw only treetops", "Lake_Showcase: grass slopes, sandy beach, lake",
        "Drone survey from 80 m → water / sand / grass / tree map", "Elevation map within 4–8 cm of the robot's real height"], size=14, space=4, name="Map bullets")
card(s, 7.0, 1.95, 5.85, 3.0, "Battery model (the simulator has none)",
     [[("P = v·(m g Crr cosθ + m g sinθ + m a) + μ m g L/4·|ω|", {"bold": True, "size": 14})],
      [("Rolling (Crr: grass 0.075, sand 0.12), climbing, accelerating, skid-steer turning", {"size": 13})],
      [("Battery = 60 W idle + P / 0.5; lead-acid voltage table", {"size": 13})],
      [("Check: 87–166 W at 0.9 m/s; spec ≈ 160 W average", {"size": 13})]], name="Battery")
card(s, 7.0, 5.1, 5.85, 1.8, "Labelled honestly", ["Every energy output says “modelled”, not measured",
     "Resource logger: CPU, RAM, GPU, temperatures at 1 Hz"], fill=GREY_T, head_color=DARK, size=13, name="Honest")

s = content("4 · Exploration", "14–15 Oct · 48 drives", "Checking the data found two simulator faults",
            "results/20261014_sim_readings/lake/RESULTS.md · HERCULES54 branch api-brake · docs/knowledge_base/simulator.md")
for k, (h, sym, cause, fix, proof) in enumerate([
        ("Fault 1: no brake", "Targets reached only uphill; flat and downhill at 0.94–1.38 m/s", "The plugin always set the brake to 0",
         "Changed one plugin function; braking added to the controller", "Downhill 1.36 → 0.55 m/s"),
        ("Fault 2: the brake shook the robot", "Vibration 11× higher than without braking", "Brake switched on and off ~12 times per second",
         "One smooth throttle/brake command, filtered", "~1 switch per second; vibration normal")]):
    x = 0.46 + k * 6.3
    box(s, x, 1.95, 6.1, 4.25, fill=TINT, name=f"Fault {k}")
    text(s, x + 0.2, 2.05, 5.7, 0.45, h, size=18, bold=True, color=GREEN_D, name=f"Fault head {k}")
    for j, (lab, val) in enumerate([("Symptom", sym), ("Cause", cause), ("Fix", fix), ("Proof", proof)]):
        text(s, x + 0.2, 2.65 + j * 0.85, 1.3, 0.7, lab, size=13, bold=True, color=MUTED, name=f"Fault lab {k}{j}")
        text(s, x + 1.5, 2.65 + j * 0.85, 4.45, 0.8, val, size=14, bold=(lab == "Proof"), name=f"Fault val {k}{j}")
text(s, 0.46, 6.35, 12.4, 0.6, [[("A green exit code is not a result. ", {"bold": True, "color": RED}),
     ("Final set: 48 drives, 515 segments, speeds held at 0.50 / 0.70 / 0.85 m/s; both faulty sets kept as records.", {})]], size=14, name="Fault lesson")

s = content("4 · Exploration", "15 Oct · predictor", "Does the drone image help predict a path's cost? Only a little here",
            "results/20261015_predictor/PROTOCOL.md, RESULTS.md (leave-one-lane-out, leave-one-area-out, drive bootstrap)")
table(s, 0.46, 1.95, 7.4, [["Output", "Finding"], ["Time", "Speed explains it; the image adds nothing"],
      ["Vibration", ("Image helps a little: 5–8 % lower error", GREEN_D)], ["Bumpiness, tilt, obstacle, area", ("Nothing beats the constant", RED)],
      ["Energy", ("Helps only by reading slope from shading (r = 0.74)", AMBER)]], colw=[2.6, 4.8], size=13, rowh=0.62, name="Predictor")
card(s, 8.1, 1.95, 4.75, 4.9, "How it was tested", ["4 m patch from the pre-drive survey, rotated to the travel direction",
     "Frozen DINOv2 and ResNet18 on the GPU, 16 components + speed, ridge regression",
     "Baselines: constant, speed-only, surface oracle", "Tested on lanes and areas never seen in training",
     "Rules committed before fitting"], size=13, name="Predictor method")
text(s, 0.46, 5.4, 7.4, 1.4, [[("Message: ", {"bold": True, "color": GREEN_D}),
     ("on this map the drone's value is safety (water, slope), not fine cost prediction.", {})]], size=15, name="Predictor msg")

s = content("4 · Exploration", "15 Oct · how a decision is made", "How the explorer chooses where to go next",
            "ml/exploration/explorer.py · scripts/explore_live.py · results/20261018_lidar_area_check/rviz_slope_obstacles_path.jpg")
steps = ["Discovered area: cells the 15 m sensor has seen", "Frontiers: edges of seen ground → candidate goals",
         "Shortest drivable path to each candidate", "Predicted time, energy, vibration, new area",
         "Hard risk gate: slope > 15°, < 2 m from water, < 1 m from obstacles → rejected",
         "Battery check: go + return + 10 % reserve ≤ energy left", "Score U, pick the highest"]
for k, st in enumerate(steps):
    y = 1.95 + k * 0.7
    c = box(s, 0.46, y + 0.05, 0.45, 0.45, fill=RED if k in (4, 5) else GREEN_D, shape=MSO_SHAPE.OVAL, name=f"Step dot {k}")
    p = c.text_frame.paragraphs[0]; p.alignment = PP_ALIGN.CENTER; c.text_frame.margin_left = c.text_frame.margin_right = 0
    r = p.add_run(); r.text = str(k + 1); r.font.size = Pt(13); r.font.bold = True; r.font.color.rgb = WHITE
    text(s, 1.05, y + 0.02, 5.6, 0.65, st, size=14, name=f"Step text {k}")
text(s, 1.05, 6.85 - 0.2, 5.6, 0.4, "U = 1.0·A/100 − 0.3·T/60 − 0.5·E/10 kJ − 0.2·V/0.2", size=13, bold=True, color=GREEN_D, name="Formula")
picture(s, D / "fig/crop_rviz_slope_obstacles_path.jpg", 6.9, 1.95, 5.95, 4.95, name="RViz explorer")

s = content("4 · Exploration", "15 Oct · 48 offline missions", "The aerial map keeps the robot out of the lake; the resource terms bring it home",
            "results/20261015_explorer/PROTOCOL.md, fig_paths_L8_60kJ.png · 8 starts × 2 energy allowances × 3 explorers")
table(s, 0.46, 1.95, 6.0, [["Explorer", "Gets home", "Into water", "Area per kJ"], ["B1: geometry only", "4 / 16", ("11 / 16", RED), "68"],
      ["B3: + aerial risk gate", "4 / 16", ("0", GREEN_D), "71"], ["B4: + time/energy score, return reserve", ("16 / 16", GREEN_D), ("0", GREEN_D), ("84", GREEN_D)]],
      colw=[2.7, 1.1, 1.1, 1.1], size=13, rowh=0.6, name="Explorers")
bullets(s, 0.46, 4.6, 6.0, 2.3, ["B1 sees obstacles, but the lake looks like flat ground", "B4 gives up ~4 % of total area to keep its reserve, and finds 13 % more area per kJ",
        "Offline, modelled energy, ray-cast area"], size=14, space=5, name="Explorer bullets")
picture(s, R / "results/20261015_explorer/fig_paths_L8_60kJ.png", 6.7, 1.9, 6.15, 5.05, name="Explorer paths")

s = content("4 · Exploration", "15–16 Oct · 3 starts × learning off/on", "Learning from every driven leg halves the energy prediction error",
            "results/20261016_online_learning/learning.png · ml/exploration/online.py · experiments/*_explore_B4_on*/RUN_RECORD.md")
picture(s, R / "results/20261016_online_learning/learning.png", 0.46, 1.9, 7.6, 3.6, name="Learning")
stat(s, 8.3, 1.95, 4.5, "13.5 → 5.7 %", "energy prediction error, legs 5+ (learning off → on)", nsize=34)
stat(s, 8.3, 3.35, 4.5, "3 / 3", "missions home safely, no water, in both modes", nsize=30)
bullets(s, 0.46, 5.65, 12.4, 1.3, ["Per surface: time and energy factors (measured / predicted), pulled towards 1.0 so one odd leg cannot swing the model",
        "Never learned: risk gate, score weights, reserve. Limits: one run per start; the 'truth' is the battery model on real motion"], size=13, space=3, name="Learning bullets")

s = content("4 · Exploration", "18–19 Oct · checks and tools", "LiDAR check: the explorer's area is optimistic; new 3D views to see why",
            "results/20261018_lidar_area_check/README.md, by_distance.json · results/20261019_terrain_cell_size/README.md")
stat(s, 0.6, 1.95, 2.9, "1.46×", "ray-cast area / LiDAR area (84 drives)", color=RED, nsize=34)
stat(s, 3.6, 1.95, 2.9, "100 %", "of LiDAR cells inside the ray cast", nsize=34)
bullets(s, 0.46, 3.45, 6.0, 3.4, ["All the excess is 5–15 m from the track: LiDAR sees 100 % at 3 m, 61 % at 10 m, 27 % at 14 m",
        "Fix next: shorter range or distance weighting, then re-run B1/B3/B4",
        "3D RViz: terrain and LiDAR coloured by height, Husky and drone models; finer 0.25 m cells",
        "Mission view: dashed candidate paths, solid chosen path"], size=13, space=5, name="Check bullets")
picture(s, D / "fig/crop_rviz_3d_height_lidar.jpg", 6.7, 1.95, 6.15, 2.45, name="3D view")
picture(s, D / "fig/crop_rviz_drone_model.jpg", 6.7, 4.5, 3.0, 2.4, name="Drone model")
picture(s, R / "results/20261019_terrain_cell_size/cells.png", 9.85, 4.5, 3.0, 2.4, name="Cell size")

# ========== Section 5: Lessons and next ==========
divider(5, "Lessons & next", "What I learned about doing research honestly, and what comes next")

s = content("5 · Lessons & next", "Research integrity", "Results I can trust: how the work was checked",
            "docs/knowledge_base/MISTAKES_AND_LESSONS.md · AGENTS.md (Research Integrity) · _QUARANTINE_FABRICATED_DATA_20260917/README.md")
grid = [("Rules before results", ["Pass/fail tests committed before running", "Scored unedited, even when they failed"]),
        ("Always a baseline", ["Constant, speed-only and surface oracle", "A model that cannot beat them is not a result"]),
        ("Failures are kept", ["No-brake and shaking-brake sets, stuck legs, failed starts", "Labelled, never deleted"]),
        ("Corrections made openly", ["“Blur helps” was a data leak", "Report wording narrowed; area over-count reported",
                                     "Invalid synthetic data (17 Sep) quarantined, rules added"])]
for k, (h, b) in enumerate(grid):
    card(s, 0.46 + (k % 2) * 6.3, 1.95 + (k // 2) * 2.5, 6.1, 2.3, h, b, size=14, name=f"Integrity {k}")

s = content("5 · Lessons & next", "Summary", "What works, and what does not yet",
            "sections 3–4 of this presentation · docs/status/CURRENT_STATUS.md")
card(s, 0.46, 1.95, 6.1, 4.95, "Works", ["Simulation: drone cost maps avoid rough ground (−87 to −95 % vibration)",
     "Simulation: with a gimballed camera the drone beats the robot camera (+19 to +27 %)",
     "Aerial risk gate keeps the explorer out of water (0 / 16)", "B4 always returns home (16 / 16), 13 % more area per kJ",
     "Online learning: energy error 13.5 → 5.7 %", "Real: energy per path 3–9 %; route −17 % bumpiness"], size=14, name="Works")
card(s, 6.76, 1.95, 6.1, 4.95, "Not yet", ["Real Jackal: drone advantage not reproduced (−1 %)",
     "Images add little beyond surface type and slope", "Simulated energy is modelled, not measured",
     "Compute logged but not in the score; no degraded modes", "Discovered area over-counted ~46 % vs LiDAR",
     "No exploration run on the real Jackal"], fill=RGBColor(0xFB, 0xEC, 0xEA), head_color=RED, size=14, name="Not yet")

s = content("5 · Lessons & next", "Next steps", "Next steps", "docs/plans/PROJECT_PLAN.md · docs/plans/FIELD_SESSION4_PROTOCOL_2026-10-14.md")
nxt = [("1", "Calibrate discovered area to the LiDAR", "Distance weighting, then re-run B1/B3/B4", "R2"),
       ("2", "Compute in the score + degraded modes", "Low battery or high load changes the plan", "R5"),
       ("3", "B2 and the full B0–B4 ablation", "At several locations, live in HERCULES", "R6"),
       ("4", "Jackal field session 4", "Drone video at 2–3 speeds, battery notes, new site ≥ 200 m away", "R7"),
       ("5", "Supervised Jackal exploration", "A person approves every motion command", "R7")]
for k, (n, h, b, m) in enumerate(nxt):
    y = 1.95 + k * 0.98
    box(s, 0.46, y, 12.4, 0.85, fill=TINT if k % 2 == 0 else GREY_T, name=f"Next {n}")
    c = box(s, 0.6, y + 0.17, 0.5, 0.5, fill=GREEN_D, shape=MSO_SHAPE.OVAL, name=f"Next dot {n}")
    p = c.text_frame.paragraphs[0]; p.alignment = PP_ALIGN.CENTER; c.text_frame.margin_left = c.text_frame.margin_right = 0
    r = p.add_run(); r.text = n; r.font.size = Pt(15); r.font.bold = True; r.font.color.rgb = WHITE
    text(s, 1.3, y + 0.17, 5.0, 0.5, h, size=16, bold=True, name=f"Next head {n}")
    text(s, 6.3, y + 0.19, 5.2, 0.5, b, size=14, name=f"Next body {n}")
    badge(s, 11.75, y + 0.25, 0.95, m, GREEN, size=11)

# ========== Thank you ==========
s = prs.slides.add_slide(L["Title Slide"])
for ph in list(s.placeholders): ph._element.getparent().remove(ph._element)
s.shapes.add_picture(str(FULL), 0, 0, SW, SH).name = "Closing illustration"
text(s, 0.5, 2.2, 7.2, 1.0, "Merci pour votre attention", size=32, bold=True, color=WHITE, name="Thanks")
text(s, 0.5, 3.3, 6.3, 0.6, "Thank you — questions?", size=22, color=RGBColor(0xCF, 0xE8, 0xD1), name="Thanks EN")
text(s, 0.5, 4.6, 6.0, 0.9, [[("Ali Sher Haidari", {"bold": True, "size": 16, "color": WHITE})],
                             [("Ali.Sher.Haidari@USherbrooke.ca", {"size": 13, "color": RGBColor(0xCF, 0xE8, 0xD1)})]], name="Contact")

prs.save(OUT)
print("saved", OUT, len(prs.slides), "slides")
