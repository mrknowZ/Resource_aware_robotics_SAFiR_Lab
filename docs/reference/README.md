# docs/reference/ — architecture and reference material

Reference documents from 2026-09-09 to 09-21. **Several are historical and partly stale**: the two
repository maps predate `docs/CODEBASE_MAP.md`, list DINOv2/DINOv3 as "planned" (both are implemented) and
name folders that do not exist (`ml/energy/`, `ml/energy_model/`, `ml/jafar/`) — audit A21 and §9.

| File | What it is | Status |
|---|---|---|
| `REPOSITORY_MAP.md` | Old repository organisation map | **stale** — use [`../CODEBASE_MAP.md`](../CODEBASE_MAP.md) |
| `CODEBASE_KNOWLEDGE.md` | Graphify-generated code map of 2026-09-09 (cites `scripts/j100_first_motion_watchdog.py`, which is in `ros2_ws/src/resource_aware_bringup/scripts/`) | **stale** — use `../CODEBASE_MAP.md` and `graphify-out/` |
| `HUSKY_SIM_REFERENCE.md` | **The simulation robot:** real Husky A200 specs, the simulated CPHusky as it behaves (500 kg, 0.85 m/s cap, rear drive), and the modelled battery. Counterpart of `../field/JACKAL_REFERENCE.md` | **current** (2026-10-14) |
| `ARCHITECTURE.md` | Target architecture (Mermaid) for the paper/DINO workstream | background; an implementation target, not a status |
| `CODEBASE_VISUALIZATION.md` | Visual guide with the four active diagrams of `../diagrams/` | partly stale (DINO shown as software-only) |
| `LITERATURE_REVIEW.md` | Pointer to `literature/` | current pointer |
| `FIELD_EQUIPMENT.md` | Field equipment inventory (Jackal `/j100_0751`, VLP-16, D435, DJI Mini 5 Pro), user-reported, 2026-09-21 | current for field work |

## Current documents instead

- [`../CODEBASE_MAP.md`](../CODEBASE_MAP.md) — pipeline and scripts; [`scripts/README.md`](../../scripts/README.md) — every script.
- `graphify-out/COMPASS.md` — current code graph (check freshness first; see `AGENTS.md`).
- [`../status/PROJECT_STATUS_2026-09-24.md`](../status/PROJECT_STATUS_2026-09-24.md) — current state.
- [`../README.md`](../README.md) — index of all documentation.
