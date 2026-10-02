# Handoff — 2026-10-02 (≈ 20:55 UTC) — paper completion: E4 done, W6 evaluation queue running

Overwrite at the end of every session (rule in `AGENTS.md`); older handoffs in `docs/handoffs/`.
Plan: `docs/plans/PAPER_COMPLETION_PLAN_2026-10-02.md`. Step record: `results/20261002_paper_completion/WORKLOG.md`.

## Verified (with evidence)
- **E4 = paper Fig. 5 (commit 853508b):** unseen field E (W of Track D), final ResNet18 per metric trained on A/C/D_r7;
  12/12 drives PASS. Mz path Mz×m ≤ 0.3 % of baseline, Momega path 7–8 % (pre-registered < 50 %: PASS). Mp_sim
  "no saving" prediction FAILED (0.70–0.79) but all rock-avoiding paths save → from avoiding rock; Mp_sim map worse
  than constant. `results/20261002_paper_completion/e4_fig5/RESULTS.md`, `fig5_field_E.png`.
- Final models `models/20261002_paper_final/resnet18_{Mz,Momega,Mp_sim}` (val RMSE 0.351 / 0.080 / 0.115 vs constant
  0.687 / 0.151 / 0.353; `train_final.log`; weights not in git).
- W5 tilt-registered datasets A/C/D_r7 and merged `20261002_paper_pair_{drone,front}_ACD_r7[_tiltreg][_mpsim]`.
- Earlier today (commits 1bb7c14, b9178d7): Region A Table I inverted, Fig. 3 reproduced, Fig. 4 inverted; tilt cause.
- Live check 20:50 UTC: drone 10.0 m, Husky at rest; tests scripts 66 pass; graph CURRENT.

## Running now
- W6 queue (GPU, 4 lanes, `results/20261002_paper_completion/w6_queue/resume_queue.sh lane1..4`, logs
  `w6_queue/resume_lane*.log`): lane1 E1 (P) pooled ACD_r7; lane2 E1 (S) LOLO; lane3 Region A + pooled tiltreg; lane4
  per-location A/C/D_r7 then tiltreg LOLO. ~1 h per job; lanes 1–3 ≈ 6–8 h, lane 4 overnight. Jobs pause while
  `results/20261002_paper_completion/GPU_HOLD` exists — create it before ANY simulator capture.
- Simulator RA01 up with field E spawned; follower PID 253122. RViz stopped. Stop all: `scripts/run_australia_simulation.sh stop`.

## Next gate (when the queue finishes)
1. Tables: `scripts/paper_table1.py` per root (commands in WORKLOG, W6 PAUSED entry, step 4); Mp_sim vs prior throttle
   (`scripts/mpsim_prior_throttle_baseline.py`); std vs tiltreg (`compare_evals_common.py`); score H_mis against the
   pre-registered prediction (WORKLOG 15:42) unedited; E3 blur with tiltreg if lane 3 shows tiltreg helps.
2. Final report to the user (results, problems, solutions). Not reproducible here: measured Mp, real field run.
## Open decisions for the user
Push local commits when asked (not pushed).
