#!/usr/bin/env python3
"""Research flow chart of the trajectory-outcome model (supervisor's input/output list, decision D-016;
docs/plans/TRAJECTORY_OUTCOME_PLAN_2026-10-01.md). Writes trajectory_model.dot and renders PDF, SVG and PNG with
Graphviz (dot 2.43). Status colours are evidence-based as of 2026-10-06:
  green  = implemented and tested in simulation (vibration models, segmentation/patches, Dijkstra + pure pursuit,
           IMU/LiDAR/pose labels, drive-test evaluation: results/20260930_costmap_drive_test, 20261003_gimbal_experiment)
  dashed = planned (speed/tilt heads, geometric area model, aggregation, multi-objective cost, Nav2)
  orange = blocked / not yet valid (simulated energy failed validation: results/20261003_power_model/validation_results;
           no real drone video yet)
Run: python3 results/20261005_week08_presentation/../20261006_trajectory_model_figure/make_figure.py"""
import subprocess
from pathlib import Path

OUT = Path(__file__).parent
GREEN, PLAN, BLOCK, FIXED = "#dcefe3", "#ffffff", "#fde3c8", "#eef1f6"
NAVY, GOLD, GREY = "#0e1e35", "#b8902a", "#9aa5b8"


def lab(lines, small=()):
    """HTML table label: one row per line (no overlap of sub/superscripts); indices in `small` get a 9 pt font."""
    rows = []
    for i, ln in enumerate(lines):
        txt = f'<FONT POINT-SIZE="9.5" COLOR="#3a4252">{ln}</FONT>' if i in small else ln
        rows.append(f'<TR><TD>{txt}</TD></TR>')
    return '<<TABLE BORDER="0" CELLSPACING="1" CELLPADDING="1">' + "".join(rows) + '</TABLE>>'


def node(name, fill, lines, small=(), dashed=False, extra=""):
    style = "rounded,dashed,filled" if dashed else "rounded,filled"
    return f'  {name} [fillcolor="{fill}", style="{style}", label={lab(lines, small)}{extra}];'


S = lambda s: f"<SUB>{s}</SUB>"
I = lambda s: f"<I>{s}</I>"
B = lambda s: f"<B>{s}</B>"

nodes = {
    # (a) inputs
    "uav": (GREEN, [B("UAV aerial view"), f"{I('I')}{S('UAV')}: nadir RGB + height / obstacle map",
                    "sim: gimballed drone at 20 m · real: not yet recorded"], (2,), False),
    "ref": (PLAN, [B("Reference trajectory"), f"τ{S('ref')} = {{ {I('x')}{S('ref')}({I('t')}), {I('v')}{S('ref')}({I('t')}) }}",
                   "speed and curvature varied (planned captures)"], (2,), True),
    "rob": (FIXED, [B("Robot ℛ (fixed)"), "kinodynamics; one model per platform"], (1,), False),
    "sen": (FIXED, [B("Sensors 𝒮 (fixed)"), "IMU · LiDAR · camera · battery"], (1,), False),
    # (b)
    "seg": (GREEN, [B("(b) Segmentation"),
                    f"τ{S('ref')} → {{ {I('s')}{S(I('k'))} }}{S(I('k') + '=1…' + I('K'))},   Δ{I('s')} = 2.5 m",
                    f"patch {I('P')}{S(I('k'))} = crop({I('I')}{S('UAV')}, {I('s')}{S(I('k'))}),   context "
                    f"{I('c')}{S(I('k'))} = ({I('v')}{S('ref,' + I('k'))}, κ{S(I('k'))})"], (), False),
    # (c)
    "enc": (GREEN, [B(f"Visual encoder  φ({I('P')}{S(I('k'))})"), "ResNet18 (fine-tuned) · DINOv2 / DINOv3 (frozen)"], (), False),
    "hv": (GREEN, [B(f"Learned heads  {I('f')}{S('θ')}(φ, {I('c')}{S(I('k'))})"),
                   f"vibration  {I('M̂')}{S(I('z,k'))},  {I('M̂')}{S('ω,' + I('k'))}"], (), False),
    "hp": (PLAN, [B("Learned heads (planned)"), f"speed ratio {I('r̂')}{S(I('k'))} · max tilt θ̂{S(I('k'))}"], (), True),
    "he": (BLOCK, [B(f"Energy head  {I('ê')}{S(I('k'))} [J/m]"), "sim label failed validation (2026-10-06)",
                   "real: battery V·I measured"], (1, 2), False),
    "geo": (PLAN, [B(f"Geometric model  {I('g')}({I('I')}{S('UAV')}, {I('s')}{S(I('k'))})"),
                   f"LiDAR footprint {I('A')}{S(I('k'))} (ray-cast on height map)",
                   f"obstacle distance {I('d')}{S(I('k'))} · slope α{S(I('k'))}"], (), True),
    # (d)
    "agg": (PLAN, [B("(d) Trajectory aggregation"),
                   f"{I('T̂')} = Σ{S(I('k'))} Δ{I('s')} / ({I('r̂')}{S(I('k'))} {I('v')}{S('ref,' + I('k'))})      "
                   f"{I('Ê')} = {I('P')}{S('idle')} {I('T̂')} + Σ{S(I('k'))} {I('ê')}{S(I('k'))} Δ{I('s')}      "
                   f"{I('Â')} = | ∪{S(I('k'))} {I('A')}{S(I('k'))} |",
                   f"{I('M̂')}{S(I('z'))} = mean{S(I('k'))} {I('M̂')}{S(I('z,k'))}      "
                   f"Δ{I('V̂')} = {I('v')}{S('ref')} (1 − {I('r̂')})      "
                   f"risk:  min{S(I('k'))} {I('d')}{S(I('k'))},   max{S(I('k'))} θ̂{S(I('k'))} / θ{S('tip')}"], (), True),
    # (e)
    "plan": (PLAN, [B("(e) Multi-objective global planner"),
                    f"τ* = argmin{S('τ')}   {I('w')}{S(I('T'))}{I('T̂')} + {I('w')}{S(I('E'))}{I('Ê')} − "
                    f"{I('w')}{S(I('A'))}{I('Â')} + {I('w')}{S(I('M'))}{I('M̂')}{S(I('z'))} + "
                    f"λ{S('1')}·[min {I('d')} &lt; {I('d')}{S('safe')}] + λ{S('2')}·[θ̂ / θ{S('tip')} &gt; ρ]",
                    "weights w chosen by the mission (e.g. energy-saving vs fast exploration)"], (2,), True),
    "now": (GREEN, [B("Implemented special case (w = w_M only)"),
                    f"Dijkstra, 0.25 m grid, edge cost = ℓ·(0.1 + {I('M̂')}{S(I('z'))})",
                    "obstacles from drone depth, inflated 1.5–2.5 m"], (2,), False),
    # (f)
    "exe": (GREEN, [B("(f) Execution: local control"), "sim: pure pursuit, look-ahead 3 m",
                    "real Jackal: Nav2 controller, human-supervised (planned)"], (2,), False),
    # (g)
    "mi": (GREEN, [B("IMU"), f"{I('M')}{S(I('z'))} = ln(1 + band power of {I('a')}{S(I('z'))})",
                   f"{I('M')}{S('ω')} = ‖(ω{S(I('x'))}, ω{S(I('y'))})‖ · tilt"], (), False),
    "ml": (GREEN, [B("LiDAR"), f"{I('d')}{S('min')} · newly seen area {I('A')}"], (), False),
    "mt": (GREEN, [B("Pose / time"), f"{I('T')} · Δ{I('V')} = {I('v')}{S('ref')} − {I('v')}{S('true')}",
                   "real: slip needs drone video / GNSS"], (2,), False),
    "me": (BLOCK, [B("Battery"), f"{I('E')} = ∫ {I('V')}·{I('I')} d{I('t')}", "real: measured · sim: not yet valid"], (2,), False),
    # (h)
    "ev": (GREEN, [B("(h) Evaluation"), "predicted vs measured per drive; cluster bootstrap by drive",
                   "baselines: constant · speed-only · geometry-only · straight path"], (), False),
}

dot = [
    "digraph G {",
    '  graph [rankdir=TB, splines=ortho, nodesep=0.4, ranksep=0.5, fontname="DejaVu Sans", fontsize=13, pad=0.25,'
    ' newrank=true, compound=true, forcelabels=true];',
    f'  node [shape=box, fontname="DejaVu Sans", fontsize=11.5, margin="0.12,0.05", color="{NAVY}", penwidth=1.3];',
    f'  edge [color="{NAVY}", penwidth=1.3, arrowsize=0.75, fontname="DejaVu Sans", fontsize=10];',
]
for n, (fill, lines, small, dashed) in nodes.items():
    dot.append(node(n, fill, lines, small, dashed))


def cluster(name, title, members):
    dot.append(f'  subgraph cluster_{name} {{ label=<{B(title)}>; style="rounded"; color="{GREY}"; '
               f'fontcolor="{NAVY}"; margin=12; ' + " ".join(members) + "; }")


cluster("in", "(a) Inputs", ["uav", "ref", "rob", "sen"])
cluster("pred", "(c) Segment-level prediction", ["enc", "hv", "hp", "he", "geo"])
cluster("meas", "(g) Measured outcomes = self-supervised labels", ["mi", "ml", "mt", "me"])
dot += [
    "  {rank=same; uav; ref; rob; sen;}",
    "  {rank=same; hv; hp; he; geo;}",
    "  {rank=same; plan; now;}",
    "  {rank=same; mi; ml; mt; me;}",
    "  uav -> seg; ref -> seg;",
    "  seg -> enc; seg -> geo;",
    "  enc -> hv; enc -> hp; enc -> he;",
    "  hv -> agg; hp -> agg; he -> agg; geo -> agg;",
    "  agg -> plan; plan -> exe;",
    '  plan -> now [style=dashed, arrowhead=none];',
    "  exe -> mi; exe -> ml; exe -> mt; exe -> me;",
    "  mi -> ev; ml -> ev; mt -> ev; me -> ev;",
    # left-to-right order inside each row (invisible edges)
    "  uav -> ref -> rob -> sen [style=invis];",
    "  hv -> hp -> he -> geo [style=invis];",
    "  mi -> ml -> mt -> me [style=invis];",
    # self-supervised training loop (gold)
    f'  mi -> hv [color="{GOLD}", penwidth=2.2, constraint=false];',
    f'  mt -> hp [color="{GOLD}", penwidth=2.2, constraint=false];',
    f'  me -> he [color="{GOLD}", penwidth=2.2, constraint=false];',
    # legend: one row under the evaluation box
    f'  subgraph cluster_leg {{ label=<{B("Status (2026-10-06)")}>; style="rounded"; color="{GREY}"; fontsize=11; margin=8;',
    f'    l1 [style="rounded,filled", fillcolor="{GREEN}", label="implemented, tested in simulation", fontsize=10];',
    f'    l2 [style="rounded,dashed,filled", fillcolor="{PLAN}", label="planned", fontsize=10];',
    f'    l3 [style="rounded,filled", fillcolor="{BLOCK}", label="blocked / not yet valid", fontsize=10];',
    f'    l4 [style="rounded,filled", fillcolor="{FIXED}", label="fixed per model", fontsize=10];',
    f'    l5 [shape=plaintext, label=<<FONT COLOR="{GOLD}"><B>━━▶</B></FONT>  self-supervised loop: measured outcomes train θ>, fontsize=10];',
    "    {rank=same; l1; l2; l3; l4; l5;}",
    "    l1 -> l2 -> l3 -> l4 -> l5 [style=invis]; }",
    "  ev -> l3 [style=invis];",
    "}",
]
(OUT / "trajectory_model.dot").write_text("\n".join(dot) + "\n")
for fmt, extra in (("pdf", []), ("svg", []), ("png", ["-Gdpi=220"])):
    subprocess.run(["dot", f"-T{fmt}", *extra, str(OUT / "trajectory_model.dot"), "-o", str(OUT / f"trajectory_model.{fmt}")],
                   check=True)
print("wrote", *(OUT / f"trajectory_model.{f}" for f in ("dot", "pdf", "svg", "png")))
