# Plan — the explorer learns from every run (online model update), 2026-10-15

**Status:** proposed, waiting for the user's go. **Domain:** SIMULATION (simulated Husky, Lake_Showcase). RL stays
deferred (D-001); this is self-supervised online fitting of the explorer's own prediction model.

## Goal
After every driven leg, compare what the model predicted with what was measured, and update the model's estimates.
The next decision then uses the corrected numbers. Show that prediction error shrinks over the run, while the safety
gate stays fixed.

## What is learned (explainable, a few numbers)
| Estimate | Starts at | Learned from each leg | Used for |
|---|---|---|---|
| Time factor per surface, k_T[s] = measured T / predicted T | 1.0 | leg duration from the pose log | time and energy (idle runs longer) |
| Energy factor per surface, k_E[s] = measured E / predicted E | 1.0 | battery model applied to the **real** driven motion (speed, acceleration, turns, slope) | energy, return reserve |
| Vibration per surface, Mz[s] | Lake table (grass 0.0176, sand 0.0258) | measured Mz per 2.5 m from the leg's IMU (`trajectory_outcomes.py`) | vibration term |

- **Update rule:** a Bayesian mean for each surface, with a prior worth 3 legs. Each leg's evidence is split across
  surfaces by the share of its length on each surface.
  `k ← (n0·k0 + Σ wᵢ·rᵢ) / (n0 + Σ wᵢ)`, where rᵢ is the measured/predicted ratio and wᵢ the share of the leg.
- The **learned state** is saved to `models/online_explorer/<run>/state.json` after every leg, so the next run starts
  from it. A run can start fresh or from saved state.
- **Fixed, never learned:** the risk gate (slope ≤ 15°, clearance), the score weights and the reserve (10 %).
- **Honest limit:** the measured energy is itself the battery **model** applied to the real motion, so learning
  corrects the planner's simplifications (constant speed, no acceleration or turning cost, grid path). It does not
  correct the battery model.

## Subtasks (checklist)
- [x] L1 `ml/exploration/online.py`: per-surface estimates with the Bayesian update, save/load, and a summary. Unit
  tests on synthetic legs (explicitly synthetic): converges to the true factor; the prior holds with no data.
- [x] L2 Per-leg measurements in `explore_live.py`: measured T, E (battery model on the real poses) and Mz per surface
  (`trajectory_outcomes.py` on the leg capture), next to the prediction with and without the learned factors.
- [x] L3 `--learn` (update after every leg and use the factors in the next decision) and `--state` (start from a saved
  state). Without `--learn` the model stays fixed.
- [x] L4 Visuals:
  - RViz info text shows the current factors.
  - The input sheet gets a "learned so far" box (k_T, k_E, Mz per surface, with the number of legs).
  - A per-run chart `learning.png`: prediction error per leg, learning on vs off.
- [x] L5 Protocol, frozen before running (`results/<date>_online_learning/PROTOCOL.md`):
  - 3 starts (east, centre, west) × B4 × 40 kJ.
  - Each start run twice: **learning OFF** and **learning ON** (fresh prior), the same start and allowance.
  - Metrics: absolute % error of T and E per leg, by leg number; mean over legs 1–2 vs legs 5+.
  - Return within allowance; how much reserve was left at home (predicted vs actual).
  - Success: ON error over legs 5+ is lower than OFF over legs 5+ on T and E, and no loss of safety (0 water, returns
    home).
- [x] L6 Run the 6 missions in HERCULES (about 1.5 h). The user confirms the Husky is positioned before the first.
- [x] L7 Results: `RESULTS.md` and a chart, error vs leg number for ON vs OFF. Knowledge base entry, worklog,
  commit; add to the results page.

## Record keeping for the presentation (user request 2026-10-15)
Every mission leaves a complete, presentable record in its run folder `experiments/<stamp>_explore_<policy>/`:

| Record | How | Size budget |
|---|---|---|
| **Screen video** of RViz + simulator | `scripts/record_screen.py`: grabs the screen (PIL, works now) at 1 frame/s, JPEG, into `media/frames/`; at the end an MP4 if `ffmpeg` exists | ≈ 200 MB per 12-min mission; disk has 38 GB free |
| **Screenshot at every decision** | the same recorder, triggered by the explorer: `media/decision_KK.jpg` | small |
| **Input sheet** per decision | already saved (`inputs_decKK.png`) | small |
| **Drone-camera video** per leg | from the leg capture's drone frames → `media/drone_legKK.mp4` (or a contact sheet without ffmpeg) | small |
| **Run record card** `RUN_RECORD.md` | written automatically. Fields follow the AGENTS experiment rules: date, git commit, simulator, map, planner, parameters, path length, mission time, area, energy, CPU, GPU, RAM, temperature, success, notes, plus predicted vs measured per leg and the learned factors | small |
| **Charts** | `learning.png` (error vs leg), and the mission's final RViz picture | small |
| **Presentation index** | `results/<date>_online_learning/media/INDEX.md` lists the best clips and images per point of the talk; the weekly record is updated | — |

**Decision needed from the user:** install ffmpeg (`sudo apt install ffmpeg`) for MP4 videos. Without it, the
frames are kept and turned into videos later.

### Subtasks
- [x] R1 `scripts/record_screen.py` (start/stop, 1 fps, chosen monitor or full screen, JPEG) and an `explore_live.py`
  hook that records the mission and takes a screenshot at every decision.
- [x] R2 Video assembly (MP4 via ffmpeg when installed) for the screen and the drone camera.
- [x] R3 Auto `RUN_RECORD.md` per mission, with the resource logger running during the mission (CPU/GPU/RAM/temp).
- [ ] R4 Media index for the presentation, and the weekly record updated after each step.

## Timeline
R1–R3 and L1–L5 on 16 Oct; L6–L7 and R4 on 17 Oct. Phase E (report, slides, handoff) stays on 18–23 Oct.

## Output folders
- learned state: `models/online_explorer/`
- missions: `experiments/<stamp>_explore_B4/`
- results: `results/<date>_online_learning/`

## Progress log
- 2026-10-15:
  - R1 recorder (`scripts/record_screen.py`, 1 fps PIL grab; MP4 via ffmpeg, which the user installed).
  - L1 `ml/exploration/online.py`: per-surface ridge towards 1.0, 4 synthetic tests.
  - L2/L3/R2/R3 in `explore_live.py`:
    - per-leg measurement via `trajectory_outcomes.py` and the battery model;
    - `--learn` / `--state`; stuck legs flagged and not learned from;
    - decision screenshots, screen video, drone video per leg, resource log, `RUN_RECORD.md`;
    - "returned" = within 3 m of home.
  - Live test `experiments/20261015_172929_explore_B4_ontest/`: energy error +19 → +11 → +3 % over 3 legs, home leg
    5.13 kJ predicted vs 5.12 measured.
  - Bugs found and fixed: `trajectory_outcomes` refuses an existing `--out` folder (failed run kept as
    `..._ontest_FAILED_outcomes_dir`); the return check needed an exact cell.
  - Earlier demo: leg 14 got STUCK where the map said drivable.
- 2026-10-15 evening:
  - L5 protocol frozen (3802581e).
  - L6: 6 missions. West ON was re-run after a placement fix: the drone must be raised to 20 m first.
  - L7: success. Energy error on legs 5+ 13.5 → 5.7 %; time 2.7 → 2.3 %; all returned home, 0 water.
    `results/20261016_online_learning/RESULTS.md`.
