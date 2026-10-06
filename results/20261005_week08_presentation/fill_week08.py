#!/usr/bin/env python3
"""Fill the Week-8 deck (21 slides: title, project idea + simulation samples, real-Jackal samples, then the Week-08 report): the Week-7 template's own slides (duplicated by add_slide.py, reordered) get new text and
pictures; fonts, bullets, colours, logos and positions of the template's text boxes are kept.
Usage: fill_week08.py <base.pptx> <out.pptx> <hero_and_photos_dir>"""
import copy
import sys
from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt

BASE, OUT, IMG = sys.argv[1], sys.argv[2], Path(sys.argv[3])
REPO = Path('/home/holetown/resource_aware_exploration')
CH = REPO / 'results/20261004_charts'
US = REPO / 'results/20261005_week08_presentation/ugv_samples'
p = Presentation(BASE)
S = list(p.slides)


def shape(slide, name, nth=0):
    hits = [sh for sh in slide.shapes if sh.name == name]
    return hits[nth]


def set_lines(sh, lines, keep_runs=False):
    """Replace a text box's paragraphs with `lines`, cloning the first paragraph's formatting for each line."""
    tf = sh.text_frame
    first = tf.paragraphs[0]._p
    proto = copy.deepcopy(first)
    for p_ in list(tf._txBody.findall('{http://schemas.openxmlformats.org/drawingml/2006/main}p')):
        tf._txBody.remove(p_)
    for line in lines:
        np_ = copy.deepcopy(proto)
        runs = np_.findall('{http://schemas.openxmlformats.org/drawingml/2006/main}r')
        for r in runs[1:]:
            np_.remove(r)
        if runs:
            runs[0].find('{http://schemas.openxmlformats.org/drawingml/2006/main}t').text = line
        tf._txBody.append(np_)


def title(slide, text):
    set_lines(shape(slide, 'Text 0'), [text])


def pageno(slide, n):
    # the template's slide number is a static text box at the bottom right (x > 12 in, y > 7 in)
    for sh in slide.shapes:
        if sh.has_text_frame and sh.text_frame.text.strip().isdigit() and sh.left > Inches(12) and sh.top > Inches(7):
            set_lines(sh, [str(n)])


def drop(slide, name):
    for sh in [s for s in slide.shapes if s.name == name]:
        sh._element.getparent().remove(sh._element)


def pic(slide, path, x, y, w=None, h=None):
    """Add a picture keeping its aspect ratio inside the box (w, h) in inches, centred in the box."""
    iw, ih = Image.open(path).size
    ar = iw / ih
    if w and h:
        if w / h > ar:
            ww, hh = h * ar, h
        else:
            ww, hh = w, w / ar
        x, y = x + (w - ww) / 2, y + (h - hh) / 2
    elif w:
        ww, hh = w, w / ar
    else:
        ww, hh = h * ar, h
    return slide.shapes.add_picture(str(path), Inches(x), Inches(y), Inches(ww), Inches(hh))


def bullets(slide, lines, x=None, y=None, w=None, h=None):
    sh = shape(slide, 'Text 2')
    set_lines(sh, lines)
    if x is not None:
        sh.left, sh.top, sh.width, sh.height = Inches(x), Inches(y), Inches(w), Inches(h)
    return sh


# 1 title — only the date changes
set_lines(shape(S[0], 'Text 6'), ['05-Oct-2026'])
hero = next(sh for sh in S[0].shapes if sh.name == 'Picture 13')
hero_path = IMG / 'hero.jpg'
hero_path.write_bytes(hero.image.blob)

# 11 agenda (comes after the project overview and the sample images)
title(S[10], 'Week – 08 Report')
ag = shape(S[10], 'Text 1')
set_lines(ag, ['1- Drone-map paths (simulation)', '2- Stabilised drone camera', '3- Battery power in the simulator',
               '4- Outdoor session 2 (grass)', '5- Grass vs asphalt results', '6- What is left'])
ag.height = Inches(3.2)
pageno(S[10], 11)

content = [
    # (slide index, title, bullets, bullet box geometry, pictures [(path, x, y, w, h)])
    (1, 'Project idea', ['UAV looks from above → map of the area', 'UGV feels the ground → free labels', 'Model: image → cost → safe path'],
     (0.6, 5.65, 12.1, 1.35), [(hero_path, 0.45, 1.05, 12.4, 4.45)]),
    (3, 'Simulation – what UAV and UGV see', ['UAV: 20 m above, whole area', 'UGV: front camera, ground ahead'],
     (0.6, 6.15, 12.1, 0.8), [(US / 'sim/sim_drone_view.png', 0.6, 1.15, 4.9, 4.9), (US / 'sim/sim_front_camera_rock.png', 5.8, 1.15, 7.1, 4.9)]),
    (4, 'Simulation – same patch, two views', ['Patch: 1.5 m × 1.5 m', 'Label: vibration Mz', 'Rock > gravel > smooth'],
     (10.2, 1.6, 2.9, 3.4), [(US / 'sim/sim_patch_pairs_uav_vs_ugv.png', 0.4, 1.15, 9.7, 5.7)]),
    (5, 'Simulation – feature extraction', ['DINOv3, no training', 'Same colour = same terrain', 'Sky, plants, ground split'],
     (9.3, 1.6, 3.8, 3.4), [(US / 'sim/sim_ugv_features.png', 0.4, 1.15, 8.8, 5.8)]),
    (6, 'Path extraction', ['Drone image → 1.5 m patches', 'Model → cost map', 'Planner → smooth path'],
     (0.6, 6.0, 12.1, 0.9), [(REPO / 'results/20260930_costmap_heldout/costmaps_heldout.png', 0.4, 1.1, 12.5, 4.9)]),
    (7, 'Model inputs and outputs', ['Inputs: drone image, path + speed', 'Robot and sensors fixed',
                                     'Outputs: time, energy, vibration', 'Speed loss, area seen, risk'],
     (0.6, 1.4, 5.6, 3.6), [(REPO / 'results/20261002_paper_completion/e4_fig5/plan_Mz/drive_plan.png', 6.4, 1.2, 6.6, 5.4)]),
    (8, 'Real Jackal – what the UGV sees', ['Session 1: asphalt · Session 2: grass', 'Grass: higher vibration Mz'],
     (0.6, 6.05, 12.1, 0.9), [(US / 'real/real_ugv_ground_patches.png', 0.4, 1.1, 12.5, 4.85)]),
    (9, 'Real Jackal – feature extraction', ['Same DINOv3 model', 'Sky, trees, ground split', 'Model on real data: next'],
     (9.3, 1.6, 3.8, 3.4), [(US / 'real/real_ugv_features.png', 0.4, 1.15, 8.8, 5.8)]),
    (11, 'Drone-map paths (simulation)', ['−87 to −99.8 % vibration', 'Paths only 3–44 % longer', '4 sites tested'],
     (9.2, 1.6, 3.9, 3.0), [(CH / 'sim/S1_costmap_paths_vs_straight.png', 0.4, 1.2, 8.7, 5.5)]),
    (12, 'Drone vs front camera', ['Fixed camera: front wins', 'Gimbal: drone wins', '+19 to +27 %', 'Matches paper'],
     (10.0, 1.6, 3.1, 3.4), [(CH / 'sim/S2_table1_drone_vs_front.png', 0.3, 1.2, 9.6, 5.4)]),
    (13, 'Fix: stabilised drone camera', ['Tilt moved patches 2–3 m', 'Software gimbal: 0.008°', 'Error 2.6 m → 0.4 m'],
     (8.6, 1.6, 4.4, 3.0), [(CH / 'sim/S3_gimbal_registration_error.png', 0.4, 1.2, 8.1, 5.5)]),
    (14, 'Unseen field test', ['Field never seen in training', '12 / 12 drives passed', 'Vibration −99.8 %', 'Tree shadow fools map'],
     (8.4, 1.6, 4.6, 3.6), [(REPO / 'results/20261002_paper_completion/e4_fig5/fig5_field_E.png', 2.6, 1.05, 5.6, 6.0)]),
    (15, 'Battery power in the simulator', ['Old power label = controller', 'Added wheel-energy sensor', 'Validation test next'],
     (8.4, 1.6, 4.6, 3.0), [(CH / 'sim/S6_power_proxy_vs_throttle.png', 0.4, 1.2, 7.9, 5.5)]),
    (17, 'Grass vs asphalt', ['Grass: 2.2× vibration', 'Grass: +60 % motor energy'],
     (0.6, 5.95, 12.1, 0.9), [(CH / 'real/R1_labels_grass_vs_asphalt.png', 0.3, 1.2, 12.7, 4.6)]),
    (18, 'Surface vs slope', ['Grass: more vibration + energy', 'Uphill: more energy only', 'One site each (first result)'],
     (8.8, 1.6, 4.3, 3.4), [(CH / 'real/R2_surface_vs_slope_effects.png', 0.4, 1.2, 8.3, 5.5)]),
]
for i, t, bl, geo, pics in content:
    s = S[i]
    title(s, t)
    drop(s, 'Picture 5')
    bullets(s, bl, *geo)
    for path_, x, y, w, h in pics:
        pic(s, path_, x, y, w, h)
    pageno(s, i + 1)

# 3 method flow chart (simulation images; arrows and labels drawn as native shapes in the template's Arial / dark grey)
s = S[2]
title(s, 'How it works (simulation)')
drop(s, 'Picture 5')
bullets(s, ['Labels are free: the robot drives, its IMU measures'], 0.6, 6.35, 12.1, 0.6)
FL = US / 'flow'
steps = [('1  Drone image', FL / '1_drone_view_patches.png'), ('2  Cut 1.5 m patches', FL / '2_patches.png'),
         ('3  Label (robot IMU)', FL / '3_labels.png'), ('4  Traversability cost → path', FL / '4_traversability_costmap.png')]
col_w, gap, x0, y_img, h_img = 2.75, 0.45, 0.45, 1.2, 4.3
for k, (label, path_) in enumerate(steps):
    x = x0 + k * (col_w + gap)
    pic(s, path_, x, y_img, col_w, h_img)
    tb = s.shapes.add_textbox(Inches(x), Inches(y_img + h_img + 0.1), Inches(col_w), Inches(0.5))
    para = tb.text_frame.paragraphs[0]; para.alignment = PP_ALIGN.CENTER
    run = para.add_run(); run.text = label
    run.font.name, run.font.size, run.font.bold, run.font.color.rgb = 'Arial', Pt(15), True, RGBColor(0x1A, 0x1A, 0x1A)
    if k < len(steps) - 1:
        ar = s.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(x + col_w + 0.07), Inches(y_img + h_img / 2 - 0.2), Inches(gap - 0.14), Inches(0.4))
        ar.fill.solid(); ar.fill.fore_color.rgb = RGBColor(0x1A, 0x1A, 0x1A); ar.line.fill.background()
pageno(s, 3)

# 17 real world (template slide 14 frame)
s = S[16]
title(s, 'Real World Experiment – Grass')
bullets(s, ['Drive a Jackal on grass'])
drop(s, 'Picture 5'); drop(s, 'Picture 7')
pic(s, IMG / 's2_grass_collage.jpg', 0.6, 1.75, 5.04, 5.5)
pic(s, CH / 'real/R4_vibration_along_pass.png', 5.63, 1.3, 7.71, 3.4)
for name, big, small in (('TextBox 9', '5', 'grass passes'), ('TextBox 10', '2.2×', 'vs asphalt'), ('TextBox 8', '2', 'surfaces')):
    paras = shape(s, name).text_frame.paragraphs      # template: big number (34 pt) then small label (13 pt)
    for para, txt in ((paras[0], big), (paras[1], small)):
        runs = para.runs
        runs[0].text = txt
        for r in runs[1:]:
            r._r.getparent().remove(r._r)
pageno(s, 17)

# 20 what is left
s = S[19]
title(s, 'What is left')
drop(s, 'Picture 5')
bullets(s, ['Paper experiments (sim): 4 / 6 done', 'Supervisor outputs (real): 6 / 10 done', 'Field data: 2 / 6 done (gravel, drone, speeds)',
            'Model on real data: not started', 'Next: session 3 — gravel + drone + 3 speeds'], 0.6, 1.4, 7.6, 4.2)
pic(s, IMG / 'ugv_grass_view.jpg', 8.5, 1.5, 4.4, 3.3)
pageno(s, 20)

pageno(S[20], 21)
p.save(OUT)
print('saved', OUT)
