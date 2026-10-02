# Work log — completing the Fortin et al. reproduction (simulation), 2026-10-02

Plan (fixed before data/training): `docs/plans/PAPER_COMPLETION_PLAN_2026-10-02.md`. Newest entry at the bottom.

## Step 0 — 06:50 UTC: gap analysis and plan
- Paper re-read from `literature/UAV-assited-paper.pdf` (Sec. III–IV). Four experiments: Table I (UAV vs UGV, 3 metrics,
  5-fold CV), Fig. 3 (distance), Fig. 4 (blur), Fig. 5 (per-metric maps/paths, field run).
- Existing: Mz UAV-vs-UGV at Region A (`results/20261001_bev_vs_drone/`, mixed result), Mz maps/paths at 3 locations,
  Mω label code, front-BEV builder (1.5–5.5 m ahead), loro/split CV. Missing: Mp, the paper protocol, Fig. 3/4,
  per-metric maps, multi-location view comparison.
- Workstreams W1–W4 assigned (plan §7).
