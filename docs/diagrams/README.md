# Diagram index

Active paper/DINO diagrams:
- 01_system_architecture.mmd: machine roles and active system.
- 07_package_structure.mmd: implemented modules and planned DINO adapters.
- 09_future_research_architecture.mmd: matched ResNet18/DINOv2/DINOv3 comparison.
- 10_active_terrain_awareness.mmd: M1–M6 pipeline and status.

View all four in [the visual guide](../reference/CODEBASE_VISUALIZATION.md). Blue nodes mean software implementation, not research acceptance. Rendered exports, where present, correspond to the current sources.

02–06 and 08 remain frozen historical Gazebo/Nav2 references, not current execution instructions. Previous 01/07/09/10 versions and old 09 image exports are retained under archive/pre_paper_dinov3/. Cesium screenshots remain historical observations. See ../CURRENT_STATUS.md for current evidence.

Validation: all four active `.mmd` files rendered successfully with Mermaid CLI 11.17.0 and local Chrome (GPU disabled); embedded Markdown blocks match source files. SVG exports exist for all four; the 09 PNG is also refreshed. Historical exports are archived.

## Added 2026-09-25

- **Sub-folders:** `cesium_step3/` — two screenshots of the Sherbrooke Cesium smoke test (aerial, oblique);
  `cesium_step4/` — four screenshots from the CityMap spawn calibration (drone over broken tile geometry,
  calibrated nadir view, Husky embedded underground before and after calibration), made with
  `simulation/hercules/cesium/` (2026-09-17 to 09-19); `archive/pre_paper_dinov3/` — earlier versions of
  diagrams 01, 07, 09, 10 and the old `CODEBASE_VISUALIZATION.md`. All three are historical.
- **Link fix:** "../CURRENT_STATUS.md" above now lives at [`../status/CURRENT_STATUS.md`](../status/CURRENT_STATUS.md);
  the newer summary is [`../status/PROJECT_STATUS_2026-09-24.md`](../status/PROJECT_STATUS_2026-09-24.md).
- **Stale labels:** diagrams 07 and 09 show the DINO adapters as planned; both `ml/dinov2/` and `ml/dinov3/`
  are implemented and were evaluated in 2026-09-24 (null results). The diagrams predate the direct-RPC
  capture pipeline; for the current pipeline see [`../CODEBASE_MAP.md`](../CODEBASE_MAP.md).
