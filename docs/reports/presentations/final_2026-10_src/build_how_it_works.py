#!/usr/bin/env python3
"""'How the system works' deck on the SAFIR template: what / why / how / who for every part, plus the numeric tables.
Reuses the helpers of build.py (same folder). Every number comes from a file in the repository (evidence line per slide)."""
from pathlib import Path

_src = (Path(__file__).resolve().parent / "build.py").read_text().split("# ========== 1. Title ==========")[0]
exec(_src)                                                    # helpers, template, palette, BAND/FULL images
OUT = D / "how_it_works.pptx"
RUN = R / "experiments/20261019_155148_explore_B4_lidarmap_test"
LABELS[:] = ["Idea", "Inputs", "Decision", "Results", "Next"]


def wwh(s, y, what, why, how, w=6.1, x=0.46, size=13):
    """Three stacked what / why / how rows."""
    for k, (lab, body) in enumerate([("WHAT", what), ("WHY", why), ("HOW", how)]):
        yy = y + k * 1.62
        box(s, x, yy, w, 1.5, fill=TINT if k != 1 else GREY_T, name=f"{lab} card")
        badge(s, x + 0.15, yy + 0.15, 0.85, lab, GREEN_D if k != 1 else DARK, size=10)
        if isinstance(body, list):
            bullets(s, x + 1.05, yy + 0.08, w - 1.15, 1.4, body, size=size, space=2, name=f"{lab} body")
        else:
            text(s, x + 1.15, yy + 0.12, w - 1.3, 1.3, body, size=size, name=f"{lab} body")


# ========== 1. Title ==========
s = prs.slides.add_slide(L["Title Slide"])
for ph in list(s.placeholders): ph._element.getparent().remove(ph._element)
s.shapes.add_picture(str(FULL), 0, 0, SW, SH).name = "Title illustration"
box(s, 0.35, 0.3, 4.75, 0.82, fill=WHITE, name="Logo card", radius=0.15)
for sh in prs.slide_layouts[0].shapes:
    if sh.shape_type == 13 and sh.name in ("Picture 3", "Picture 6"):
        fn = FIG / f"logo_{sh.name[-1]}.{sh.image.ext}"; fn.write_bytes(sh.image.blob)
        picture(s, fn, 0.5 if sh.name == "Picture 3" else 2.85, 0.4, 2.1, 0.62, name="Logo")
text(s, 0.5, 1.75, 6.8, 1.5, "How the resource-aware explorer works", size=32, bold=True, color=WHITE, name="Title")
text(s, 0.5, 3.35, 6.3, 0.9, "From a drone photo to the robot's next move: what each part does, why, how, and the numbers",
     size=16, color=RGBColor(0xCF, 0xE8, 0xD1), name="Subtitle")
text(s, 0.5, 5.15, 6.0, 1.1, [[("Ali Sher Haidari", {"bold": True, "size": 18, "color": WHITE})],
                              [("SAFIR · Université de Sherbrooke  ·  October 2026", {"size": 13, "color": WHITE})],
                              [("Simulation results unless marked real; energy is modelled", {"size": 12, "color": RGBColor(0xCF, 0xE8, 0xD1)})]],
     name="Presenter")
text(s, 0.5, 7.05, 6, 0.3, "Illustration (AI-generated), not a result", size=9, color=RGBColor(0xB0, 0xB5, 0xB8), name="Image note")

# ========== 2. Outline ==========
s = prs.slides.add_slide(L["Plan"])
for ph in s.placeholders: ph.text_frame.text = LABELS[ph.placeholder_format.idx - 10]
s.shapes.add_picture(str(BAND), Inches(-0.02), Inches(-0.28), Inches(13.36), Inches(4.04)).name = "Outline photo"
text(s, 0.5, 0.8, 6.5, 0.8, "Outline", size=36, bold=True, color=WHITE, name="Outline title")
text(s, 0.5, 1.65, 6.2, 1.6, "The idea and who does what, the inputs the robot uses, how it decides, "
     "the measured results, and what comes next", size=16, color=WHITE, name="Outline subtitle")

# ========== Section 1: Idea ==========
divider(1, "Idea", "What the system is for, and which part does which job")

s = content("1 · Idea", "What and why", "Explore the most ground for the time and battery spent, without unsafe risk",
            "docs/plans/RESEARCH_SCOPE.md · decision D-017")
for k, (h, b, col) in enumerate([("Goal", "Discover as much off-road area as possible", GREEN),
                                 ("Limits", "Mission time, battery energy, onboard compute", GREEN_D),
                                 ("Never", "Water, steep slopes, obstacles: a hard safety gate", RED)]):
    x = 0.46 + k * 4.18
    box(s, x, 1.95, 3.98, 1.45, fill=TINT if k < 2 else RGBColor(0xFB, 0xEC, 0xEA), name=f"Goal card {k}")
    text(s, x + 0.2, 2.05, 3.6, 0.45, h, size=18, bold=True, color=col, name=f"Goal head {k}")
    text(s, x + 0.2, 2.55, 3.6, 0.8, b, size=14, name=f"Goal body {k}")
card(s, 0.46, 3.65, 6.1, 3.2, "Why a drone and a robot together", ["The robot's sensors see about 15 m",
     "The drone sees the whole area before the robot moves", "Far: drone map plans ahead. Close: LiDAR measures and decides"], size=14, name="Why both")
card(s, 6.76, 3.65, 6.1, 3.2, "Why count resources", ["A robot that explores until the battery is empty does not come back",
     "Faster paths cost less idle energy; slopes and sand cost more", "Every choice trades new area against time and energy"], size=14, name="Why resources")

s = content("1 · Idea", "Who does what", "Six parts, each with one job",
            "ml/exploration/ (explorer, planner, online, live_map) · ml/energy/ · scripts/explore_live.py")
table(s, 0.46, 1.95, 12.4, [["Who", "What it does", "Why it is needed", "Where in the code"],
      ["Drone (UAV)", "Photographs the area from 80 m before the mission", "Sees far: terrain, water, slopes", "experiments/20261014_lake_survey/"],
      ["Map builder", "Turns the photo into surface, elevation and slope maps", "Gives cost and danger per 0.25 m cell", "build_surface_map.py, build_world.py"],
      ["Robot (Husky in simulation)", "Drives; measures IMU, LiDAR, pose", "Ground truth close to the robot", "HERCULES simulator"],
      ["LiDAR map", "Grid of what the robot has really seen", "Discovered area and frontiers", "ml/exploration/live_map.py"],
      ["Explorer (B4)", "Predicts each path, checks safety and battery, picks one", "Decides where to go next", "ml/exploration/explorer.py"],
      ["Learner", "Compares predicted with measured after each leg", "Better predictions every leg", "ml/exploration/online.py"],
      ["Person", "Sets the mission and weights; approves real-robot motion", "Safety on the real Jackal", "—"]],
      colw=[2.1, 3.9, 3.2, 3.2], size=12, rowh=0.6, name="Who table")

s = content("1 · Idea", "How: one loop", "How the system works: one loop per leg",
            "scripts/explore_live.py (main loop) · results/20261015_explorer/ · results/20261019_live_map/")
loop = [("Drone survey", "photo + depth"), ("Maps", "surface, height, slope"), ("Frontiers", "edges of seen ground"),
        ("Predict", "time, energy, vibration, area"), ("Check", "safety gate + battery"), ("Choose", "best score U"),
        ("Drive", "one leg"), ("Measure", "LiDAR map, time, energy"), ("Learn", "correct predictions")]
for k, (h, b) in enumerate(loop):
    row, col = divmod(k, 5)
    x = 0.46 + col * 2.5; y = 2.0 + row * 2.2
    ch = box(s, x, y, 2.4, 0.8, fill=GREEN if k % 2 == 0 else GREEN_D, shape=MSO_SHAPE.CHEVRON if col else MSO_SHAPE.PENTAGON, name=f"Loop {k}")
    p = ch.text_frame.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
    r = p.add_run(); r.text = f"{k + 1}. {h}"; r.font.size = Pt(13); r.font.bold = True; r.font.color.rgb = WHITE
    text(s, x + 0.1, y + 0.9, 2.25, 0.8, b, size=13, name=f"Loop body {k}")
text(s, 10.5, 4.2, 2.4, 1.0, [[("↺ back to 3", {"bold": True, "color": GREEN_D, "size": 18})],
                              [("until no safe goal is left or the battery says go home", {"size": 12, "color": MUTED})]], name="Loop back")
text(s, 0.46, 6.35, 12.4, 0.5, "Steps 1–2 happen once, before the mission. Steps 3–9 repeat for every leg.", size=14, color=MUTED, name="Loop note")

# ========== Section 2: Inputs ==========
divider(2, "Inputs", "What the robot knows before and while it drives")

s = content("2 · Inputs", "Drone survey", "The drone photographs the area before the robot moves",
            "experiments/20261014_lake_survey/{W,C,E}/ (top_scene.png, top_depth.npy, top_meta.json)")
wwh(s, 1.95, "Photos from 80 m at 3 points (west, centre, east), each with a depth image",
    "The robot sees ~15 m; the drone shows ~160 m per photo before the first move",
    ["Drone flies to each point, camera straight down", "Colour photo + depth image + drone position saved"], w=5.4)
picture(s, R / "results/20261019_lake_survey_overview/lake_survey_W_C_E.jpg", 6.1, 1.95, 6.75, 4.85, name="Survey")

s = content("2 · Inputs", "Segmentation", "Segmentation: every cell becomes water, sand, grass or tree",
            "results/20261014_sim_readings/lake/build_surface_map.py · surface_map_preview.png")
wwh(s, 1.95, "A class for every 0.25 m cell of the survey",
    "Surface sets energy cost (sand costs more) and danger (water)",
    ["Water: blue clearly stronger than red", "Sand: bright and reddish; else grass", "1.5 m majority filter; trees from depth"], w=5.4)
picture(s, R / "results/20261014_sim_readings/lake/surface_map_preview.png", 6.1, 1.95, 6.75, 2.6, name="Surface map")
table(s, 6.1, 4.75, 6.75, [["Class", "Colour in map", "Used for"], ["Water", "blue", "Never drive (2 m margin)"],
      ["Sand", "tan", "Higher rolling resistance"], ["Grass", "green", "Normal driving"], ["Tree", "brown", "Obstacle (1 m margin)"]],
      colw=[1.4, 1.8, 3.55], size=12, rowh=0.4, name="Classes")

s = content("2 · Inputs", "Elevation and slope", "Elevation and slope from the drone's depth image",
            "results/20261015_explorer/build_world.py, world_validation.json")
wwh(s, 1.95, "Ground height per cell and slope over 2 m", "Slopes cost energy and can tip the robot over",
    ["Depth → height; trees removed with a 15 m ground filter", "Checked against the robot's real height on 8 lanes"], w=5.4)
picture(s, FIG / "elev_slope.png", 6.1, 1.9, 6.75, 3.45, name="Elevation")
table(s, 6.1, 5.5, 6.75, [["Check: map height vs robot height", "Error (RMSE)"], ["8 driven lanes", "4.4 – 7.9 cm"]],
      colw=[4.5, 2.25], size=13, rowh=0.45, name="Elev check")

s = content("2 · Inputs", "Robot sensors and the LiDAR map", "The robot builds its own map while it drives",
            "ml/exploration/live_map.py · results/20261019_live_map/replay.json, map_growth.png")
wwh(s, 1.95, "A grid like a Nav2 map: unknown / seen ground / obstacle, from the LiDAR",
    "Counts the area really discovered; finds the frontiers", ["Each scan placed with the robot's pose", "Cell seen if a return lands within 15 m"], w=5.4)
picture(s, R / "results/20261019_live_map/map_growth.png", 6.1, 1.95, 6.75, 2.0, name="Map growth")
table(s, 6.1, 4.15, 6.75, [["Sensor", "Rate", "Used for"], ["LiDAR, 16 channels", "10 Hz", "Map, area, obstacles"],
      ["IMU", "~60 Hz", "Vibration, tilt"], ["Pose", "every tick", "Track, speed, placing scans"]],
      colw=[2.4, 1.4, 2.95], size=12, rowh=0.4, name="Sensors")
text(s, 6.1, 5.9, 6.75, 0.9, [[("Check: ", {"bold": True, "color": GREEN_D}),
     ("same cells as the LiDAR area label on 16 / 16 recorded drives.", {})]], size=14, name="Map check")

s = content("2 · Inputs", "Battery model", "A battery model: the simulator has none",
            "ml/energy/drive_power.py, battery.py · results/20261014_sim_readings/lake/RESULTS.md")
card(s, 0.46, 1.95, 6.1, 2.55, "How power is computed", [[("P = v·(m g Crr cosθ + m g sinθ + m a) + μ m g L/4·|ω|", {"bold": True, "size": 13})],
     [("rolling + climbing + accelerating + skid-steer turning", {"size": 13})], [("Battery = 60 W idle + P / 0.5 (real Husky A200: 50 kg, 0.512 m)", {"size": 13})]], name="Formula")
card(s, 0.46, 4.65, 6.1, 2.2, "Why", ["The explorer must know if it can reach a goal and come back",
     "Check: 87–166 W at 0.9 m/s; real Husky ≈ 160 W average"], size=13, name="Battery why")
table(s, 6.76, 1.95, 6.1, [["Surface", "Rolling Crr", "Energy at 0.7 m/s (J/m)", "Power (W)"], ["Grass", "0.075", "169", "126"],
      ["Sand", "0.12", "198", "148"], ["Asphalt", "0.015", "—", "—"]], colw=[1.3, 1.3, 2.2, 1.3], size=13, rowh=0.5, name="Energy table")
text(s, 6.76, 4.1, 6.1, 1.0, "Energy and power are modelled from the real driven motion, never measured.", size=13, color=MUTED, name="Modelled note")

# ========== Section 3: Decision ==========
divider(3, "Decision", "How the explorer chooses where to go next")

s = content("3 · Decision", "Frontiers and candidate paths", "Frontiers: every edge of the seen ground is a candidate",
            "ml/exploration/frontier.py, planner.py · RViz: rae explore rviz")
wwh(s, 1.95, "Clusters of seen, drivable cells next to unknown cells; each cluster's centre is a goal",
    "New area can only be found beyond the frontier", ["Shortest drivable path to every goal (Dijkstra)", "Shown in RViz: dashed = candidate, yellow = chosen"], w=5.4)
picture(s, D / "fig/crop_rviz_slope_obstacles_path.jpg", 6.1, 1.95, 6.75, 4.9, name="Frontiers RViz")

s = content("3 · Decision", "Predicting each path", "Each candidate path gets predicted outputs, segment by segment",
            "ml/exploration/planner.py (path_outcomes) · experiments/20261019_155148_explore_B4_lidarmap_test/inputs_dec01.png")
table(s, 0.46, 1.95, 5.6, [["Output", "How it is predicted"], ["Time T", "length / planned speed"],
      ["Energy E", "battery model with each segment's slope and surface"], ["Vibration V", "per-surface value × length"],
      ["New area A", "cells visible from the goal, not yet seen"], ["Risk", "steepest slope, closest water / obstacle"]],
      colw=[1.5, 4.1], size=13, rowh=0.62, name="Predict table")
picture(s, RUN / "inputs_dec01.png", 6.3, 1.95, 6.55, 4.9, name="Input sheet")

s = content("3 · Decision", "Safety, battery and score", "Safety first, then the battery, then the best score",
            "ml/exploration/explorer.py (DEFAULT_W, SCALE) · results/20261015_explorer/PROTOCOL.md (weights fixed before testing)")
for k, (h, b, col) in enumerate([("1 · Safety gate", "Reject if slope > 15°, < 2 m from water or < 1 m from an obstacle. Never traded off.", RED),
                                 ("2 · Battery check", "Reject if go + return home + 10 % reserve > energy left", AMBER),
                                 ("3 · Score U", "Highest U wins", GREEN_D)]):
    y = 1.95 + k * 1.05
    box(s, 0.46, y, 5.6, 0.92, fill=GREY_T, name=f"Gate {k}")
    text(s, 0.6, y + 0.06, 5.3, 0.4, h, size=15, bold=True, color=col, name=f"Gate head {k}")
    text(s, 0.6, y + 0.45, 5.3, 0.5, b, size=12, name=f"Gate body {k}")
text(s, 0.46, 5.2, 5.6, 0.5, "U = A/100 − 0.3·T/60 − 0.5·E/10 kJ − 0.2·V/0.2", size=15, bold=True, color=GREEN_D, name="U formula")
text(s, 0.46, 5.75, 5.6, 1.1, "+ = what we want more of; − = costs. Each term is divided by a typical size so the weights compare.",
     size=12, color=MUTED, name="U note")
table(s, 6.3, 1.95, 6.55, [["Term", "Weight", "Typical size", "Why this weight"], ["New area A", "+1.0", "100 m²", "the goal"],
      ["Energy E", "−0.5", "10 kJ", "the battery ends the mission"], ["Time T", "−0.3", "60 s", "matters, less than energy"],
      ["Vibration V", "−0.2", "0.2", "wear and comfort"], ["Compute C", "0.05", "1 s", "defined, not used yet"]],
      colw=[1.4, 0.95, 1.3, 2.9], size=12, rowh=0.55, name="Weights")
text(s, 6.3, 5.4, 6.55, 1.4, "100 m² of new area is worth the same as 33 kJ or 3.3 minutes. The weights are design choices, "
     "fixed before testing; a sensitivity sweep is planned.", size=12, color=MUTED, name="Weights note")

s = content("3 · Decision", "Learning from each leg", "After every leg the robot corrects its own predictions",
            "ml/exploration/online.py · results/20261016_online_learning/")
wwh(s, 1.95, "Per surface: a time factor and an energy factor = measured / predicted",
    "The planner's model is simplified (constant speed, no turning cost)",
    ["Small regression over all legs so far, pulled towards 1.0", "Never learned: safety gate, weights, reserve"], w=6.1)
table(s, 6.76, 1.95, 6.1, [["Legs 5 and later", "Learning off", "Learning on"], ["Energy prediction error", "13.5 %", ("5.7 %", GREEN_D)],
      ["Time prediction error", "2.7 %", ("2.3 %", GREEN_D)], ["Missions home safely", "3 / 3", "3 / 3"]],
      colw=[2.6, 1.75, 1.75], size=13, rowh=0.55, name="Learning table")
picture(s, R / "results/20261016_online_learning/learning.png", 6.76, 4.3, 6.1, 2.55, name="Learning chart")

# ========== Section 4: Results ==========
divider(4, "Results", "The numbers: simulation readings, explorer comparison, learning, area, ΔV")

s = content("4 · Results", "Table E · 48 drives, 362 windows", "What the simulated Husky measured on Lake_Showcase",
            "results/20261014_sim_readings/lake/RESULTS.md (cruise windows of 2.5 m, gate-passing drives)")
table(s, 0.46, 1.95, 12.4, [["Surface", "Target speed (m/s)", "Real speed", "ΔV = target − real", "Vibration Mz", "Bumpiness Mω", "Energy (J/m, modelled)", "Power (W, modelled)"],
      ["Grass", "0.50", "0.53", "−0.027", "0.012", "0.066", "180", "97"], ["Grass", "0.70", "0.70", "−0.005", "0.018", "0.082", "169", "126"],
      ["Grass", "0.85", "0.86", "−0.006", "0.016", "0.085", "154", "141"], ["Sand", "0.50", "0.51", "−0.011", "0.021", "0.083", "233", "123"],
      ["Sand", "0.70", "0.71", "−0.006", "0.026", "0.093", "198", "148"], ["Sand", "0.85", "0.86", "−0.007", "0.020", "0.097", "181", "167"]],
      colw=[1.2, 1.6, 1.25, 1.75, 1.45, 1.5, 1.9, 1.75], size=13, rowh=0.5, name="Table E")
bullets(s, 0.46, 5.65, 12.4, 1.2, ["Sand vibrates more and costs more energy per metre than grass at every speed",
        "Faster costs less energy per metre: the 60 W idle power runs for less time"], size=14, space=4, name="E bullets")

s = content("4 · Results", "Predictor test, preregistered", "Does the drone image predict a path's costs better than speed alone?",
            "results/20261015_predictor/PROTOCOL.md, RESULTS.md (leave-one-lane-out and leave-one-area-out)")
table(s, 0.46, 1.95, 7.6, [["Output", "Best predictor", "Finding"], ["Time", "Speed", "image adds nothing"],
      ["Vibration Mz", "Image + speed", ("5–8 % lower error", GREEN_D)], ["Bumpiness, tilt", "Constant", "nothing beats it"],
      ["Obstacle distance, new area", "Constant", "nothing beats it"], ["Speed loss ΔV", "Constant", "speed is held (noise 0.05 m/s)"],
      ["Energy", "Image (slope)", ("reads slope from shading, r = 0.74", AMBER)]], colw=[2.4, 1.8, 3.4], size=13, rowh=0.55, name="Predictor")
card(s, 8.3, 1.95, 4.55, 4.9, "How it was tested", ["4 m drone patch per 2.5 m segment", "Frozen DINOv2 / ResNet18 features on the GPU + speed",
     "Baselines: constant, speed only, true surface", "Tested on lanes and areas never seen", "Rules committed before fitting"], size=13, name="Predictor how")

s = content("4 · Results", "Table A · 48 offline missions", "Explorer comparison: each step adds one ability",
            "results/20261015_explorer/PROTOCOL.md, fig_paths_L8_60kJ.png · 8 starts × 2 energy allowances × 3 explorers")
table(s, 0.46, 1.95, 6.2, [["Explorer", "Gets home", "Into water", "Area per kJ"], ["B1: geometry only", "4 / 16", ("11 / 16", RED), "68 m²"],
      ["B3: + aerial safety gate", "4 / 16", ("0 / 16", GREEN_D), "71 m²"], ["B4: + time/energy score, return reserve", ("16 / 16", GREEN_D), ("0 / 16", GREEN_D), ("84 m²", GREEN_D)]],
      colw=[2.9, 1.1, 1.1, 1.1], size=13, rowh=0.62, name="Table A")
bullets(s, 0.46, 4.6, 6.2, 2.3, ["The drone map keeps the robot out of the lake (B1 → B3)", "The resource terms bring it home (B3 → B4)",
        "B4: 13 % more area per kJ, about 4 % less total area"], size=14, space=5, name="A bullets")
picture(s, R / "results/20261015_explorer/fig_paths_L8_60kJ.png", 6.9, 1.9, 5.95, 5.0, name="Paths")

s = content("4 · Results", "Table C · 84 drives", "Discovered area: drone-map estimate against the real LiDAR",
            "results/20261018_lidar_area_check/README.md, summary.json, by_distance.json")
table(s, 0.46, 1.95, 6.0, [["Median per drive", "Value"], ["LiDAR-measured area", "926 m²"], ["Drone-map estimate (15 m ray cast)", ("1329 m² (1.46×)", RED)],
      ["LiDAR cells inside the estimate", "100 %"], ["Estimate cells the LiDAR saw", "69 %"]], colw=[4.0, 2.0], size=13, rowh=0.55, name="Table C")
table(s, 6.76, 1.95, 6.1, [["Distance from track", "LiDAR coverage of the estimate"], ["0–3 m", "100 %"], ["5 m", "91 %"], ["8 m", "75 %"],
      ["10 m", "61 %"], ["14 m", "27 %"]], colw=[2.6, 3.5], size=13, rowh=0.5, name="By distance")
text(s, 0.46, 5.0, 6.0, 1.8, [[("Why it matters: ", {"bold": True, "color": GREEN_D}),
     ("the estimate over-counts far ground. That is why the explorer now uses the LiDAR map (next slide).", {})]], size=14, name="C note")

s = content("4 · Results", "Table D · LiDAR-map mission", "The explorer with its own LiDAR map: 131 → 2257 m² in 5 legs",
            "experiments/20261019_155148_explore_B4_lidarmap_test/ (legs.csv, summary.json) · results/20261019_live_map/")
table(s, 0.46, 1.95, 5.6, [["Leg", "New area predicted", "Measured (LiDAR)", "Time error", "Energy error"],
      ["1", "445 m²", "523 m²", "+10 %", "+15 %"], ["2", "387 m²", "533 m²", "−3 %", "+28 %"], ["3", "308 m²", "344 m²", "0 %", "+25 %"],
      ["4", "280 m²", "299 m²", "+1 %", "+3 %"], ["5", "263 m²", "359 m²", "+1 %", "+17 %"]],
      colw=[0.6, 1.35, 1.35, 1.15, 1.15], size=12, rowh=0.5, name="Table D")
bullets(s, 0.46, 5.1, 5.6, 1.8, ["Home (1.0 m from start), 17.7 of 40 kJ, no water", "LiDAR gains more than predicted: it also maps along the path",
        "Learning off; one mission: a working check, not a comparison"], size=13, space=3, name="D bullets")
picture(s, R / "results/20261019_live_map/mission_lidarmap_test.png", 6.3, 1.95, 6.55, 4.9, name="Mission map")

s = content("4 · Results", "Speed loss ΔV", "ΔV: measured exactly in simulation, but about zero with a speed controller",
            "results/20261014_sim_readings/lake/RESULTS.md · results/20261015_predictor/RESULTS.md · docs/knowledge_base/simulator.md (2026-10-02, 2026-10-14)")
wwh(s, 1.95, "ΔV = target speed − real speed, per 2.5 m (true speed from the simulator)",
    ["Controller holds speed: ΔV −0.03 to −0.005 m/s (≈ 1 %)", "Simulated Husky: 500 kg, no rolling resistance"],
    ["Fixed throttle: terrain changes the speed (1.33 vs 0.86 m/s on different slopes)", "Or: controller effort and stalls"], w=6.1, size=12)
table(s, 6.76, 1.95, 6.1, [["Way to use ΔV", "What it measures", "Status"], ["Speed controller (now)", "≈ 0: no terrain information", ("in use", MUTED)],
      ["Fixed throttle", "Slope resistance (sim has no surface effect)", ("ready, not run", AMBER)],
      ["Controller effort + stalls", "Difficulty, stall risk", ("planned", AMBER)],
      ["Real Jackal", "Slip and resistance; needs drone / GPS ground speed", ("not yet", RED)]],
      colw=[2.0, 2.8, 1.3], size=12, rowh=0.62, name="DV table")
text(s, 6.76, 5.2, 6.1, 1.6, [[("To say: ", {"bold": True, "color": GREEN_D}),
     ("“We measure ΔV exactly, but our controller holds the speed so it is about zero. With a fixed throttle it becomes "
      "a terrain signal; we can run that test.”", {})]], size=13, name="DV say")

s = content("4 · Results", "Simulation and the real Jackal", "What holds in simulation and on the real Jackal",
            "Week-10 deck (docs/reports/presentations/Ali_sher_Week_10.pptx) · results/20261004_jackal_s1_s2_labels/")
table(s, 0.46, 1.95, 12.4, [["", "Simulation (Husky)", "Real Jackal"], ["Drone vs robot camera", "drone +19 to +27 % (gimballed camera)", "−1 % (no reliable difference)"],
      ["Safer paths from drone maps", "−87 to −95 % vibration; 12 / 12 drives", "−17 % bumpiness (offline route choice)"],
      ["Energy (Mp)", "modelled only", "per path 3–9 % error"], ["Grass vs asphalt", "—", "vibration 2.2×, motor energy +60 %"],
      ["Exploration", "B4: 16 / 16 home, 0 water", "not run yet"]], colw=[3.0, 4.7, 4.7], size=13, rowh=0.62, name="Sim vs real")
text(s, 0.46, 6.0, 12.4, 0.8, "Real data: 3 field sessions, one speed (0.54 m/s), 887 paired drone / robot-camera patches.", size=13, color=MUTED, name="Real note")

# ========== Section 5: Next ==========
divider(5, "Next", "What comes next")
s = content("5 · Next", "Next steps", "Next steps", "docs/plans/PROJECT_PLAN.md")
nxt = [("1", "Compare: drone-map estimate vs LiDAR map", "Same starts, area really covered, energy, safety"),
       ("2", "ΔV test with a fixed throttle", "8 Lake lanes, uphill and downhill"),
       ("3", "Weight sensitivity sweep", "Does B4 still win with other weights?"),
       ("4", "Compute in the score + degraded modes", "Low battery or high load changes the plan"),
       ("5", "Real Jackal session", "Drone video at 2–3 speeds; then supervised exploration")]
for k, (n, h, b) in enumerate(nxt):
    y = 1.95 + k * 0.98
    box(s, 0.46, y, 12.4, 0.85, fill=TINT if k % 2 == 0 else GREY_T, name=f"Next {n}")
    c = box(s, 0.6, y + 0.17, 0.5, 0.5, fill=GREEN_D, shape=MSO_SHAPE.OVAL, name=f"Next dot {n}")
    p = c.text_frame.paragraphs[0]; p.alignment = PP_ALIGN.CENTER; c.text_frame.margin_left = c.text_frame.margin_right = 0
    r = p.add_run(); r.text = n; r.font.size = Pt(15); r.font.bold = True; r.font.color.rgb = WHITE
    text(s, 1.3, y + 0.17, 5.4, 0.5, h, size=16, bold=True, name=f"Next head {n}")
    text(s, 6.8, y + 0.19, 5.9, 0.5, b, size=14, name=f"Next body {n}")

s = prs.slides.add_slide(L["Title Slide"])
for ph in list(s.placeholders): ph._element.getparent().remove(ph._element)
s.shapes.add_picture(str(FULL), 0, 0, SW, SH).name = "Closing illustration"
text(s, 0.5, 2.2, 7.2, 1.0, "Merci pour votre attention", size=32, bold=True, color=WHITE, name="Thanks")
text(s, 0.5, 3.3, 6.3, 0.6, "Thank you — questions?", size=22, color=RGBColor(0xCF, 0xE8, 0xD1), name="Thanks EN")

prs.save(OUT)
print("saved", OUT, len(prs.slides), "slides")
