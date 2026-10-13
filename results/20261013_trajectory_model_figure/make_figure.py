#!/usr/bin/env python3
"""Flow chart of the trajectory-outcome model (professor's input/output list, D-016), short bold labels only.
Same layout as results/20261006_trajectory_model_figure (Graphviz), status updated to 2026-10-13 from
docs/field/INPUTS_OUTPUTS_LAYER_BY_LAYER.md:
  green  = done (simulation and/or real data)       amber = partly done
  dashed = planned / label only, no predictor        blue  = fixed per model
Writes trajectory_model.{dot,pdf,svg,png}. Run: python3 results/20261013_trajectory_model_figure/make_figure.py
"""
import subprocess
from pathlib import Path

OUT = Path(__file__).parent
DONE, PART, PLAN, FIXED = "#dcefe3", "#fcebcb", "#ffffff", "#e6ecf6"
NAVY, GOLD, GREY = "#0e1e35", "#b8902a", "#9aa5b8"

# name: (fill, bold text lines, dashed)
nodes = {
    "uav": (DONE, ["UAV aerial image"], False),
    "ref": (PART, ["Reference path + speed"], False),
    "rob": (FIXED, ["Robot: Jackal"], False),
    "sen": (FIXED, ["Sensors"], False),
    "seg": (DONE, ["(b) 1.5 m patches along the path"], False),
    "enc": (DONE, ["Visual encoder", "ResNet18 · DINOv2 · DINOv3"], False),
    "hv": (DONE, ["Vibration Mz", "Bumpiness Mω"], False),
    "he": (PART, ["Energy"], False),
    "hp": (PLAN, ["Speed loss ΔV", "Tilt / slope"], True),
    "geo": (PLAN, ["LiDAR geometry", "Area · obstacle distance"], True),
    "agg": (PART, ["(d) Sum along the path", "Time · energy · traversability · risk · area"], False),
    "plan": (DONE, ["(e) Multi-objective planner", "Pareto + mission weights → one path"], False),
    "exe": (PART, ["(f) Drive the path", "Sim: pure pursuit ✓ · Real: Nav2 (planned)"], False),
    "mi": (DONE, ["IMU", "Mz · Mω · tilt"], False),
    "ml": (DONE, ["LiDAR", "Obstacle distance · area"], False),
    "mt": (PART, ["Pose / time", "Time ✓ · speed loss (planned)"], False),
    "me": (DONE, ["Battery + motors", "Energy"], False),
    "ev": (DONE, ["(h) Evaluation", "Predicted vs measured"], False),
}


def node(name, fill, lines, dashed):
    style = "rounded,dashed,filled" if dashed else "rounded,filled"
    rows = "".join(f"<TR><TD><B>{t}</B></TD></TR>" for t in lines)
    return f'  {name} [fillcolor="{fill}", style="{style}", label=<<TABLE BORDER="0" CELLSPACING="1" CELLPADDING="1">{rows}</TABLE>>];'


dot = [
    "digraph G {",
    '  graph [rankdir=TB, splines=ortho, nodesep=0.45, ranksep=0.5, fontname="DejaVu Sans", fontsize=14, pad=0.25,'
    ' newrank=true, compound=true];',
    f'  node [shape=box, fontname="DejaVu Sans", fontsize=13, margin="0.16,0.07", color="{NAVY}", penwidth=1.4];',
    f'  edge [color="{NAVY}", penwidth=1.4, arrowsize=0.8];',
]
dot += [node(n, *v) for n, v in nodes.items()]


def cluster(name, title, members):
    dot.append(f'  subgraph cluster_{name} {{ label=<<B>{title}</B>>; style="rounded"; color="{GREY}"; '
               f'fontcolor="{NAVY}"; margin=12; ' + " ".join(members) + "; }")


cluster("in", "(a) Inputs", ["uav", "ref", "rob", "sen"])
cluster("pred", "(c) Prediction per patch (from the UAV image)", ["enc", "hv", "he", "hp", "geo"])
cluster("meas", "(g) Measured by the robot = training labels", ["mi", "ml", "mt", "me"])
dot += [
    "  {rank=same; uav; ref; rob; sen;}",
    "  {rank=same; hv; he; hp; geo;}",
    "  {rank=same; mi; ml; mt; me;}",
    "  uav -> seg; ref -> seg;",
    "  seg -> enc; seg -> geo;",
    "  enc -> hv; enc -> he; enc -> hp;",
    "  hv -> agg; he -> agg; hp -> agg; geo -> agg;",
    "  agg -> plan; plan -> exe;",
    "  exe -> mi; exe -> ml; exe -> mt; exe -> me;",
    "  mi -> ev; ml -> ev; mt -> ev; me -> ev;",
    "  sen -> mi [style=invis];",
    "  uav -> ref -> rob -> sen [style=invis];",
    "  hv -> he -> hp -> geo [style=invis];",
    "  mi -> ml -> mt -> me [style=invis];",
    f'  mi -> hv [color="{GOLD}", penwidth=2.4, constraint=false];',
    f'  me -> he [color="{GOLD}", penwidth=2.4, constraint=false];',
    f'  mt -> hp [color="{GOLD}", penwidth=2.4, constraint=false, style=dashed];',
    f'  subgraph cluster_leg {{ label=<<B>Status 13 Oct 2026</B>>; style="rounded"; color="{GREY}"; fontsize=12; margin=8;',
    f'    l1 [style="rounded,filled", fillcolor="{DONE}", label=<<B>Done</B>>, fontsize=12];',
    f'    l2 [style="rounded,filled", fillcolor="{PART}", label=<<B>Partly done</B>>, fontsize=12];',
    f'    l3 [style="rounded,dashed,filled", fillcolor="{PLAN}", label=<<B>Planned</B>>, fontsize=12];',
    f'    l4 [style="rounded,filled", fillcolor="{FIXED}", label=<<B>Fixed</B>>, fontsize=12];',
    f'    l5 [shape=plaintext, label=<<FONT COLOR="{GOLD}"><B>━━▶  Robot measurements train the model</B></FONT>>, fontsize=12];',
    "    {rank=same; l1; l2; l3; l4; l5;}",
    "    l1 -> l2 -> l3 -> l4 -> l5 [style=invis]; }",
    "  ev -> l3 [style=invis];",
    "}",
]
(OUT / "trajectory_model.dot").write_text("\n".join(dot) + "\n")
for fmt, extra in (("pdf", []), ("svg", []), ("png", ["-Gdpi=220"])):
    subprocess.run(["dot", f"-T{fmt}", *extra, str(OUT / "trajectory_model.dot"), "-o", str(OUT / f"trajectory_model.{fmt}")], check=True)
print("wrote", OUT)
