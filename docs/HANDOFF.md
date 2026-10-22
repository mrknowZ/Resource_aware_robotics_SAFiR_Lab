# HANDOFF — 2026-10-21

## Verified / evidence (simulation unless marked)
- **I/O contract fixed by the user (D-018):** 4 inputs (UAV aerial view; robot fixed; sensors fixed; trajectory
  reference x, ẋ) and 5 outputs (time; energy use + remaining battery; discovered area; traversability: IMU, Δv;
  risk: LiDAR d_min, gyro tip-over). Canonical: `docs/field/PAPER_INPUTS_OUTPUTS.md`, with status and gaps per item.
- **Height map next to the UAV image** (commit `7b963b9d`): energy (modelled) 86 J vs 141 J speed-only, lane-out;
  Mz passes; area, Δv, d_min and tip-over show no signal from a 4 m patch. `results/20261020_predictor_dem/RESULTS.md`.
- **Height map from the photo alone** (Depth Anything V2 Large, revision `7581137e`, GPU): height r 0.86, 2 m slope
  r 0.09, predictor energy no better than speed. `results/20261020_photo_heightmap/RESULTS.md`.
- **Tests:** `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 ~/ros2_env/bin/python3 -m pytest ml/exploration/tests ml/energy` → 34
  passed. The explorer input sheet and the `rae predictor` panel were re-rendered and checked by eye.
- **Code-only copy published** to `github.com/SAFiRLab/AURA` (commits `5fd2090b`, `6f099bc2`, `04a16a71`; no data,
  slides, images or AI files).

## Changed — NOT committed (the user said "do not commit anything")
- **Docs:** README, AGENTS.md, `docs/README.md`, CODEBASE_MAP, STRUCTURE, PROJECT_BRIEF(ING) banners,
  `docs/field/{PAPER_INPUTS_OUTPUTS,README,INPUTS_OUTPUTS_LAYER_BY_LAYER}.md`,
  `docs/plans/{RESEARCH_SCOPE,PROJECT_PLAN,PHASES,README}.md`, `docs/status/{CURRENT_STATUS,DECISIONS}.md` (D-018),
  SAFIR_MASTER_EXECUTION_PLAN, flowchart `docs/diagrams/11_supervisor_io_flow.{mmd,png,svg}` and its README,
  `ml/README.md`, `ml/exploration/README.md`, `docs/USER_GUIDE.md`, knowledge base (`tooling.md`, `evaluation.md`,
  `MISTAKES_AND_LESSONS.md`).
- **Code:**
  - `ml/exploration/explorer.py`: unused compute weight `C` removed; scores are unchanged.
  - `ml/exploration/input_sheet.py` and `scripts/explore_live.py`: outputs 1–5 and the remaining battery.
  - New viewer `scripts/predictor_input_rviz.py`, `config/rviz/predictor_inputs.rviz`, and `rae predictor` in
    `tools/rae`.
- **Results:** new folder `results/20261020_photo_heightmap/`.
- **Before this session:** the `.svg` flowchart had local edits. A copy is in the session scratchpad, and the
  committed version is `eb85a7bf`.

## Running / open
- RViz (`config/rviz/predictor_inputs.rviz`) and the predictor viewer (read-only, offline; log
  `log/predictor_viewer_20261021.log`) are still running. No simulator, recording or scheduled job was started.
- Other AI sessions (Claude, Codex) were running at the same time and edited README.md once; the result was merged.
  Check for parallel agents before editing documents.

## Blockers / gaps (from D-018)
- Area is predicted at the goal waypoint but measured along the path.
- Δv is not predicted.
- d_min and tip-over use map proxies.
- Degraded modes, B2, R6 ablation and R7 Jackal validation remain open.
- Energy is modelled; its absolute scale is not validated.

## Next gate
The user reviews the corrected documents and decides on committing. Then: predict discovered area along the whole
candidate path, and compare predicted with LiDAR-measured area per leg.
