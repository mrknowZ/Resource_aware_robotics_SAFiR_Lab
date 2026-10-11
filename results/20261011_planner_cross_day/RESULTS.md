# Planner evaluated with outcomes MEASURED on other days (REAL, offline)

Plans on the s3 drone-map predictions; routes scored with s1/s2 labels (26 Sep, 4 Oct) in 1 m cells; only cells with
both a prediction and a measurement are passable. Pairs: 150; with different routes: 150.

| comparison (on pairs with different routes) | Δ length m | Δ time s | Δ measured mean Mz [95 % CI] | Δ measured energy J [95 % CI] | Δ predicted mean Mz | Δ predicted energy J |
|---|---|---|---|---|---|---|
| P2_vibration − P0 | +0.2 | +0.4 | +0.001 [-0.002, +0.005] (+0.6 %) | -37 [-63, +8] (-1.2 %) | -0.028 | -40 |
| P3_energy_time − P0 | +0.0 | +0.0 | +0.001 [-0.005, +0.008] (+0.3 %) | +10 [-29, +57] (+0.5 %) | -0.017 | -84 |

Limits: routes stay on ground driven on s1/s2 (mostly one road and one grass field), registration ≈ ±1 m, energy relative only (C4 PARTIAL).
