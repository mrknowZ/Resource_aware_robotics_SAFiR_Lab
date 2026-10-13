# docs/paper — paper planning for the Fortin et al. reproduction

## Purpose
This folder holds planning documents for a paper about our reproduction of Fortin et al.,
"UAV-Assisted Self-Supervised Terrain Awareness for Off-Road Navigation" (arXiv 2409.18253).
The folder includes simulation (HERCULES / Cosys-AirSim) and later real Jackal methodology audits.
Each source must identify its domain; simulation is not field evidence.
The documents here do not produce results. They point to results that already exist under `results/`.
Every claim must name the file it comes from. The research-integrity rules in `AGENTS.md` apply.
Never upgrade a null, failed or invalid result. Never fill a TODO from memory.

## Contents

| File | What it does | Status |
|---|---|---|
| `README.md` | This file: what the folder is for. | Current |
| `METHODOLOGY_AUDIT_2026-10-12.md` | Links the paper/BEV/window audit with simulation and real-data evidence. | Audit plus paired exploratory follow-up; see results/20261012_jackal_patch_repair_v1/ASSESSMENT.md. |
| `OUTLINE_2026-10-03.md` | Paper outline: abstract draft, section plan, claims table (claim → numbers with CIs → evidence file), planned figures and tables with their sources, TODO placeholders for running work, limitations, likely reviewer questions. | Current (2026-10-03). Open TODOs: E5 gimballed drone, blur investigation, shadow analysis. |

## How to use it
There is no code to run in this folder.
- To check a claim, open the evidence file named in the claims table (`OUTLINE_2026-10-03.md` §3).
- To update the outline after new results, add a new dated file (for example `OUTLINE_<date>.md`).
  Keep the older outline; git keeps the history as well.
- To fill a TODO, copy the numbers from the result folder's own `RESULTS.md` or report. Name the file.

## Inputs and outputs
- **Inputs (read only):**
  - `results/20261002_paper_completion/` — the reproduction (`FINAL_REPORT.md`, `WORKLOG.md`, Table I, Fig. 3–5, power proxy).
  - `results/20261003_gimbal_experiment/` — E5, gimballed drone (running on 2026-10-03).
  - `results/20261003_blur_investigation/` — why blur helps (not yet created on 2026-10-03).
  - `results/20261002_paper_completion/e4_fig5/shadow_analysis/` — shadow false positives (empty on 2026-10-03).
  - `literature/UAV-assited-paper.pdf` — the original paper.
- **Outputs:** only the Markdown files in this folder. No data, models or figures are written here.
  Figures for the paper are listed in the outline with their source files; they are not made yet.

## Related documents
- `docs/CODEBASE_MAP.md` — pipeline, current vs legacy scripts, where outputs go.
- `docs/knowledge_base/` — problems already solved (simulator, data pipeline, evaluation).
- `docs/plans/PAPER_COMPLETION_PLAN_2026-10-02.md` — the plan fixed before data was collected.
- `docs/plans/RESEARCH_SCOPE.md` — what the research covers.
- `docs/HANDOFF.md` — where the last session left off.
- `literature/fortin2025_uav_terrain_awareness.md` — notes on the original paper.
- `results/INDEX.md` — index of all result folders.
