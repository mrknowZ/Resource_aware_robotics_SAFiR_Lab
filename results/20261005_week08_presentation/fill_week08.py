#!/usr/bin/env python3
"""Fill the Week-8 deck (28 slides: title, project idea, method, ResNet18 layers, top view + features, predicted vs measured, simulation samples, planners, inputs/outputs table, real-Jackal samples, then the Week 08 report with BEV and model comparison): the Week-7 template's own slides (duplicated by add_slide.py, reordered) get new text and
pictures; fonts, bullets, colours, logos and positions of the template's text boxes are kept.
Usage: fill_week08.py <base.pptx> <out.pptx> <hero_and_photos_dir>"""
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

BASE, OUT, IMG = sys.argv[1], sys.argv[2], Path(sys.argv[3])
REPO = Path('/home/holetown/resource_aware_exploration')
CH = REPO / 'results/20261004_charts'
W8 = REPO / 'results/20261005_week08_presentation'
US = W8 / 'ugv_samples'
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


NAVY, GOLD, DARK = RGBColor(0x0E, 0x1E, 0x35), RGBColor(0xC5, 0xA3, 0x44), RGBColor(0x1A, 0x1A, 0x1A)


def text_box(slide, x, y, w, h, lines, size=14, bold=False, colour=DARK, align=PP_ALIGN.LEFT):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame; tf.word_wrap = True
    for i, line in enumerate(lines):
        para = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        para.alignment = align
        r = para.add_run(); r.text = line
        r.font.name, r.font.size, r.font.bold, r.font.color.rgb = 'Arial', Pt(size), bold, colour
    return tb


def table(slide, rows, x, y, w, col_w, size=12, row_h=0.36, bold_first_col=True):
    """Native table in the template's Arial and navy; header row navy with white text, body rows banded."""
    shp = slide.shapes.add_table(len(rows), len(rows[0]), Inches(x), Inches(y), Inches(w), Inches(row_h * len(rows)))
    t = shp.table
    for j, cw in enumerate(col_w):
        t.columns[j].width = Inches(cw)
    for i, row in enumerate(rows):
        t.rows[i].height = Inches(row_h)
        for j, val in enumerate(row):
            c = t.cell(i, j)
            c.fill.solid(); c.fill.fore_color.rgb = NAVY if i == 0 else (RGBColor(0xF2, 0xF2, 0xF2) if i % 2 else RGBColor(0xFF, 0xFF, 0xFF))
            c.margin_top = c.margin_bottom = Inches(0.03)
            para = c.text_frame.paragraphs[0]
            para.text = ''
            r = para.add_run(); r.text = str(val)
            r.font.name, r.font.size = 'Arial', Pt(size)
            r.font.bold = i == 0 or (bold_first_col and j == 0)
            r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF) if i == 0 else DARK
    return shp


# 1 title: only the date changes
set_lines(shape(S[0], 'Text 6'), ['05-Oct-2026'])
hero = next(sh for sh in S[0].shapes if sh.name == 'Picture 13')
hero_path = IMG / 'hero.jpg'
hero_path.write_bytes(hero.image.blob)

# 12 agenda (after the project overview and the sample images)
title(S[11], 'Week 08 Report')
ag = shape(S[11], 'Text 1')
set_lines(ag, ['1. Drone map paths (simulation)', '2. Front camera BEV', '3. Drone vs front camera', '4. Model comparison',
               '5. Stabilised drone camera', '6. Battery power in the simulator', '7. Outdoor session 2 (grass)',
               '8. Grass vs asphalt results', '9. What is left'])
ag.height = Inches(4.6)
pageno(S[11], 12)

content = [
    # (slide index, title, bullets, bullet box geometry, pictures [(path, x, y, w, h)])
    # slide 2 = the paper only (Fortin et al. 2025, Fig. 2 + abstract / Sec. III facts), no project images
    (1, 'Project idea (paper)', ['UGV and UAV images: 1.5 m patches along the robot path', 'ResNet18 + MLP learns terrain labels, no hand labelling',
                                 'Labels from the robot: Mz (vertical shaking), Mω (roll and pitch rate), Mp (battery power)',
                                 'Paper result: drone view 21.37 % better than the robot camera'],
     (0.6, 4.6, 12.1, 2.3), [(W8 / 'paper_fig/fortin2024_fig2_pipeline.png', 0.45, 1.1, 12.4, 3.05)]),
    (3, 'Simulation: what UAV and UGV see', ['Same 1.5 m patches drawn in both views', 'Far patches shrink in the UGV camera'],
     (0.6, 6.2, 12.1, 0.8), [(US / 'sim/annotated_uav_view.png', 0.6, 1.1, 5.0, 5.0), (US / 'sim/annotated_ugv_view.png', 5.85, 1.1, 7.1, 5.0)]),
    (4, 'Simulation: same patch, two views', ['Patch: 1.5 m × 1.5 m', 'Label: vibration Mz', 'Rock > gravel > smooth'],
     (10.2, 1.6, 2.9, 3.4), [(US / 'sim/sim_patch_pairs_uav_vs_ugv.png', 0.4, 1.15, 9.7, 5.7)]),
    (5, 'Simulation: feature extraction', ['DINOv3, no training', 'Same colour = same terrain', 'Sky, plants, ground split'],
     (9.3, 1.6, 3.8, 3.4), [(US / 'sim/sim_ugv_features.png', 0.4, 1.15, 8.8, 5.8)]),
    (6, 'Path extraction (obstacles included)', ['Cyan = obstacles, avoided', 'Path avoids rock and gravel', '41 to 42 m vs 33.5 m straight', 'Same result for all 3 models'],
     (9.75, 1.6, 3.4, 3.6), [(W8 / 'plans/plans_3models_obstacles.png', 0.4, 1.15, 9.2, 5.7)]),
    (9, 'Real Jackal: what the UGV sees', ['Session 1: asphalt, Session 2: grass', 'Grass: higher vibration Mz'],
     (0.6, 6.05, 12.1, 0.9), [(US / 'real/real_ugv_ground_patches.png', 0.4, 1.1, 12.5, 4.85)]),
    (10, 'Real Jackal: feature extraction', ['Same DINOv3 model', 'Sky, trees, ground split', 'Model on real data: next'],
     (9.3, 1.6, 3.8, 3.4), [(US / 'real/real_ugv_features.png', 0.4, 1.15, 8.8, 5.8)]),
    (12, 'Drone map paths (simulation)', ['87 to 99.8 % less vibration', 'Paths only 3 to 44 % longer', '4 sites tested'],
     (9.2, 1.6, 3.9, 3.0), [(CH / 'sim/S1_costmap_paths_vs_straight.png', 0.4, 1.2, 8.7, 5.5)]),
    (13, "Front camera BEV (bird's eye view)", ['Yes, the UGV baseline uses BEV', 'Front camera projected on flat ground',
                                              'Camera pose from simulator, 0.78 m high', 'Same patch as drone: 9 of 9 spots match'],
     (0.6, 4.75, 12.1, 2.0), [(REPO / 'results/20261001_bev_vs_drone/check_same_patch_front_vs_drone.png', 0.4, 1.15, 12.5, 3.4)]),
    (14, 'Drone vs front camera', ['Fixed camera: front wins', 'Gimbal: drone wins', '+19 to +27 %', 'Matches paper'],
     (10.0, 1.6, 3.1, 3.4), [(CH / 'sim/S2_table1_drone_vs_front.png', 0.3, 1.2, 9.6, 5.4)]),
    (16, 'Fix: stabilised drone camera', ['Tilt moved patches 2 to 3 m', 'Software gimbal: 0.008°', 'Error 2.6 m → 0.4 m'],
     (8.6, 1.6, 4.4, 3.0), [(CH / 'sim/S3_gimbal_registration_error.png', 0.4, 1.2, 8.1, 5.5)]),
    (17, 'Unseen field test', ['Field never seen in training', '12 / 12 drives passed', '99.8 % less vibration', 'Tree shadow fools map'],
     (8.4, 1.6, 4.6, 3.6), [(REPO / 'results/20261002_paper_completion/e4_fig5/fig5_field_E.png', 2.6, 1.05, 5.6, 6.0)]),
    (18, 'Battery power in the simulator', ['Old power label = controller', 'Added wheel energy sensor', 'Validation test next'],
     (8.4, 1.6, 4.6, 3.0), [(CH / 'sim/S6_power_proxy_vs_throttle.png', 0.4, 1.2, 7.9, 5.5)]),
    (20, 'Grass vs asphalt', ['Grass: 2.2× vibration', 'Grass: +60 % motor energy'],
     (0.6, 5.95, 12.1, 0.9), [(CH / 'real/R1_labels_grass_vs_asphalt.png', 0.3, 1.2, 12.7, 4.6)]),
    (21, 'Surface vs slope', ['Grass: more vibration + energy', 'Uphill: more energy only', 'One site each (first result)'],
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
text_box(S[1], 0.45, 4.12, 12.4, 0.4, ['Fortin et al. 2025, UAV assisted self supervised terrain awareness, arXiv 2409.18253, Fig. 2'], size=11, colour=RGBColor(0x6E, 0x7A, 0x96), align=PP_ALIGN.CENTER)

# 3 method flow chart (simulation images; native arrows and labels in the template's Arial / dark grey)
s = S[2]
title(s, 'How it works (simulation)')
drop(s, 'Picture 5')
bullets(s, ['Labels are free: the robot drives, its IMU measures', 'Obstacles (cyan) from the drone survey are blocked'], 0.6, 6.15, 12.1, 0.9)
FL = US / 'flow'
steps = [('1  Drone image', FL / '1_drone_view_patches.png'), ('2  Cut 1.5 m patches', FL / '2_patches.png'),
         ('3  Label (robot IMU)', FL / '3_labels.png'), ('4  Cost map → safe path', W8 / 'plans/resnet18_s0/drive_plan.png')]
col_w, gap, x0, y_img, h_img = 2.75, 0.45, 0.45, 1.15, 4.3
for k, (label, path_) in enumerate(steps):
    x = x0 + k * (col_w + gap)
    pic(s, path_, x, y_img, col_w, h_img)
    text_box(s, x - 0.2, y_img + h_img + 0.08, col_w + 0.4, 0.5, [label], size=15, bold=True, align=PP_ALIGN.CENTER)
    if k < len(steps) - 1:
        ar = s.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(x + col_w + 0.07), Inches(y_img + h_img / 2 - 0.2), Inches(gap - 0.14), Inches(0.4))
        ar.fill.solid(); ar.fill.fore_color.rgb = DARK; ar.line.fill.background()
pageno(s, 3)

# 8 planners
s = S[7]
title(s, 'Planners: global and local')
drop(s, 'Picture 5')
table(s, [['', 'Global planner', 'Local planner'],
          ['Method', 'Dijkstra on the drone cost map', 'Pure pursuit path follower'],
          ['Input', 'Predicted cost map (0.25 m cells) + obstacle layer', 'Planned waypoints (every 1 m) + robot pose'],
          ['Rule', 'Edge cost = length × (0.1 + predicted Mz)', 'Steer to the path point 3 m ahead'],
          ['Obstacles', 'From drone depth, grown 1.5 m, blocked', 'None (no reactive avoidance yet)'],
          ['When', 'Once, before driving', 'Every control step while driving'],
          ['Code', 'scripts/plan_drive_paths.py', 'scripts/path_follow.py']],
      0.6, 1.3, 12.1, [2.1, 5.0, 5.0], size=14, row_h=0.55)
bullets(s, ['Nav2 not used yet (later, on the real Jackal)', 'Same planner for ResNet18, DINOv2 and DINOv3 maps'], 0.6, 5.4, 12.1, 1.2)
pageno(s, 8)

# 9 model inputs and outputs (supervisor's list, docs/field/PAPER_INPUTS_OUTPUTS.md); status from results/20261004_jackal_s1_s2_labels
s = S[8]
title(s, 'Model inputs and outputs')
drop(s, 'Picture 5')
shape(s, 'Text 2')._element.getparent().remove(shape(s, 'Text 2')._element)
table(s, [['', 'Item', 'How we get it', 'Real Jackal now'],
          ['Input', 'Drone view (UAV, 15 to 20 m)', 'Drone camera straight down', 'Missing (no flight yet)'],
          ['Input', 'Reference path + speed', 'Joystick command, taped lane', 'Done'],
          ['Input', 'Robot (fixed)', 'Jackal J100', 'Done (geometry not measured)'],
          ['Input', 'Sensors (fixed)', 'IMU, LiDAR, D435, GNSS, battery', 'Done'],
          ['Output', 'Time T', 'Pass time stamps', 'Done'],
          ['Output', 'Energy E', 'Battery V × I, motor current', 'Done'],
          ['Output', 'Vibration Mz', 'IMU vertical acceleration', 'Done'],
          ['Output', 'Bumpiness Mω', 'IMU roll / pitch rate', 'Done'],
          ['Output', 'Speed loss dV', 'Command vs true speed', 'Partial (wheels miss slip)'],
          ['Output', 'Area seen A', 'New LiDAR cells', 'Done'],
          ['Output', 'Risk: closest obstacle', 'LiDAR distance', 'Done'],
          ['Output', 'Risk: tip over', 'Roll / pitch + robot geometry', 'Partial (geometry missing)']],
      0.6, 1.2, 12.1, [1.3, 3.4, 3.9, 3.5], size=13, row_h=0.43)
pageno(s, 9)

# 16 model comparison
s = S[15]
title(s, 'Model comparison: ResNet18 vs DINOv2 vs DINOv3')
drop(s, 'Picture 5')
table(s, [['Model', 'Type', 'Error, same site', 'Error, new site', 'Drone better than front', 'Map error', 'Path with obstacles'],
          ['Constant', 'Guess the mean', '0.696', '0.701', '', '0.552', 'Straight 33.5 m'],
          ['ResNet18', 'CNN, fine tuned', '0.237', '0.403', '+26.6 %', '0.253', '40.9 m, no rock'],
          ['DINOv2', 'ViT S/14 frozen + head', '0.360', '0.417', '+23.3 %', '0.195', '42.2 m, no rock'],
          ['DINOv3', 'ViT S/16 frozen + head', '0.356', '0.407', '+22.9 %', '0.219', '42.2 m, no rock']],
      0.4, 1.3, 12.5, [1.4, 2.6, 1.6, 1.6, 1.9, 1.4, 2.0], size=13, row_h=0.55)
bullets(s, ['Same site: ResNet18 lowest error', 'New site: all three about equal', 'Cost map: DINOv2 closest to measured',
            'All three avoid rock and obstacles'], 0.6, 4.3, 7.5, 2.3)
text_box(s, 0.6, 6.55, 12.0, 0.5, ['Error = RMSE of vibration Mz, drone view, gimbal camera (E5), lower is better. Same site = paper 5 fold split, '
                                   'new site = leave one location out. Map error = held out track, mean of 3 seeds.'], size=10,
         colour=RGBColor(0x6E, 0x7A, 0x96))
pageno(s, 16)

# 20 real world (template slide 14 frame)
s = S[19]
title(s, 'Real World Experiment: Grass')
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
pageno(s, 20)

# 23 what is left (summary)
s = S[22]
title(s, 'What is left')
drop(s, 'Picture 5')
bullets(s, ['Paper experiments (sim): 4 of 6 done', 'Outputs on real Jackal: 6 of 8 done, 2 partial', 'Field data: 2 of 6 done (gravel, drone, speeds)',
            'Model on real data: not started', 'Next: session 3, gravel + drone + 3 speeds'], 0.6, 1.4, 7.6, 4.2)
pic(s, IMG / 'ugv_grass_view.jpg', 8.5, 1.5, 4.4, 3.3)
pageno(s, 23)

# 24 what is left (details)
s = S[23]
title(s, 'What is left: details')
drop(s, 'Picture 5')
shape(s, 'Text 2')._element.getparent().remove(shape(s, 'Text 2')._element)
table(s, [['Task', 'Why', 'Status', 'Next step'],
          ['Field session 3', 'No gravel, one speed so far', 'Planned', 'Gravel + 3 speeds (0.5, 0.9, 1.3 m/s)'],
          ['Drone video (real)', 'Model input 1 is missing', 'Not recorded', 'Fly 15 to 20 m, cones every 5 m'],
          ['Speed loss (slip)', 'Wheel odometry cannot see slip', 'Partial', 'Track cones in drone video + GNSS'],
          ['Tip over risk', 'Needs robot geometry', 'Partial', 'Measure track width, CoM height'],
          ['Simulator power test', 'Energy label in simulation', 'Sensor added, not tested', 'About 2 h test, frame rate first'],
          ['Blur question (Fig. 4)', 'Our result is opposite', 'Partial', 'Finish the investigation'],
          ['Model on real data', 'Final goal of the project', 'Not started', 'After session 3 data'],
          ['Back up session 1 bag', '137 GB only on the robot', 'Open', 'Copy to the desktop disk'],
          ['Paper writing', 'Outline exists', 'In progress', 'Add gimbal result (E5)']],
      0.4, 1.2, 12.5, [2.8, 3.4, 2.4, 3.9], size=13, row_h=0.52, bold_first_col=True)
pageno(s, 24)

pageno(S[24], 25)

# ResNet18 layer diagram: filled on the extra template slide (last in the base deck), then moved after
# 'Simulation: feature extraction'; every page number is rewritten for the final order
s = S[25]
title(s, 'ResNet18 in our pipeline, layer by layer')
drop(s, 'Picture 5')
bullets(s, ['Input: one 1.5 m drone patch. Output: one number (Mz or Mω)',
            'DINOv2 / DINOv3: same idea, frozen backbone, head 384→256→64→1'], 0.6, 5.85, 12.1, 1.1)
pic(s, W8 / 'resnet18/resnet18_layers.png', 0.35, 1.1, 12.6, 4.65)
# top view + DINOv3 features of it (before the path slide) and predicted vs measured (after it)
s = S[26]
title(s, 'Top view and features extracted from it')
drop(s, 'Picture 5')
bullets(s, ['Same area as the cost maps (held out track)', 'Cut into 1.5 m patches, DINOv3 per patch',
            'Rock and gravel strips stand out, no labels used', 'Trees and shadows form their own groups'], 9.55, 1.6, 3.6, 4.4)
pic(s, W8 / 'topview/dino_patches/figure.png', 0.35, 1.05, 9.1, 6.0)
s = S[27]
title(s, 'Which model maps best? Predicted vs measured')
drop(s, 'Picture 5')
pm = json.loads((W8 / 'model_check/pred_vs_measured.json').read_text())
ms = pm['measured']; mo = pm['models']
f2 = lambda v: f'{v:.2f}'
table(s, [['Vibration Mz', 'Smooth', 'Gravel', 'Rock', 'Map error', 'Path'],
          ['Measured (IMU)', f2(ms['smooth']), f2(ms['fine_gravel']), f2(ms['coarse_rock']), '', ''],
          *[[nm, f2(mo[k]['smooth']), f2(mo[k]['fine_gravel']), f2(mo[k]['coarse_rock']), f'{mo[k]["map_rmse"]:.3f}',
             f'{mo[k]["planned_path_m"]:.1f} m'] for k, nm in (('resnet18', 'ResNet18'), ('dinov2', 'DINOv2'), ('dinov3', 'DINOv3'))],
          ['Constant', '', '', '', f'{pm["constant_map_rmse"]:.3f}', '33.5 m straight']],
      0.4, 1.2, 7.5, [1.9, 1.0, 1.0, 1.0, 1.2, 1.4], size=13, row_h=0.5)
pic(s, W8 / 'model_check/pred_vs_measured.png', 8.05, 1.15, 5.0, 3.3)
bullets(s, ['Best map: DINOv2 (lowest error, rock 1.23 vs 1.29)', 'ResNet18: good on smooth + gravel, rock too low',
            'All 3: right order, same safe path around rock'], 0.6, 4.45, 12.1, 1.8)
text_box(s, 0.6, 6.45, 12.0, 0.55, ['Measured = median IMU Mz of driven patches per strip. Predicted = mean map value on the strip, 3 seeds. '
                                    'Map error = RMSE vs measured, lower is better (no CI: neighbouring cells are correlated). '
                                    'Map models: 5 m patches, trained on the other track.'], size=10, colour=RGBColor(0x6E, 0x7A, 0x96))
lst = p.slides._sldIdLst
el = lst[25]; lst.remove(el); lst.insert(6, el)          # ResNet18 layers after 'Simulation: feature extraction'
el = lst[26]; lst.remove(el); lst.insert(7, el)          # top view + features before 'Path extraction'
el = lst[27]; lst.remove(el); lst.insert(9, el)          # predicted vs measured after 'Path extraction'
for n, sl in enumerate(p.slides, start=1):
    pageno(sl, n)
p.save(OUT)
print('saved', OUT)
