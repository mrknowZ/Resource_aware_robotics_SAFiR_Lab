# 20261011_outcome_labels

**What:** Per-segment and per-patch outcome labels for all four recordings, with LiDAR obstacle distance and discovered area.

**Made by:** `scripts/field/build_trajectory_labels.py` via `run.sh`

**Open first:** `<rec>/<rec>_segment_2p5m.csv`

**Conclusion / status:** Use `d_min_front_m` (ahead only); `d_min_m` is the operator walking behind. On grass the front distance measures vegetation.

REAL Jackal data (session 3 = 7 Oct 2026; s1 = 26 Sep; s2 = 4 Oct). Context: `docs/plans/CLOSING_WORKPLAN_2026-10-11.md`.
