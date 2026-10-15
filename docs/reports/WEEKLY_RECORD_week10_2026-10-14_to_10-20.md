# Week 10 running record — 14 to 20 October 2026

**Purpose:** source for the next presentation and the final report (deadline 23 Oct). Updated after every step;
newest at the bottom. Everything here is SIMULATION (simulated Husky); energy is MODELLED unless stated.

- **2026-10-13 Direction (D-017):** back to resource-aware exploration. The supervisor's input/output list is the
  per-frontier predictor. UE 5.2 and the old HERCULES checkout were removed; HERCULES54 is the only simulator.
- **2026-10-14 Brushify + battery:**
  - Woodland was rejected (canopy and fog; no ground visible from the drone); Lake_Showcase was chosen.
  - Simulated Husky A200 battery: drive-power model plus the Husky A200 battery model.
  - Fab download crash fixed (`r.Vulkan.KeepSwapChain=0`).
- **2026-10-15 Readings:** 48 drives / 515 segments, after two simulator fixes:
  - the plugin now honours the brake (no brake: 0.94–1.38 m/s for 0.5 targets);
  - a smooth controller (an on/off brake shook Mz 11×).
  - `results/20261014_sim_readings/lake/RESULTS.md`.
- **2026-10-15 Predictor:** speed explains time; images add a little to Mz and "predict" modelled energy only through
  slope shading. `results/20261015_predictor/RESULTS.md`.
- **2026-10-15 Explorer (offline, 48 missions):** B4 returns 16/16 (B1/B3 4/16); B1 drives into the lake in 11/16;
  B4 area per kJ is +13 %. `results/20261015_explorer/RESULTS.md`.
- **2026-10-15 Live tool:** `rae explore` shows the candidates, paths and an input sheet in RViz, and drives legs in
  the simulator.
- **2026-10-15 Online learning (6 live missions):** energy prediction error on legs 5+ fell from 13.5 % to 5.7 %
  with learning on; time 2.7 → 2.3 %; same safety. `results/20261016_online_learning/RESULTS.md`; media index
  `results/20261016_online_learning/media/INDEX.md`.
