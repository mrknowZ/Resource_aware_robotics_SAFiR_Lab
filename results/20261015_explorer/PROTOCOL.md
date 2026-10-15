# Explorer comparison — protocol (written 2026-10-15, BEFORE any mission was simulated)

**Domain:** offline simulation on the Lake_Showcase world map (`world.npz`: survey surface classes + validated
elevation; DEM vs driven pose height RMSE 4–8 cm, `world_validation.json`). The robot is the simulated Husky with
the real A200 battery model; energy is **modelled**.

- **Policies** (`ml/exploration/explorer.py`):
  - **B1:** geometry-only map. The map has depth obstacles with a 1 m margin; water looks free.
  - **B3:** B1 + the aerial-prior hard gate: no water within 2 m, slope ≤ 15°, obstacle clearance ≥ 1 m.
  - **B4:** B3 + utility U and a return reserve. The weights are fixed now: wA 1.0, wT 0.3, wE 0.5, wV 0.2;
    scales A 100 m², T 60 s, E 10 kJ, V 0.2. The reserve is 10 % of the allowance.

  B2 (local traversability) is not run, because there is no separate local sensor model offline.
- **Starts:** the start points of the 8 driven lanes, L1–L8, across the east, west and beach areas.
- **Energy allowances:** 60 kJ and 120 kJ (≈ 17 and 33 Wh of the 480 Wh A200 pack).
- **Fixed settings:** planned speed 0.7 m/s; sensor range 15 m; up to 60 decisions.
- **Vibration per 2.5 m:** grass 0.0176, sand 0.0258. These are the Lake readings at 0.7 m/s.
- **Metrics per mission:**
  - land area discovered (m²);
  - total energy including the trip home (J); time (s); distance (m); vibration sum;
  - **returned within allowance** (yes/no);
  - **water cells driven** (a safety failure);
  - maximum slope; planning compute (CPU s); area per kJ.
- **Comparison:** over the 16 start × allowance pairs, the median difference B4 − B1 and B4 − B3. Each pair is
  run once (the simulation is deterministic).
- **Success criteria, fixed now:**
  - **B3 vs B1:** zero water cells for B3 in every mission.
  - **B4 vs B3:** B4 returns within the allowance in every mission. B4 should keep area per kJ within 20 % of B3's,
    or better.
  - Missions where B1/B3 do not return are reported as failures. They are not removed.
- **Limits:** this is an offline grid simulation (ray-cast visibility, straight-segment energy); it is not driven
  in HERCULES. Live runs (D5) follow separately.
