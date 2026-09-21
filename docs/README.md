# Documentation index

Reorganized 2026-09-16 (previously ~30 files flat in `docs/`, now grouped by purpose). Every cross-reference across the repo was updated to match — see `git log` on this reorganization commit for the exact moves.

- **`plans/`** — forward-looking scope and design documents: `RESEARCH_SCOPE.md` (authoritative current scope), `PROJECT_PLAN.md` (work packages WP1–WP6), `PHASES.md`, `reimpl_uav_terrain_awareness_PLAN.md`, `HERCULES_PILOT_PLAN.md`, `CESIUM_SETUP_PLAN.md`, `JACKAL_SENSOR_FIX_PLAN.md`, `SCOPE_ALIGNMENT_20260914.md`.
- **`status/`** — living evidence and state-tracking: `CURRENT_STATUS.md`, `DECISIONS.md` (the D-NNN decision log), `EXPERIMENT_LOG.md`, `EXPERIMENT_PROTOCOL.md`, `M1_M3_EXECUTION.md`, `RESEARCH_GAP.md`, `HERCULES_READINESS.md`, `environment_audit.md`.
- **`reference/`** — architecture and codebase-navigation material: `ARCHITECTURE.md`, `CODEBASE_KNOWLEDGE.md`, `CODEBASE_VISUALIZATION.md`, `REPOSITORY_MAP.md`, `LITERATURE_REVIEW.md` (short pointer — the actual literature notes live in `../literature/`).
- **`guides/`** — how-to and setup material: `AI_HERCULES_SETUP_GUIDE.md`, `unreal_engine_hercules_guide.md`, `hercules_ros2_integration.md`, `GITHUB_UPLOAD.md`, `DATA_MANAGEMENT.md`, `hercules_investigation_part1.md`, `hercules_investigation_part2.md`.
- **`handoffs/`** — self-contained AI-to-AI briefing documents: `AI_HANDOFF_STAGE_REPORT.md`, `AI_HANDOFF_REAL_DATA_PIPELINE.md`.
- **`diagrams/`** — Mermaid/SVG architecture diagrams (unchanged, already its own folder).
- **`archive/`** — frozen historical snapshots (unchanged; do not edit — see D-012 and surrounding decisions in `status/DECISIONS.md` for why past evidence is preserved as-is).

Start at [current issue resolution](status/ISSUE_RESOLUTION_20260921.md) and `status/CURRENT_STATUS.md` for what's actually true right now, and `plans/RESEARCH_SCOPE.md` for what's in scope.
