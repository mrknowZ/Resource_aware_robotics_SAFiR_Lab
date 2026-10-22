# Active research scope — Resource-Aware Off-Road Robotic Exploration Using Aerial Traversability Priors

(D-017, 2026-10-13; title and input/output contract D-018, 2026-10-21)

Decision: [D-017](../status/DECISIONS.md). This document replaces the paper-reproduction scope of 2026-09-14
(D-014/D-015/D-016). The old version is in git at commit `c4a692e0`. It does not authorise robot motion and
does not claim that any milestone below is done.

## Research objective

An exploration system for the Clearpath **Jackal** (j100_0751) that discovers as much off-road area as possible
for the time and battery energy it spends, without taking unsafe terrain risk. Compute is measured per run. It combines a
**UAV aerial prior** (seeing far ahead) with **local LiDAR/camera sensing** (seeing close and deciding safety).

Research questions (from the internship plan, `../archive/pre_dino_alignment_20260914/PROJECT_PLAN.md`):
1. How much does an aerial terrain prior improve exploration efficiency over local-only exploration?
2. How can predicted terrain-dependent energy and compute cost be put into frontier selection?
3. How should exploration degrade when energy or compute runs low (degraded modes, return reserve)?
4. Which aerial representation (ResNet18, DINOv2, DINOv3) gives the most useful prior? This part already has
   evidence (below). JAFAR is deferred.

## Inputs and outputs (D-018: exactly these)

Flowchart: [`../diagrams/11_supervisor_io_flow.png`](../diagrams/11_supervisor_io_flow.png). Definitions and
measurement: [`../field/PAPER_INPUTS_OUTPUTS.md`](../field/PAPER_INPUTS_OUTPUTS.md).

The model f is the **predictor** inside the explorer. For every candidate frontier f and the reference trajectory
τ to reach it:

```
inputs:  1 UAV aerial view   2 robot type (kinodynamics), fixed   3 sensor configuration, fixed
         4 trajectory reference τ = (x, ẋ)
outputs: 1 time T   2 energy use E and remaining battery   3 discovered area A
         4 traversability Trav (IMU vibration, Δv = v_ref − v_real)
         5 risk R (closest obstacle d_min from the LiDAR, tip-over from the gyro)
```

Frontier utility (classical and interpretable, D-001):

```
U(f) = w_A·A(f) − w_T·T(f) − w_E·E(f) − w_V·Trav(f)
choose f* = argmax U(f), subject to: risk R passes the hard gate (never traded off),
            route is feasible, and the remaining battery covers E(f) + E(return) + reserve
```

Weights are fixed and recorded before each comparison; they are not tuned on test runs. Compute (CPU/GPU/RAM) is
logged per run by the resource monitor. It is a run metric, not a predictor output, and not a term of U(f) (D-018).

## Staged comparison (each stage adds one capability)

| Stage | Explorer | Adds |
|---|---|---|
| B0 | point-to-point navigation to fixed goals | reference |
| B1 | classical frontier exploration (area / distance) | exploration |
| B2 | B1 + local traversability (LiDAR/IMU) | terrain awareness, local |
| B3 | B2 + aerial prior (predicted outputs from the UAV view) | long-range prior |
| B4 | B3 + energy use and remaining battery, return reserve, degraded modes | resource awareness |

Metrics per run: the five outputs summed over the mission (mission time, energy used and remaining battery,
discovered area, traversability, risk exposure as minimum d_min and peak gyro/tilt), plus area per joule, path
length, interventions, return-home success, and the run-level CPU/GPU/RAM/temperature log required by the
experiment rules in `AGENTS.md`.

## What exists (state 2026-10-21; simulation unless marked)

| Component | Evidence | State |
|---|---|---|
| Aerial terrain prior (paper reproduction, ResNet18/DINOv2/DINOv3) | `results/20261002_paper_completion/FINAL_REPORT.md`, `results/20261008_jackal_s3_drone_patches/`, `results/20261011_independent_sites/RESULTS.md` | sim reproduced; REAL Jackal data: surface type only; no robust backbone ranking |
| Per-segment predictor (the 5 outputs from UAV view + x, ẋ) | `results/20261015_predictor/`, `results/20261020_predictor_dem/`, `results/20261020_photo_heightmap/` | time from speed; energy (modelled) and vibration from height map + speed; area, Δv, d_min, tip-over: no signal from a 4 m patch |
| Battery energy and remaining battery | `results/20261011_energy_audit/README.md`, `scripts/sim_battery.py` | modelled in sim; PARTIAL audit: relative energy supported, absolute scale not |
| Map and discovered area | `ml/exploration/live_map.py`, `results/20261019_live_map/` | LiDAR map while driving equals the LiDAR area label (16/16) |
| Explorer B1/B3/B4, online correction | `ml/exploration/`, `results/20261015_explorer/`, `results/20261016_online_learning/` | runs offline and in sim; B4 kept the return reserve 16/16 |
| Resource monitor | `scripts/monitoring/resource_logger.py` | logs CPU/GPU/RAM/temperature; tests pass |
| Cost maps, feasibility gate | `ml/costmap/`, `results/20261012_software_safety_hardening/REPORT.md` | offline software; fails closed; not a physical safety certificate |
| Not done | — | area predicted along the path, Δv prediction, LiDAR/gyro-based risk prediction, degraded modes, B2, full B0–B4 ablation, Jackal validation |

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
