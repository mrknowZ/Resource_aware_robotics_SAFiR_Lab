# 20261012_battery_mp_training

**What:** the paper's Mp (battery energy per 1.5 m patch, eq. 4: ∫ V_batt·I_batt dt) trained on the REAL Jackal,
steady labels (`datasets/20261011_prior_map_v6_steady`). Targets `E_batt_J` (total) and `E_batt_drive_J` (idle
removed). J1 = within session 3 (5 folds, 40 m blocks); J2 = 7 Oct drone map → 26 Sep and 4 Oct drives.
DINOv2 / DINOv3 / ResNet18, 3 seeds, 100 epochs, GPU.

**Made by:** `run_queue.sh` (`scripts/paper_protocol_cv.py`), `scripts/field/eval_clean_retrain.py --out-dir … --metrics E_batt_J E_batt_drive_J`,
`scripts/field/battery_mp_paths.py`. Path energies: `results/20261012_battery_energy/`.

**Open first:** `RESULTS.md` (per patch), `PATHS_PREDICTED.md` (per whole path).

**Conclusion:**
- **Per patch: no model reliably beats the constant** (all 95 % CIs include 0). The patch label is noisy: the battery
  is logged once per second and a patch lasts ~2.8 s (≈ 3 readings); per patch it agrees with motor energy only
  r = 0.73 (per path r = 0.998).
- **Per whole path: the models predict battery energy per metre within 3–8 % (session 3, 3 paths) and 8–9 %
  (other days, 7 paths)**, against 9.5–14 % for the constant; about the same as knowing the surface type
  (6–9 %). Driving energy only (idle removed): 6–21 %. Grass costs more than asphalt and the models get that.
- Too few paths (3 and 7) for confidence intervals; no model is "best" with evidence.
- Absolute battery scale not validated (`results/20261011_energy_audit/`).
