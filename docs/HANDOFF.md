# Handoff — 2026-10-03 (≈ 06:30 UTC) — Fortin et al. reproduction in simulation: COMPLETE

Overwrite at the end of every session (rule in `AGENTS.md`); older handoffs in `docs/handoffs/`.

## Verified (with evidence)
- **Final report:** `results/20261002_paper_completion/FINAL_REPORT.md` (results vs paper, problems → fixes, limits).
- Fig. 5 reproduced for Mz / Mω on an unseen field (commit 853508b, `e4_fig5/RESULTS.md`).
- Table I: uncorrected drone loses to the front camera; cause = no-gimbal drone camera; tilt-aware registration lowers
  drone error on every split and gives the paper's direction for Mω with DINO under strict transfer (commit 2e7a919).
- Fig. 3 reproduced for DINO; Fig. 4 opposite (blur helps, also after tilt correction); Mp not reproducible, Mp_sim is
  a controller signal (prior-throttle baseline beats every image model).
- Pre-registered tilt predictions: (1) holds, (2) holds, (3) fails — scored unedited (`WORKLOG.md`).
- Tests: scripts 66 pass; Graphify CURRENT at commit time.

## Running / left open
- Nothing running: training queue finished 06:22 UTC; simulator OFF (closed 03:11 UTC, clean exit).
- Not in git: captures `experiments/20261002_*`, datasets `datasets/20261002_paper_*`, weights
  `models/20261002_paper_final/`, per-fold predictions.

## Next gate / open decisions for the user
- Push the local commits to GitHub when asked (none pushed).
- Possible follow-ups (not started): why blur helps (patch resolution vs label smoothness); shadows in training data;
  a gimballed drone camera in `settings.json` to remove the tilt problem at the source; real Jackal field run.
