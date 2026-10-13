# HANDOFF — 2026-10-12

## Verified / evidence
- Created five paper-style figure pages from existing measured/simulated records, exported as PNG,
  individual PDF and combined `results/20261012_paper_style_figures/figures.pdf`.
- Model comparison, historical Figure 3 distance curves, paired simulation imagery, real Jackal
  UAV/BEV/perspective imagery and real patch-size sensitivity. All five PNGs visually inspected.
- Sources and selected image IDs hashed in `results/20261012_paper_style_figures/SOURCES.json`.
  Simulation domain confirmed `synthetic`, recorded Jackal `real`. No data synthesis or new training.
- Figure captions distinguish historical sim 1.5 m / 2 s, historical range curves and corrected real
  traversal-window study. No simulation perspective comparison or new physical route test implied.
- Script compile, `bash -n tools/rae`, diff checks passed. Graph rebuilt/freshness checked separately.

## Changes / commits
- `scripts/paper_style_figures.py`, `rae paper-figures`, script inventory, KB figure-export entry,
  figure pack and refreshed Graphify. Final session commit: see `git log -1`; no push.
- Prior implementation/training commit: `40cd90b`. Detailed findings remain in
  `results/20261012_jackal_patch_repair_v1/ASSESSMENT.md` (270 completed GPU fits, 214 paired points).
- All figure outputs: `results/20261012_paper_style_figures/`. No datasets or weights changed.

## Running / blockers / next gate
- No simulator, recording, training or robot motion launched. Plotting finished; other jobs not audited.
- Unrelated dirty data_pipeline.md and multiobjective sources, plus untracked experiments, preserved.
  Graph reflects shared working tree, including those uncommitted sources.
- No general BEV benefit, optimal Jackal scale or transferable terrain capability established.
  Estimated ground registration, missing training grass and only 3 spatial-test groups remain limits.
- Next research gate: independent ground checks and balanced repeated terrain/speed data at a new site.
  Full repair plan remains open: `docs/plans/JACKAL_METHOD_REPAIR_PLAN_2026-10-12.md`.
