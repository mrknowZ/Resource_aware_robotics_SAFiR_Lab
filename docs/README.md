# Documentation index

**Project:** *Resource-Aware Off-Road Robotic Exploration Using Aerial Traversability Priors* (D-017, D-018).
**Inputs and outputs — read first:** [`field/PAPER_INPUTS_OUTPUTS.md`](field/PAPER_INPUTS_OUTPUTS.md) (4 inputs:
UAV aerial view, robot and sensors fixed, trajectory reference x, ẋ; 5 outputs: time, energy use with remaining
battery, discovered area, traversability, risk). Scope: [`plans/RESEARCH_SCOPE.md`](plans/RESEARCH_SCOPE.md);
work packages R0–R7: [`plans/PROJECT_PLAN.md`](plans/PROJECT_PLAN.md); state:
[`status/CURRENT_STATUS.md`](status/CURRENT_STATUS.md); last session: [`HANDOFF.md`](HANDOFF.md); I/O flowchart:
[`diagrams/11_supervisor_io_flow.png`](diagrams/11_supervisor_io_flow.png). The paper-reproduction documents
below are kept as the evidence for the aerial-prior component (R0). Dated documents keep their original wording;
where they differ from D-018, D-018 wins.

Rewritten 2026-09-25. The earlier version (2026-09-16) sent readers to
`status/ISSUE_RESOLUTION_20260921.md` first and did not list the knowledge base, the codebase map or
several folders (audit A21). Its folder descriptions are kept below where they are still true.

## Start here

1. **[`field/PAPER_INPUTS_OUTPUTS.md`](field/PAPER_INPUTS_OUTPUTS.md)** — the project contract (D-018): the 4
   inputs, the 5 outputs, how each is measured in simulation and on the Jackal, and the open gaps. Read it before
   any analysis, field session or document change.
2. **[`CODEBASE_MAP.md`](CODEBASE_MAP.md)** — what the project does, the pipeline, which scripts are current
   and which are legacy traps, where outputs go, how to use Graphify.
3. **[`USER_GUIDE.md`](USER_GUIDE.md)** — how to run everything yourself with the `rae` command
   (`tools/rae`): status, Unreal, simulator, drone, Husky, survey, capture, check, dataset, evaluate, figures,
   index, backup.
4. **[`knowledge_base/](knowledge_base/README.md)** — every problem already solved
   (symptom → cause → fix → where → evidence). Check it before diagnosing anything.
5. **[`plans/`](plans/README.md)** — scope and plans; `plans/RESEARCH_SCOPE.md` is the authoritative scope.
6. **[`SAFIR_MASTER_EXECUTION_PLAN.md`](SAFIR_MASTER_EXECUTION_PLAN.md)** and
   [`status/CURRENT_STATUS.md`](status/CURRENT_STATUS.md) — verified evidence, gates and claims to date.
7. **[`audit/`](audit/README.md)** — the 2026-09-25 repository audit (every script's purpose, interpreter,
   outputs; anomalies A1–A24) and the clean-up report.

Also read `AGENTS.md` at the repository root (rules for every person and agent, including research
integrity and physical-robot safety) and [`../scripts/README.md`](../scripts/README.md) (every script, grouped,
with interpreters and hazards).

## Folders

| Folder | What it holds | Currency |
|---|---|---|
| [`knowledge_base/`](knowledge_base/README.md) | Solved problems by area: `simulator.md`, `capture.md`, `data_pipeline.md`, `evaluation.md`, `tooling.md`, plus `WHAT_WHY_HOW_2026-09-24.md` | **current**; updated every session |
| [`plans/`](plans/README.md) | Forward-looking scope and design: `RESEARCH_SCOPE.md`, `PROJECT_PLAN.md` (R0–R7), `PHASES.md`, test plans of 2026-09-24, `UE54_UPGRADE_PLAN.md`, the 2026-09-25 organisation plan, older pilot and Cesium plans | current and historical, marked in its README |
| [`status/`](status/README.md) | Living evidence and state: `CURRENT_STATUS.md` (newest first, 2026-10-21 on top), `DECISIONS.md` (D-NNN log, D-018 latest), `PROBLEM_SOLUTION_LOG.md`, `PROJECT_STATUS_2026-09-24.md`, `ISSUE_RESOLUTION_20260921.md`, experiment protocol and log, investigations, `logs/` | mixed; newest first |
| [`audit/`](audit/README.md) | `REPO_AUDIT_2026-09-25.md`, `CLEANUP_REPORT_2026-09-25.md` | current (dated snapshots) |
| [`agents/`](agents/README.md) | `MULTI_AGENT_PLAYBOOK.md`: how to split work between AI agents; roles in `.claude/agents/` | current |
| [`guides/`](guides/README.md) | How-to and setup material: Jackal outdoor capture, terrain-geometry RViz, data management, UE/HERCULES guides, HERCULES investigation, forest setup | mostly historical; field guides current |
| [`reference/`](reference/README.md) | Architecture and navigation: `ARCHITECTURE.md`, `CODEBASE_KNOWLEDGE.md`, `CODEBASE_VISUALIZATION.md`, `REPOSITORY_MAP.md`, `LITERATURE_REVIEW.md` (pointer to `../literature/`), `FIELD_EQUIPMENT.md` | the two maps are **stale**; use `CODEBASE_MAP.md` |
| [`handoffs/`](handoffs/README.md) | Older session handoffs and briefings (2026-09-18 onward; the current one is `HANDOFF.md`) | **historical**; may contain stale paths and retracted claims |
| [`diagrams/`](diagrams/README.md) | Mermaid/SVG architecture diagrams, Cesium screenshots, archived diagram versions | partly historical |
| [`presentations/`](presentations/README.md) | Two HTML/PDF decks of 2026-09-22 (defect log, pipeline review) | historical |
| [`outreach/`](outreach/README.md) | Draft email to the Fortin et al. authors asking for their dataset (not sent) | draft |
| [`archive/`](archive/README.md) | Frozen snapshot from before the 2026-09-14 scope alignment. Do not edit (see D-012 and nearby entries in `status/DECISIONS.md` for why past evidence is preserved as-is) | **historical** |

## Where outputs go

| Output | Folder |
|---|---|
| Captures, surveys, session logs | `experiments/` (index: `experiments/INDEX.md`) |
| Datasets | `datasets/` (the 2026-09-24 datasets were built under `results/` by mistake) |
| Evaluations, figures, `RESULTS.md` | `results/` (index: `results/INDEX.md`) |
| Model weights | `models/` |
| Plans | `docs/plans/` |
| Problems and fixes | `docs/knowledge_base/` |

## Other top-level folders with their own README

`scripts/` (all scripts) · `tools/` (the `rae` command) · `ml/` (models, labels, dataset builder) ·
`simulation/` (HERCULES settings, patch, map tools) · `ros2_ws/` (ROS 2 packages: Jackal field integration
and the terrain-geometry RViz view) · `config/` · `setup/` (historical install scripts, with
hazards) · `literature/` (paper notes and PDFs).

## History of this index

On 2026-09-16 the docs were reorganised from about 30 flat files in `docs/` into the folders above, and
cross-references were updated (see `git log` of that reorganisation commit for the exact moves). Some
older documents, especially in `archive/` and `handoffs/`, still point to the pre-2026-09-16 flat paths.
