# How the predictor is trained — data, tests and results (presentation figures, 2026-10-21)

**SIMULATION** (HERCULES, Lake_Showcase, simulated Husky). Nothing here is a Jackal result. The figures only re-plot
existing files; nothing was re-fitted. Rebuild: `.venv-terrain/bin/python results/20261021_training_explained/make_figures.py`.

| Slide | Figure | Talking points |
|---|---|---|
| 1 | `fig1_pipeline.png` | A drone survey comes first (input 1). Then 48 planned drives: 8 lanes × 3 speeds × 2 repeats (input 4). The simulated Husky drives and records IMU, LiDAR and poses; the battery is modelled. Each drive is cut into 2.5 m segments. Every segment gets inputs (drone patch, height-map patch, v_ref) and measured labels (the 5 outputs). |
| 2 | `fig2_dataset.png` | Lanes on the height map. 515 segments → 388 cruise (no start/braking) → **362 training rows** from 45 drives. L1 has no 0.5 m/s rows: both drives slipped uphill and failed the capture gates, and they are excluded, not hidden. Surfaces: 265 grass, 93 sand, 4 boundary. |
| 3 | `fig3_labels.png` | What was measured, per output and speed. Time depends strongly on speed. Energy and area spread widely. Δv is almost zero (sd 0.054 m/s), because the controller holds the speed. |
| 4 | `fig4_inputs.png` | What the model sees: the 4 m drone patch (travel direction up), the 4 m height-map patch and v_ref. L1 is uphill (+5.8°, 559 J); flat L3 needs 393 J. |
| 5 | `fig5_validation.png` | Tests on lanes (8 folds) and on whole areas (3 folds) that the model never saw. The protocol was written before fitting (`results/20261015_predictor/PROTOCOL.md`, `results/20261020_predictor_dem/PROTOCOL.md`). |
| 6 | `fig6_results.png` | Error reduction against a constant guess. **Time:** speed alone explains it (+56 %). **Energy:** height map + speed gives +40 % (lane-out) and +29 % (area-out), above the image models' +20 % / +6 %. **IMU vibration:** small gain (+5 to +8 %). **Area, Δv, d_min, gyro, tilt:** no model clearly beats the constant; a 4 m patch cannot see them. |
| 7 | `fig7_energy_pred_vs_meas.png` | Energy per segment, predicted vs measured, on unseen lanes. Speed only is flat (r −0.03). Image: r 0.53, 115 J. Height map: r 0.77, 86 J. |

**Caveats to say out loud:**
- Energy is **modelled** from slope and surface, so the height map predicting it is a consistency check, not
  terrain evidence.
- The "image" bar uses the better of DINOv2 and ResNet18 per output, which is optimistic.
- One map, one sun angle, two surfaces, straight lanes.

**Sources:**
- data: `results/20261014_sim_readings/lake/readings_segments.csv`;
- results: `results/20261020_predictor_dem/scores.json`, `predictions.csv`, `RESULTS.md`.
