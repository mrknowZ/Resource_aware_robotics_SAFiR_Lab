# Active research scope — resource-aware off-road exploration (2026-10-13)

Decision: [D-017](../status/DECISIONS.md). This document replaces the paper-reproduction scope of 2026-09-14
(D-014/D-015/D-016). The old version is in git at commit `c4a692e0`. It does not authorise robot motion and
does not claim that any milestone below is done.

## Research objective

An exploration system for the Clearpath **Jackal** (j100_0751) that discovers as much off-road area as possible
for the time, battery energy and onboard compute it spends, without taking unsafe terrain risk. It combines a
**UAV aerial prior** (seeing far ahead) with **local LiDAR/camera sensing** (seeing close and deciding safety).

Research questions (from the internship plan, `../archive/pre_dino_alignment_20260914/PROJECT_PLAN.md`):
1. How much does an aerial terrain prior improve exploration efficiency over local-only exploration?
2. How can predicted terrain-dependent energy and compute cost be put into frontier selection?
3. How should exploration degrade when energy or compute runs low (degraded modes, return reserve)?
4. Which aerial representation (ResNet18, DINOv2, DINOv3) gives the most useful prior? This part already has
   evidence (below). JAFAR is deferred.

## How the supervisor's inputs and outputs fit

Flowchart: [`../diagrams/11_supervisor_io_flow.png`](../diagrams/11_supervisor_io_flow.png).

The supervisor's list ([`../field/PAPER_INPUTS_OUTPUTS.md`](../field/PAPER_INPUTS_OUTPUTS.md)) is the
**predictor** inside the explorer. For every candidate frontier f and the reference trajectory τ to reach it:

```
inputs:  UAV aerial view + reference trajectory τ = (x, ẋ)   [robot and sensors fixed: this Jackal]
outputs: time T, energy E, discovered area A, traversability V (IMU, ΔV), risk R (d_min, tip-over)
```

Frontier utility (classical and interpretable, D-001):

```
U(f) = w_A·A(f) − w_T·T(f) − w_E·E(f) − w_V·V(f) − w_C·C(f)
choose f* = argmax U(f), subject to: risk gate R passes (hard, never traded off),
            route is feasible, and the remaining battery covers E(f) + E(return) + reserve
```

C(f) is the compute cost, measured by a resource monitor. Weights are fixed and recorded before each
comparison; they are not tuned on test runs.

## Staged comparison (each stage adds one capability)

| Stage | Explorer | Adds |
|---|---|---|
| B0 | point-to-point navigation to fixed goals | reference |
| B1 | classical frontier exploration (area / distance) | exploration |
| B2 | B1 + local traversability (LiDAR/IMU) | terrain awareness, local |
| B3 | B2 + aerial prior (predicted T, V, R from the UAV view) | long-range prior |
| B4 | B3 + energy and compute terms, return reserve, degraded modes | resource awareness |

Metrics per run: discovered area, area per joule, area per CPU-second, mission time, path length, energy, risk
exposure (minimum clearance, peak tilt), interventions, return-home success, CPU/GPU/RAM/temperature. These match
the experiment rules in `AGENTS.md`.

## What already exists (reused, not redone)

| Component | Evidence | State |
|---|---|---|
| Aerial terrain prior (paper reproduction, ResNet18/DINOv2/DINOv3) | `results/20261002_paper_completion/FINAL_REPORT.md`, `results/20261008_jackal_s3_drone_patches/`, `results/20261011_independent_sites/RESULTS.md` | sim reproduced; on real data the models predict surface type, nothing finer; no robust backbone ranking |
| Trajectory-outcome heads (T, A, d_min, stall) | `results/20261007_time_area_gate/RESULTS.md` | simulation; time and stall gates FAILED, area gate FAILED on quality |
| Battery energy | `results/20261011_energy_audit/README.md` | PARTIAL: relative energy supported, absolute scale not |
| Cost maps, feasibility gate, multi-objective route scoring | `ml/costmap/`, `results/20261012_software_safety_hardening/REPORT.md` | offline software; fails closed; not a physical safety certificate |
| Global/local navigation sequence | [`OFFROAD_NAVIGATION_SEQUENCE_2026-10-12.md`](OFFROAD_NAVIGATION_SEQUENCE_2026-10-12.md) | plan; its steps 1–7 are the navigation part of R2–R5 below |
| Frontier detector, resource monitor, degraded modes | none (checked with `grep -ril frontier ml scripts ros2_ws tools` and a search for `psutil`, 2026-10-13) | **not started** |

## Out of scope

JAFAR, reinforcement learning / CMDP (D-001: the classical planner comes first), Gazebo (D-012, frozen), and any
automatic motion of the physical robot.

## Constraints (unchanged)

- HERCULES is the only simulator. A simulated Husky result is not a Jackal result.
- Desktop: simulation, training and evaluation. Field laptop: RViz and recording. Jackal onboard: stock drivers.
- Energy is called energy only when it comes from verified battery V·I. A proxy keeps its proxy name.
- The real IMU runs at 50 Hz, so vibration labels use 1–20 Hz.
- Every result is reported against a naive baseline. A failed gate is reported as failed.

## Authority

Scope: this file. Work packages: [PROJECT_PLAN.md](PROJECT_PLAN.md). Milestones and gates: [PHASES.md](PHASES.md).
Evidence: `../status/CURRENT_STATUS.md` and `../SAFIR_MASTER_EXECUTION_PLAN.md`. Older dated plans are historical.
