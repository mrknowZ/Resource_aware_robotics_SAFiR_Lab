# Plan — simulator positive control on Rural Australia (does the pipeline learn when a real signal exists?)

**Created:** 2026-09-26 · **Progress:** `docs/plans/SIM_VALIDATION_PROGRESS.md` (updated after every step; the
auto-resume job reads it) · **Scope:** simulation only. This is a pipeline test, **not** a research claim about
DINO vs ResNet18; that needs real data (`docs/outreach/`, the colleague's data, Jackal runs).

## Why
Every Cesium test was null because vibration did not follow visible surface type. On `RuralAustralia_Example_01`
one run (`experiments/20260924_173730_ra01_test03_asphalt_to_gravel_capture`) showed gravel road ≈ 3.8× asphalt
(label-default Welch). If that holds up, this road is a **positive control**: a place where the models *should*
learn. If they learn here but not on Cesium, the pipeline is sound and Cesium was the problem.

## Setup (fixed for all runs)
- UE 5.4, standalone `-game`: `rae sim start --ue 54 --map /Game/RuralAustralia/Maps/RuralAustralia_Example_01`.
  Ray tracing is kept as in the first run, so the images are consistent. If it crashes: `rae sim stop --force`,
  then start again.
- Husky spawns at the origin on the road, at the asphalt/gravel boundary area, facing −48.2°
  (north-west = towards gravel).
- Drive: 22 m, 0.9 m/s, drone auto-stationed at **20 m AGL**, 4 m lead (`rae capture … --agl 20`).
- Surfaces along the road axis `u` (metres from the spawn point along −48.2°): **asphalt u < 8**, **gravel u > 8**
  (±1 m, from the 60 m survey). Analysis uses 1 m margins: asphalt `u ∈ [0.5, 7]`, gravel `u ∈ [9, 21]`.
- Label method: `ml.terrain_costs.labels` Welch default (as the dataset labels). acc-z std reported alongside.

## Stage A — is gravel > asphalt repeatable? (automatic)
| Step | Action | Command |
|---|---|---|
| A0 | launch the simulator; `rae status` shows the vehicles resting | `rae sim start …` |
| A1 | reverse run (gravel → asphalt): turn in place, drive back | `rae husky turn 131.8` → `rae capture --heading 131.8 --distance 22 --agl 20 --tag ra01_A1_reverse` |
| A2 | forward repeat (asphalt → gravel) | `rae husky turn -48.2` → `rae capture --heading -48.2 --distance 22 --agl 20 --tag ra01_A2_forward` |
| A3 | reverse repeat | as A1, tag `ra01_A3_reverse` |
| A4 | forward repeat | as A2, tag `ra01_A4_forward` |
| A5 | analysis of test03 + A1–A4 per surface by `u` | `scripts/ra01_surface_repeatability.py` → `results/20260926_ra01_repeatability/` |

Before each run: the Husky must start within ±2 m of the expected end of the previous run (u ≈ 0 or ≈ 22). If it
drifted or fell, re-place it with `rae husky turn` at its current position. **Never drive off the road.**
A failed gate means the run is repeated once, then skipped with a note.

**Gate A (decides whether to continue):** gravel Mz > asphalt Mz in **every** valid run, in **both** directions,
and the median ratio is ≥ 2×. If not, **STOP**: record the null result and do not train. The surface does not
reliably drive vibration, and training would be meaningless.

## Stage B — more surfaces (automatic, only if Gate A passes)
- B1: 60 m surveys around the road (`rae survey`), then choose straight 15–20 m routes on **red dirt** beside the
  road, with a clearance of 5 m or more from trees and rocks.
- B2: 2 runs on red dirt and 2 on each road surface away from the boundary (tags `ra01_B_*`).
- **Gate B:** a per-surface table with at least 3 surfaces. Report it whatever it shows.

## Stage C — can the models learn it? (automatic, only if Gate A passes)
- C1: dataset from the A and B captures: `rae dataset` (`build_route_dataset.py`, 5 m patches, clearance 5 m,
  height band from each capture) → `datasets/20260926_ra01_positive_control/`. Check the acceptance report and the
  label variance before going on.
- C2: **surface-type oracle** vs constant (does the surface label alone predict Mz?).
- C3: leave-one-run-out: constant, colour ridge, ResNet18, DINOv2, DINOv3 (`rae eval`), then `rae bootstrap` →
  `results/20260926_ra01_positive_control_eval/RESULTS.md`.
- **Reading the result:**
  - If the oracle beats the constant and the models beat the constant: the pipeline learns when a signal exists.
  - If the oracle beats the constant but the models don't: a model or data-size problem.
  - If the oracle doesn't beat the constant: the signal is too weak. Report the null result.

## Rules
- Simulation only. No physical robot. Research Integrity in `AGENTS.md` applies: report null and failed results as
  they are.
- Record every step in the progress file. Log new problems in `docs/knowledge_base/`. After each stage, commit by
  path and push (raw data stays local).
- Output folders: captures → `experiments/`, datasets → `datasets/`, analyses → `results/`.
- Auto-resume: an hourly session job continues from the progress file while its Status is `RUNNING`. It does
  nothing when the Status is `DONE`, `PAUSED` or `WAITING_FOR_USER`, or when a driver/capture is already running.
