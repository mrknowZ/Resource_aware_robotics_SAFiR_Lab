#!/usr/bin/env python3
"""Week-8 deck, version 3: one story without repeats (user request 2026-10-06), short 2 to 3 word bullets.
Title → paper baseline → outline → simulation (setup, image to label, model, features, two results) → planner check
→ real world (session, result, robot camera) → planner sim vs real → where we are → what we will achieve → thanks.
Built ON the Week-7 template: its title, agenda, content, real-world and thanks slides (18-slide base made with
add_slide.py + clean.py); only text, pictures, native tables and native arrows/chevrons are added.
Usage: fill_week08_v3.py <base.pptx> <out.pptx>"""
import copy
import json
import sys
from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt

BASE, OUT = sys.argv[1], sys.argv[2]
REPO = Path('/home/holetown/resource_aware_exploration')
W8 = REPO / 'results/20261005_week08_presentation'; V3 = W8 / 'v3'; US = W8 / 'ugv_samples'
CH = REPO / 'results/20261004_charts'
A = '{http://schemas.openxmlformats.org/drawingml/2006/main}'
NAVY, GOLD, DARK, GREY = RGBColor(0x0E, 0x1E, 0x35), RGBColor(0xC5, 0xA3, 0x44), RGBColor(0x1A, 0x1A, 0x1A), RGBColor(0x6E, 0x7A, 0x96)
p = Presentation(BASE)
S = list(p.slides)
assert len(S) == 18, len(S)


def shape(slide, name):
    return [sh for sh in slide.shapes if sh.name == name][0]


def set_lines(sh, lines):
    """Replace a text box's paragraphs, cloning the first paragraph's formatting (template fonts and bullets)."""
    tf = sh.text_frame
    proto = copy.deepcopy(tf.paragraphs[0]._p)
    for p_ in list(tf._txBody.findall(A + 'p')):
        tf._txBody.remove(p_)
    for line in lines:
        np_ = copy.deepcopy(proto)
        runs = np_.findall(A + 'r')
        for r in runs[1:]:
            np_.remove(r)
        if runs:
            runs[0].find(A + 't').text = line
        tf._txBody.append(np_)


def title(slide, text):
    set_lines(shape(slide, 'Text 0'), [text])


def drop(slide, name):
    for sh in [s for s in slide.shapes if s.name == name]:
        sh._element.getparent().remove(sh._element)


def pageno(slide, n):
    for sh in slide.shapes:
        if sh.has_text_frame and sh.text_frame.text.strip().isdigit() and sh.left > Inches(12) and sh.top > Inches(7):
            set_lines(sh, [str(n)])


def pic(slide, path, x, y, w, h):
    """Picture fitted (aspect kept) and centred in the box (inches)."""
    iw, ih = Image.open(path).size
    ww, hh = (h * iw / ih, h) if w / h > iw / ih else (w, w * ih / iw)
    return slide.shapes.add_picture(str(path), Inches(x + (w - ww) / 2), Inches(y + (h - hh) / 2), Inches(ww), Inches(hh))


def bullets(slide, lines, x, y, w, h):
    sh = shape(slide, 'Text 2')
    set_lines(sh, lines)
    sh.left, sh.top, sh.width, sh.height = Inches(x), Inches(y), Inches(w), Inches(h)


def text_box(slide, x, y, w, h, lines, size=14, bold=False, colour=DARK, align=PP_ALIGN.LEFT):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame; tf.word_wrap = True
    for i, line in enumerate(lines):
        para = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        para.alignment = align
        r = para.add_run(); r.text = line
        r.font.name, r.font.size, r.font.bold, r.font.color.rgb = 'Arial', Pt(size), bold, colour
    return tb


def table(slide, rows, x, y, w, col_w, size=14, row_h=0.5):
    shp = slide.shapes.add_table(len(rows), len(rows[0]), Inches(x), Inches(y), Inches(w), Inches(row_h * len(rows)))
    t = shp.table
    for j, cw in enumerate(col_w):
        t.columns[j].width = Inches(cw)
    for i, row in enumerate(rows):
        t.rows[i].height = Inches(row_h)
        for j, val in enumerate(row):
            c = t.cell(i, j)
            c.fill.solid(); c.fill.fore_color.rgb = NAVY if i == 0 else (RGBColor(0xF2, 0xF2, 0xF2) if i % 2 else RGBColor(0xFF, 0xFF, 0xFF))
            para = c.text_frame.paragraphs[0]; para.text = ''
            r = para.add_run(); r.text = str(val)
            r.font.name, r.font.size, r.font.bold = 'Arial', Pt(size), i == 0 or j == 0
            r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF) if i == 0 else DARK
    return shp


def arrow(slide, x, y, w=0.32, h=0.36):
    ar = slide.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(x), Inches(y), Inches(w), Inches(h))
    ar.fill.solid(); ar.fill.fore_color.rgb = DARK; ar.line.fill.background()


def steps(slide, items, y_img, h_img, x0=0.45, gap=0.45, total_w=12.45):
    """Images in a row with native arrows between them and a bold label under each: items = [(label, path, width)]."""
    x = x0
    for k, (label, path_, w) in enumerate(items):
        pic(slide, path_, x, y_img, w, h_img)
        text_box(slide, x - 0.15, y_img + h_img + 0.05, w + 0.3, 0.45, [label], size=15, bold=True, align=PP_ALIGN.CENTER)
        if k < len(items) - 1:
            arrow(slide, x + w + (gap - 0.32) / 2, y_img + h_img / 2 - 0.18)
        x += w + gap


def content(i, t, bl=None, geo=None):
    s = S[i]
    title(s, t)
    drop(s, 'Picture 5')
    if bl:
        bullets(s, bl, *geo)
    else:
        drop(s, 'Text 2')
    return s


# 1 title: template unchanged except the date
set_lines(shape(S[0], 'Text 6'), ['06-Oct-2026'])

# 2 paper baseline
s = content(1, 'Paper baseline', ['Fortin et al. 2025', 'Drone sees terrain', 'Robot gives labels', 'Drone 21 % better'], (0.6, 4.75, 6.0, 2.3))
pic(s, W8 / 'paper_fig/fortin2024_fig2_pipeline.png', 0.45, 1.1, 12.4, 3.05)
text_box(s, 0.45, 4.15, 12.4, 0.4, ['UAV assisted self supervised terrain awareness, arXiv 2409.18253, Fig. 2'], size=11, colour=GREY, align=PP_ALIGN.CENTER)
text_box(s, 7.0, 4.75, 5.8, 2.0, ['Our goal', 'Reproduce', 'Compare models', 'Plan safe paths'],
         size=15, colour=NAVY).text_frame.paragraphs[0].runs[0].font.bold = True

# 3 outline (template agenda slide)
title(S[2], 'Outline')
ag = shape(S[2], 'Text 1')
set_lines(ag, ['1. Paper baseline', '2. Simulation', '3. Planner check', '4. Real world', '5. Where we are'])
ag.height = Inches(3.0)

# --- simulation ---
s = content(3, 'Simulation setup', ['HERCULES simulator', 'Husky + drone at 20 m'], (0.6, 6.2, 12.1, 0.8))
pic(s, US / 'sim/annotated_uav_view.png', 0.6, 1.1, 5.0, 5.0)
pic(s, US / 'sim/annotated_ugv_view.png', 5.85, 1.1, 7.1, 5.0)

s = content(4, 'From image to label', ['Labels are free', 'No hand labelling'], (0.6, 6.2, 12.1, 0.8))
FL = US / 'flow'
steps(s, [('1  Drone image', FL / '1_drone_view_patches.png', 3.6), ('2  1.5 m patches', FL / '2_patches.png', 3.6),
          ('3  Robot feels it (IMU)', FL / '3_labels.png', 3.6)], 1.15, 4.4, x0=0.75, gap=0.6)

s = content(5, 'Model: ResNet18', ['Patch in, vibration out', 'DINOv2 / DINOv3: frozen'], (0.6, 5.85, 12.1, 1.1))
pic(s, W8 / 'resnet18/resnet18_layers.png', 0.35, 1.1, 12.6, 4.65)

s = content(6, 'Features from the top view', ['No labels used', 'Rock + gravel stand out', 'Trees, shadows apart'], (9.55, 1.6, 3.6, 3.6))
pic(s, W8 / 'topview/dino_patches/figure.png', 0.35, 1.05, 9.1, 6.0)

s = content(7, 'Result: drone vs robot camera', ['Drone wins', '+19 to +27 %', 'Matches paper'], (10.0, 1.6, 3.1, 3.0))
pic(s, CH / 'sim/S2_table1_drone_vs_front.png', 0.3, 1.2, 9.6, 5.4)

s = content(8, 'Result: which model is best', ['DINOv2: best map', 'ResNet18: rock too low', 'Same safe path'], (0.6, 4.5, 7.3, 1.8))
pm = json.loads((W8 / 'model_check/pred_vs_measured.json').read_text())
ms, mo, f2 = pm['measured'], pm['models'], (lambda v: f'{v:.2f}')
table(s, [['Vibration Mz', 'Smooth', 'Gravel', 'Rock', 'Map error'],
          ['Measured', f2(ms['smooth']), f2(ms['fine_gravel']), f2(ms['coarse_rock']), ''],
          *[[nm, f2(mo[k]['smooth']), f2(mo[k]['fine_gravel']), f2(mo[k]['coarse_rock']), f'{mo[k]["map_rmse"]:.3f}']
            for k, nm in (('resnet18', 'ResNet18'), ('dinov2', 'DINOv2'), ('dinov3', 'DINOv3'))]],
      0.4, 1.2, 7.5, [2.0, 1.3, 1.3, 1.3, 1.6], size=14, row_h=0.55)
pic(s, W8 / 'model_check/pred_vs_measured.png', 8.05, 1.15, 5.0, 3.4)
text_box(s, 0.6, 6.5, 12.0, 0.5, ['Held out track, mean of 3 seeds. Map error = RMSE vs measured, lower is better.'], size=10, colour=GREY)

# --- planner check: UAV image -> model cost map -> path -> drive -> measure ---
s = content(9, 'Planner check: does the model work?', ['Global: Dijkstra', 'Local: pure pursuit', '95 % less vibration'], (0.6, 6.0, 12.1, 1.0))
steps(s, [('1  UAV image', W8 / 'topview/heldout_track_topview.png', 2.75),
          ('2  Cost map + path', REPO / 'results/20260930_costmap_drive_test/plan_dinov2_s0/drive_plan.png', 3.0),
          ('3  Drive + measure', V3 / 'drive_test_measured.png', 5.4)], 1.1, 4.3, x0=0.5, gap=0.55)

s = content(10, 'Result: safer paths', ['87 to 99.8 % less vibration', 'Only 3 to 44 % longer', '12 / 12 unseen drives'], (9.2, 1.6, 3.9, 3.4))
pic(s, CH / 'sim/S1_costmap_paths_vs_straight.png', 0.4, 1.2, 8.7, 5.5)

# --- real world (template real-world frame) ---
s = S[11]
title(s, 'Real world: Jackal')
set_lines(shape(s, 'Text 2'), ['Asphalt + grass'])
drop(s, 'Picture 5'); drop(s, 'Picture 7')
pic(s, V3 / 's2_grass_collage.jpg', 0.6, 1.75, 5.04, 5.5)
pic(s, CH / 'real/R4_vibration_along_pass.png', 5.63, 1.3, 7.71, 3.4)
for name, big, small in (('TextBox 9', '2', 'sessions'), ('TextBox 10', '2.2×', 'grass vibration'), ('TextBox 8', '1.6×', 'grass energy')):
    paras = shape(s, name).text_frame.paragraphs
    for para, txt in ((paras[0], big), (paras[1], small)):
        para.runs[0].text = txt
        for r in para.runs[1:]:
            r._r.getparent().remove(r._r)

s = content(12, 'Real result: grass vs asphalt', ['Grass: 2.2× vibration', 'Grass: +60 % energy', 'Uphill: energy only'], (0.6, 5.95, 12.1, 1.1))
pic(s, CH / 'real/R1_labels_grass_vs_asphalt.png', 0.3, 1.2, 12.7, 4.6)

s = content(13, 'Real: what the robot sees', ['Label every 1.5 m', 'No drone video yet'], (0.6, 6.05, 12.1, 0.9))
pic(s, US / 'real/real_ugv_ground_patches.png', 0.4, 1.1, 12.5, 4.85)

# --- planner sim vs real ---
s = content(14, 'Planner: simulation vs real', ['Real motion: human approves'], (0.6, 5.55, 12.1, 0.6))
table(s, [['', 'Simulation (done)', 'Real Jackal (plan)'],
          ['Map', 'UAV image → model', 'UAV image → model'],
          ['Global planner', 'Dijkstra (ours)', 'Nav2 planner + drone layer'],
          ['Local planner', 'Pure pursuit (ours)', 'Nav2 controller'],
          ['Obstacles', 'Drone depth', 'Drone + LiDAR'],
          ['Driving', 'Automatic script', 'Human supervised'],
          ['Status', '12 / 12 drives OK', 'Not built yet']],
      0.6, 1.2, 12.1, [2.6, 4.75, 4.75], size=15, row_h=0.58)

# --- where we are / what we will achieve ---
s = content(15, 'Where we are', ['Simulation: mostly done', 'Real: data first'], (9.3, 1.8, 3.8, 2.0))
pic(s, V3 / 'progress.png', 0.4, 1.3, 8.7, 4.6)

s = content(16, 'What we will achieve', None)
chev = [('Session 3', 'Gravel + drone video'), ('Train', 'Model on real data'), ('Nav2', 'Drone cost map'), ('Field test', 'Safe real path')]
for k, (big, small) in enumerate(chev):
    x = 0.55 + k * 3.1
    c = s.shapes.add_shape(MSO_SHAPE.CHEVRON, Inches(x), Inches(1.35), Inches(3.0), Inches(1.3))
    c.fill.solid(); c.fill.fore_color.rgb = (NAVY, RGBColor(0x2E, 0x4A, 0x72), RGBColor(0x5B, 0x6F, 0x93), GOLD)[k]
    c.line.fill.background()
    tf = c.text_frame; tf.paragraphs[0].alignment = PP_ALIGN.CENTER
    r = tf.paragraphs[0].add_run(); r.text = big
    r.font.name, r.font.size, r.font.bold, r.font.color.rgb = 'Arial', Pt(18), True, RGBColor(0xFF, 0xFF, 0xFF)
    text_box(s, x + 0.25, 2.75, 2.6, 0.5, [small], size=15, align=PP_ALIGN.CENTER)
# today (simulation, planned path) -> goal (real Jackal)
pic(s, REPO / 'results/20260930_costmap_drive_test/plan_dinov2_s0/drive_plan.png', 2.6, 3.55, 2.4, 3.0)
text_box(s, 2.3, 6.5, 3.0, 0.4, ['Today: simulation'], size=14, bold=True, align=PP_ALIGN.CENTER)
arrow(s, 5.55, 4.85, w=0.9, h=0.5)
pic(s, V3 / 'ugv_grass_view.jpg', 7.0, 3.55, 4.0, 3.0)
text_box(s, 7.0, 6.5, 4.0, 0.4, ['Goal: real Jackal'], size=14, bold=True, colour=NAVY, align=PP_ALIGN.CENTER)

for n, sl in enumerate(p.slides, start=1):
    pageno(sl, n)
p.save(OUT)
print('saved', OUT)
