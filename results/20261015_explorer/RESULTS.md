# Explorer comparison B1 / B3 / B4 — offline results (SIMULATION, Lake_Showcase world, 2026-10-15)

Protocol frozen before running: [PROTOCOL.md](PROTOCOL.md) (commit `31eea7c4`). Missions: `missions.csv` /
`missions.json` (48 = 8 starts × 2 energy allowances × 3 explorers). Figure: `fig_paths_L8_60kJ.png`. Code:
`ml/exploration/` (tests in `ml/exploration/tests/`). World: `world.npz`, built by `build_world.py`; the elevation
matches the driven pose height within 4–8 cm (`world_validation.json`). Energy is **modelled** (Husky A200
battery model). This is an offline grid simulation, not a HERCULES drive.

## Result
| Explorer | Gets home within allowance | Missions that drive into water | Median area (m²) | Median energy (kJ) | Median area per kJ | Median time (s) | Max slope driven (°) |
|---|---|---|---|---|---|---|---|
| B1 geometry only | 4/16 | **11/16** | 6665 | 95.6 | 68 | 832 | 21.4 |
| B3 + aerial risk gate | 4/16 | 0 | 6617 | 98.1 | 71 | 842 | 14.9 |
| **B4 resource-aware** | **16/16** | 0 | 5978 | 78.4 | **84** | 674 | 14.9 |

Paired over the 16 start × allowance cases:
- **B4 vs B3:** area −248 m² (median; −4 %), area per kJ **+13 %**.
- **B4 vs B1:** area per kJ +18 %.
- **B3 vs B1:** the same area, with no water.

**Against the frozen criteria:**
- B3 has zero water cells: ✅.
- B4 returns within the allowance every time: ✅ (16/16).
- B4's area per kJ is ≥ B3 − 20 %: ✅ (+13 %).

## What it means
- **The aerial prior is what keeps the robot safe.** On the geometry-only map the lake looks like flat ground, so B1
  drives into it in 11 of 16 missions and goes up to 21° slopes. The aerial surface map and elevation (B3) remove
  every water entry and keep slopes ≤ 15°.
- **The resource terms are what bring it home.** B1 and B3 have no energy model: they spend the allowance and are
  stranded in 12 of 16 missions. B4 checks "energy to get there + energy to come back + 10 % reserve" before every
  choice. It always returns, uses about 20 % less energy and discovers more area per kJ, at the cost of about 4 %
  less total area.
- **Planning compute:** median CPU time B4 13 s, B3 19 s, B1 22 s per mission. B4 makes fewer decisions; this was
  not optimised.

## Limits (stated, not hidden)
- **Disjoint survey photos:** the 3 survey photos (C, E, W) do not touch, so every mission stays inside one photo.
  At 120 kJ the explorers run out of map before energy, which compresses the area differences. A gap-free survey
  mosaic would fix this.
- **Offline simplifications:** ray-cast visibility instead of real LiDAR; energy per straight grid step at a constant
  0.7 m/s; vibration from a 2-surface table.
- **Not separated:** the return reserve and the utility weights in B4. A "B3 + reserve only" run would separate
  them; it was not preregistered and was not run.
- **Not run:** B2 (local traversability).
- **Not driven live (D5):** skipped by the user on 2026-10-15. Predicted outcomes along the explorers' paths
  are not yet checked against a driven run.
- **Scope:** one simulated map, one robot model. Not a Jackal result.
