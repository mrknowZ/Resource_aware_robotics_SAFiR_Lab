# Model demo — robot drives the held-out track on the model's path (2026-10-06). SIMULATION ONLY

At the user's request ("open the model and test it in simulation"). Held-out track (seed 1, never in training);
ResNet18 drone cost map (seed-0 checkpoint) → Dijkstra plan with 2.5 m obstacle inflation
(`results/20261006_planner_models/plan_resnet18_s0_inflate2p5/`). Script `run_demo.sh`; log `demo.log`.

| Drive | Length | Measured vibration (Mz × m) | Mean Mz | Gates |
|---|---|---|---|---|
| Straight (through rock, gravel) | 33.2 m | 18.40 | 0.681 | PASS |
| Model-planned (smooth ground only) | 39.2 m | 0.97 | 0.029 | PASS |

−94.7 % vibration for an 18 % longer path; matches the 8 planner drives earlier today (−95.4 %). The model
under-predicts coarse rock (1.00 vs 1.53) and over-predicts the off-track ground (0.42 vs 0.03). Analysis:
`analysis/DRIVES.md` (`scripts/analyze_drive_test.py`, 3 m windows).

- Video: the recording stopped after 0.8 s (X BadMatch); recorder fixed (KB `tooling.md`), demo to be re-recorded.
- RViz view of the same map and paths: `rviz_view.py` + `demo.rviz` (reads files only; the demo itself uses no ROS).
