# 20261011_clean_label_retrain

**What:** Addendum J. All models retrained on STEADY label windows only (smooth driving), within s3 (J1) and across
days (J2).

**Made by:**
- `scripts/field/build_steady_dataset.py` → `datasets/20261011_prior_map_v6_steady`;
- `scripts/paper_protocol_cv.py` (`run_queue.sh`, GPU);
- `scripts/field/eval_clean_retrain.py`.

**Open first:** `RESULTS.md`

**Conclusion:** all models beat the constant; none beats "knowing the surface type", even with clean labels.

REAL Jackal data. Context: `docs/plans/CLOSING_WORKPLAN_2026-10-11.md`.
