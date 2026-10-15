# WORKLOG — predictor f (SIMULATION, 2026-10-15)
| Step | Status | Evidence |
|---|---|---|
| C1 Patches + features | done | `build_inputs.py`: pre-drive survey patches (4 m, travel up, 224 px) for 503/515 segments (12 lane-start segments of L4/L7 at photo edges have none); DINOv2 384-d + ResNet18 512-d frozen, GPU (`features.npz`); sample sheet checked by eye (sand lanes show sand) |
| C2 Inputs table | done | `inputs_segments.csv` + v_ref (kappa_ref = 0: straight lanes) |
| Protocol | frozen | `PROTOCOL.md`, commit 3f8d531b, before any fit |
| C3–C5 Fit, CV, bootstrap | done | `evaluate.py` → `RESULTS_TABLE.md`, `scores.json`, `predictions.csv`; 362 cruise rows; T ← speed; Mz small image gain; Mω/tilt/d_min/area no signal; modelled E predicted via slope shading (brightness–grade r = 0.74 on grass) |
| RESULTS | done | `RESULTS.md` |
