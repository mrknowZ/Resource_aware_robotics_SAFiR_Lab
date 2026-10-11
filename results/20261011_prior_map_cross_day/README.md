# 20261011_prior_map_cross_day

**What:** Addendum I: s3 drone map as a prior map for drives on other days; 3 models × 3 targets × 3 seeds (GPU) + route level.

**Made by:** `scripts/field/cut_mosaic_patches.py`, `build_prior_map_dataset.py`, `scripts/paper_protocol_cv.py` (`run_queue.sh`), `eval_prior_map.py`, `route_level_prior_map.py`

**Open first:** `RESULTS.md`, `ROUTE_LEVEL_resnet18.md`

**Conclusion / status:** All models beat the constant, none beats the surface oracle; route time 1.0 % error; energy shifts by day. s1 review: `s1_review/`.

REAL Jackal data (session 3 = 7 Oct 2026; s1 = 26 Sep; s2 = 4 Oct). Context: `docs/plans/CLOSING_WORKPLAN_2026-10-11.md`.
