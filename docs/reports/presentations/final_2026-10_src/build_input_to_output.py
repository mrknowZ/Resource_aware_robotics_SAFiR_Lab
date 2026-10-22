#!/usr/bin/env python3
"""Visual 'input -> output' deck on the SAFIR template: images, one- or two-word labels, explanation in speaker notes.
Reuses the helpers of build.py (same folder). SIMULATION figures from the repository."""
from pathlib import Path

_src = (Path(__file__).resolve().parent / "build.py").read_text().split("# ========== 1. Title ==========")[0]
exec(_src)
OUT = D / "input_to_output.pptx"
F = D / "fig"
RUN = R / "experiments/20261019_155148_explore_B4_lidarmap_test"
STEPS = ["UAV", "Segmentation", "Height", "Path", "Robot", "Model", "Planner", "Drive", "Learn"]


def chip(s, x, y, w, label, fill=GREEN, size=18, h=0.55):
    b = box(s, x, y, w, h, fill=fill, name="Chip " + label, radius=0.25)
    tf = b.text_frame; tf.margin_left = tf.margin_right = Inches(0.05); tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
    r = p.add_run(); r.text = label; r.font.size = Pt(size); r.font.bold = True; r.font.color.rgb = WHITE
    return b


def arrow(s, x, y, w=0.6, h=0.45):
    a = box(s, x, y, w, h, fill=MUTED, shape=MSO_SHAPE.RIGHT_ARROW, name="Arrow")
    return a


def vslide(k, title, notes):
    s = content("Input → Output", f"Step {k} / 9 · {STEPS[k - 1]}", title)
    for ph in s.placeholders:
        if ph.placeholder_format.idx == 0:
            for r in ph.text_frame.paragraphs[0].runs: r.font.size = Pt(30)
    s.notes_slide.notes_text_frame.text = notes
    return s


# 1. Title
s = prs.slides.add_slide(L["Title Slide"])
for ph in list(s.placeholders): ph._element.getparent().remove(ph._element)
s.shapes.add_picture(str(FULL), 0, 0, SW, SH).name = "Title illustration"
text(s, 0.5, 2.3, 6.8, 1.0, "Input → Output", size=44, bold=True, color=WHITE, name="Title")
text(s, 0.5, 3.4, 6.5, 0.6, "UAV image → model → planner → robot", size=20, color=RGBColor(0xCF, 0xE8, 0xD1), name="Subtitle")
text(s, 0.5, 6.6, 6.5, 0.4, "Ali Sher Haidari · SAFIR · Simulation", size=13, color=WHITE, name="Presenter")
s.notes_slide.notes_text_frame.text = "How the project works, from the UAV image to the robot's next move."

# 2. Overview strip
s = content("Input → Output", "Overview", "The pipeline")
for ph in s.placeholders:
    if ph.placeholder_format.idx == 0:
        for r in ph.text_frame.paragraphs[0].runs: r.font.size = Pt(30)
thumbs = [(R / "experiments/20261014_lake_survey/C/top_scene.png", "UAV"), (R / "results/20261014_sim_readings/lake/surface_map_preview.png", "Maps"),
          (F / "v_path.jpg", "Path"), (F / "v_bars.jpg", "Model"), (F / "v_planner_zoom.png", "Planner"),
          (F / "v_3d.jpg", "Drive"), (R / "results/20261016_online_learning/learning.png", "Learn")]
for k, (img, lab) in enumerate(thumbs):
    x = 0.4 + k * 1.82
    box(s, x, 2.3, 1.55, 1.55, fill=GREY_T, name=f"Thumb bg {k}")
    picture(s, img, x + 0.05, 2.35, 1.45, 1.45, name=f"Thumb {lab}")
    chip(s, x, 4.05, 1.55, lab, fill=GREEN if k % 2 == 0 else GREEN_D, size=15, h=0.5)
    if k < 6:
        arrow(s, x + 1.57, 2.85, 0.23, 0.4)
box(s, 0.4, 5.0, 12.5, 0.08, fill=GREEN, shape=MSO_SHAPE.RECTANGLE, name="Loop line")
chip(s, 5.9, 5.35, 1.6, "Repeat", fill=DARK, size=15, h=0.5)
s.notes_slide.notes_text_frame.text = ("UAV photo + depth -> surface, height and slope maps. For each candidate path x at speed x-dot, "
                                       "the model predicts time, energy, vibration, new area and risk. The planner filters by safety and "
                                       "battery, then picks the highest score. The robot drives it, measures, learns, and repeats.")

# 3. UAV
s = vslide(1, "UAV image", "The drone flies to 3 points at 80 m and saves a colour photo and a depth image of each "
           "(experiments/20261014_lake_survey/). This is the input before the mission.")
picture(s, R / "results/20261019_lake_survey_overview/lake_survey_W_C_E.jpg", 0.46, 1.95, 12.4, 4.4, name="Survey")
for k, lab in enumerate(["West", "Centre", "East"]):
    chip(s, 1.6 + k * 4.15, 6.45, 1.9, lab, fill=GREEN if k != 1 else GREEN_D, size=15, h=0.45)
chip(s, 10.9, 1.4, 1.9, "80 m", fill=DARK, size=16, h=0.45)

# 4. Segmentation
s = vslide(2, "Segmentation", "The photo goes through segmentation: each 0.25 m cell gets a class. Water: blue clearly stronger than red. "
           "Sand: bright and reddish. Grass: everything else. Trees: anything standing up out of the ground in the depth image.")
picture(s, R / "experiments/20261014_lake_survey/C/top_scene.png", 0.46, 1.95, 3.9, 4.6, name="Photo")
chip(s, 1.4, 6.5, 2.0, "Photo", size=15, h=0.45)
arrow(s, 4.5, 3.95, 0.7, 0.55)
picture(s, R / "results/20261014_sim_readings/lake/surface_map_preview.png", 5.35, 1.95, 7.5, 3.6, name="Classes")
for k, (lab, col) in enumerate([("Water", RGBColor(0x29, 0x59, 0xDB)), ("Sand", RGBColor(0xC8, 0xA0, 0x6E)),
                                ("Grass", RGBColor(0x5E, 0x9E, 0x55)), ("Tree", RGBColor(0x5A, 0x3D, 0x28))]):
    chip(s, 5.6 + k * 1.85, 5.8, 1.65, lab, fill=col, size=15, h=0.5)

# 5. Height and slope
s = vslide(3, "Height · Slope", "The depth image becomes ground height, with trees filtered out, and from that slope over 2 m. "
           "Result: one map file (results/20261015_explorer/world.npz): every cell has class, height and slope. "
           "The UAV image enters the system as maps, not raw pixels. Checked: 4.4-7.9 cm against the robot's real height.")
picture(s, F / "v_height.png", 0.46, 1.95, 10.6, 2.3, name="Height")
chip(s, 11.25, 2.85, 1.6, "Height", size=15, h=0.5)
picture(s, F / "v_slope.png", 0.46, 4.45, 10.6, 2.3, name="Slope")
chip(s, 11.25, 5.35, 1.6, "Slope", fill=GREEN_D, size=15, h=0.5)

# 6. Reference trajectory
s = vslide(4, "Reference trajectory", "x: the shortest drivable route from the robot to a frontier goal (Dijkstra on drivable cells). "
           "x-dot: the planned speed, 0.7 m/s. The path is cut into 2.5 m segments; for each segment the model reads surface and "
           "slope under it from the drone map. The patches are the drone image under each segment.")
picture(s, F / "v_path.jpg", 0.46, 1.95, 4.9, 4.9, name="Path on photo")
chip(s, 5.6, 2.1, 1.3, "x", size=20, h=0.55)
chip(s, 7.05, 2.1, 2.0, "ẋ 0.7 m/s", fill=GREEN_D, size=17, h=0.55)
chip(s, 9.2, 2.1, 1.7, "2.5 m", fill=DARK, size=17, h=0.55)
picture(s, F / "v_segments.jpg", 5.6, 2.95, 7.25, 3.9, name="Segments")

# 7. Robot state
s = vslide(5, "Robot state", "Live inputs: position and heading, the energy used so far, and the LiDAR map: the ground actually seen. "
           "The LiDAR map is a Nav2-style grid that grows while the robot drives.")
picture(s, F / "v_3d.jpg", 0.46, 1.95, 6.6, 4.5, name="3D LiDAR")
chip(s, 2.8, 6.5, 1.9, "LiDAR", size=15, h=0.45)
picture(s, F / "v_husky.jpg", 7.3, 1.95, 2.7, 1.55, name="Husky")
picture(s, F / "v_drone.jpg", 10.15, 1.95, 2.7, 1.55, name="Drone")
picture(s, R / "results/20261019_live_map/map_growth.png", 7.3, 3.7, 5.55, 2.6, name="Map growth")
chip(s, 9.2, 6.5, 1.9, "Map", fill=GREEN_D, size=15, h=0.45)

# 8. Model
s = vslide(6, "Model", "For one reference trajectory (x, x-dot) the model predicts: time = length / speed; energy = battery model per "
           "segment from speed, slope and the surface's rolling resistance; vibration = the surface's typical vibration x length; "
           "new area = cells visible from the goal not yet seen by the LiDAR; risk = steepest slope, closest water and obstacle. "
           "With learning on, time and energy are multiplied by the learned factors.")
for k, lab in enumerate(["Surface", "Slope", "Speed"]):
    chip(s, 0.46, 2.2 + k * 0.85, 1.9, lab, fill=GREEN_D, size=16, h=0.55)
arrow(s, 2.5, 3.0, 0.6, 0.5)
mb = box(s, 3.25, 2.45, 2.0, 1.6, fill=DARK, name="Model box")
p = mb.text_frame.paragraphs[0]; p.alignment = PP_ALIGN.CENTER; mb.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
r = p.add_run(); r.text = "Model f"; r.font.size = Pt(22); r.font.bold = True; r.font.color.rgb = WHITE
arrow(s, 5.4, 3.0, 0.6, 0.5)
for k, lab in enumerate(["Time", "Energy", "Vibration", "Area", "Risk"]):
    chip(s, 6.15 + (k % 3) * 2.25, 2.2 + (k // 3) * 0.85, 2.05, lab, fill=GREEN if lab != "Risk" else RED, size=16, h=0.55)
picture(s, F / "v_bars.jpg", 0.46, 4.7, 8.2, 2.25, name="Per segment")
chip(s, 9.0, 5.55, 2.8, "per 2.5 m", fill=MUTED, size=15, h=0.5)

# 9. Planner
s = vslide(7, "Planner", "For every candidate: (1) risk gate: reject if slope > 15 deg, within 2 m of water or 1 m of an obstacle; "
           "(2) battery: reject if go + return home + 10 % reserve exceeds the energy left; (3) score U = A/100 - 0.3 T/60 - "
           "0.5 E/10kJ - 0.2 V/0.2. Output: the chosen path (solid yellow). If nothing passes, the robot goes home.")
picture(s, F / "v_planner_zoom.png", 0.46, 1.95, 6.4, 4.95, name="Candidates")
for k, (lab, col) in enumerate([("Safety", RED), ("Battery", AMBER), ("Score", GREEN_D)]):
    chip(s, 7.2, 2.1 + k * 0.85, 2.3, f"{k + 1}  {lab}", fill=col, size=17, h=0.6)
picture(s, F / "v_gates.jpg", 7.2, 4.75, 5.65, 1.45, name="Gates")
chip(s, 9.8, 2.1, 2.9, "dashed = candidate", fill=MUTED, size=13, h=0.5)
chip(s, 9.8, 2.95, 2.9, "yellow = chosen", fill=RGBColor(0xC9, 0xA2, 0x00), size=13, h=0.5)

# 10. Drive
s = vslide(8, "Drive · Measure", "The Husky drives the chosen path. Measured: real time, energy (battery model on the real motion), "
           "vibration from the IMU, and the new area really seen by the LiDAR. Test mission: 131 -> 2257 m2 in 5 legs, home, no water.")
picture(s, R / "results/20261019_live_map/mission_lidarmap_test.png", 0.46, 1.95, 12.4, 4.6, name="Mission")
chip(s, 3.0, 6.55, 2.6, "131 → 2257 m²", size=15, h=0.45)
chip(s, 8.5, 6.55, 3.4, "predicted vs measured", fill=GREEN_D, size=15, h=0.45)

# 11. Learn
s = vslide(9, "Learn", "Predicted is compared with measured after each leg; time and energy factors per surface are updated. "
           "Energy prediction error: 13.5 % -> 5.7 % (legs 5+). Never learned: safety gate, weights, reserve.")
picture(s, R / "results/20261016_online_learning/learning.png", 0.46, 1.95, 8.6, 4.4, name="Learning")
stat(s, 9.4, 2.4, 3.5, "13.5 → 5.7 %", "energy error", nsize=34, lsize=16)
chip(s, 9.4, 4.4, 2.6, "Repeat", fill=DARK, size=17, h=0.55)

# 12. Summary loop
s = content("Input → Output", "Summary", "One loop")
for ph in s.placeholders:
    if ph.placeholder_format.idx == 0:
        for r in ph.text_frame.paragraphs[0].runs: r.font.size = Pt(30)
loop = ["UAV", "Maps", "Path x, ẋ", "Model", "Safety", "Battery", "Score", "Drive", "Learn"]
import math as _m
cx, cy, rad = 6.66, 4.4, 2.2
for k, lab in enumerate(loop):
    a = -_m.pi / 2 + 2 * _m.pi * k / len(loop)
    x = cx + rad * 1.55 * _m.cos(a) - 0.9; y = cy + rad * _m.sin(a) - 0.27
    col = RED if lab == "Safety" else AMBER if lab == "Battery" else (GREEN if k % 2 == 0 else GREEN_D)
    chip(s, x, y, 1.8, lab, fill=col, size=15, h=0.55)
c = box(s, cx - 0.9, cy - 0.45, 1.8, 0.9, fill=DARK, shape=MSO_SHAPE.OVAL, name="Centre")
p = c.text_frame.paragraphs[0]; p.alignment = PP_ALIGN.CENTER; c.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
r = p.add_run(); r.text = "↻"; r.font.size = Pt(30); r.font.bold = True; r.font.color.rgb = WHITE
s.notes_slide.notes_text_frame.text = ("In one line: UAV photo + depth -> maps; for each path x at speed x-dot the model predicts time, energy, "
                                       "vibration, new area and risk; the planner filters by safety and battery, picks the best score; the "
                                       "robot drives, measures, learns, and repeats.")

prs.save(OUT)
print("saved", OUT, len(prs.slides), "slides")
