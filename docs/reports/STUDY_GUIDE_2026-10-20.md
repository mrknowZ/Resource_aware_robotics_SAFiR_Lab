# Study guide: the whole project, explained (20 October 2026)

For learning the project and answering questions in the presentation. Every part follows the same order:
**what** it is, **why** it is needed, **how** it works, **numbers**, **evidence** (file to show if asked).

Everything about the explorer is **simulation** (HERCULES on Unreal Engine 5.4, simulated Husky, Lake_Showcase map).
Energy in simulation is **modelled**, never measured. Real-robot results are from the **Jackal** and are marked "real".

---

## 1. The project in one minute

**Goal:** a ground robot explores off-road terrain. It should discover as much area as possible for the **time,
battery energy and compute** it spends, and **never take an unsafe risk** (water, steep slopes, obstacles).

**Idea:** two sources of information.
- A **drone (UAV)** photographs the area before the robot moves: it sees far.
- The robot's own **LiDAR, IMU and pose**: they see close and measure what really happened.

**The loop, one leg at a time:**
1. Drone photo + depth → maps (surface, height, slope). Done once, before the mission.
2. Find frontiers (edges of the ground already seen) → candidate goals.
3. For each candidate: shortest safe path **x** at speed **ẋ** (the reference trajectory).
4. The **model** predicts the path's time, energy, vibration, new area and risk.
5. The **planner** rejects unsafe paths and paths the battery cannot afford (go + return + reserve), then picks the
   highest score.
6. The robot drives it; we **measure** time, energy, vibration, and the new area seen by the LiDAR.
7. The model **learns** (compares predicted with measured) and the loop repeats until no safe goal is left or the
   battery says go home.

**One sentence:** UAV photo + depth → maps; for each path x at speed ẋ the model predicts time, energy, vibration,
new area and risk; the planner filters by safety and battery and picks the best score; the robot drives, measures,
learns, and repeats.

---

## 2. The supervisor's input / output list (what the model must do)

| Inputs | Outputs per path |
|---|---|
| Aerial (UAV) view of the area | Time |
| Reference trajectory: path x and speed ẋ | Energy |
| Robot and sensors (fixed) | Discovered area |
| | Traversability: IMU vibration, speed loss ΔV |
| | Risk: closest obstacle d_min, tip-over |

**How we cover it now:** time, energy, vibration, discovered area and risk (slope, distance to water and obstacles)
are predicted per path. **ΔV is measured but not predicted** (see section 10). **Tip-over** is covered only through
the maximum slope on the path.

Evidence: `docs/field/PAPER_INPUTS_OUTPUTS.md`, `docs/diagrams/11_supervisor_io_flow.png`.

---

## 3. Two robots: never mix their numbers

| | Real Jackal (j100_0751) | Simulated Husky (HERCULES) | Real Husky A200 (spec) |
|---|---|---|---|
| Used for | Field sessions 1–3 | All simulation work | Battery model parameters |
| Speed | 0.53–0.54 m/s driven | 0.85 m/s engine cap | 1.0 m/s |
| Mass | — | 500 kg | 50 kg |
| Battery | power 1 Hz, motor current 50 Hz | none: **modelled** | 24 V, ≈ 480 Wh |
| IMU | 50 Hz | ~60 Hz | — |

**Say:** "Simulation numbers describe the simulated Husky. A Jackal claim needs Jackal data."
Evidence: `docs/field/JACKAL_REFERENCE.md`, `docs/reference/HUSKY_SIM_REFERENCE.md`.

---

## 4. Step 1: the UAV image

- **What:** the drone flies to 3 points (west, centre, east), 80 m up, camera straight down. It saves a **colour
  photo** and a **depth image** (distance to the ground for every pixel) and its own position.
- **Why:** the robot's LiDAR sees about 15 m; one drone photo covers about 160 m. The drone shows the area before
  the first move.
- **How it reaches the model:** not as raw pixels, but as **maps** (next two steps).
- **Camera or LiDAR?** The drone survey uses its **camera** (colour + depth). In the simulator the depth image is
  free; a real drone would need photogrammetry, stereo or a drone LiDAR to get heights.
- Evidence: `experiments/20261014_lake_survey/{C,E,W}/` (`top_scene.png`, `top_depth.npy`, `top_meta.json`);
  overview `results/20261019_lake_survey_overview/lake_survey_W_C_E.jpg`.

## 5. Step 2: segmentation (surface map)

- **What:** every 0.25 m cell gets a class: **water, sand, grass or tree**.
- **Why:** the surface sets the energy cost (sand has more rolling resistance) and the danger (water).
- **How:**
  - water: blue clearly stronger than red (B − R > 8 and B > 35);
  - sand: bright and reddish (R > 70 and R ≥ B);
  - everything else: grass;
  - a 1.5 m majority filter removes speckle;
  - trees: anything standing up out of the ground in the depth image.
- **Limit:** hand-made colour rules that work for this simulated map; real drone images need a learned
  segmentation (e.g. with DINO features).
- Evidence: `results/20261014_sim_readings/lake/build_surface_map.py`, `surface_map_preview.png`.

## 6. Step 3: height and slope

- **What:** ground height per cell and slope over 2 m.
- **Why:** slopes cost energy and can tip the robot.
- **How:** depth → height; trees removed with a ground filter (15 m window); slope = gradient of the smoothed height.
- **Check:** map height vs the robot's real height on 8 driven lanes: **4.4–7.9 cm** error.
- Result: one file, `results/20261015_explorer/world.npz` (class, height, slope per cell). This is the map RViz
  shows as soon as it opens, before any driving.
- Evidence: `results/20261015_explorer/build_world.py`, `world_validation.json`.

## 7. Step 4: robot state (live inputs)

- **Pose:** where every path starts.
- **Energy used so far:** decides whether a path plus the trip home still fits in the battery.
- **LiDAR map:** which ground is already seen. Gives the frontiers and how much new area a path would add.

### The LiDAR map ("map built while driving")
- **What:** a grid like a Nav2 map: **unknown / seen ground / obstacle**, 0.5 m cells, built from every LiDAR scan.
- **Why:** to know how much area is **really** discovered. The old method (15 m ray cast on the drone map)
  over-counted by about 46 % (section 13).
- **How:** each scan is placed with the robot's pose; a cell is "seen" if a LiDAR return lands in it within 15 m;
  "obstacle" if returns stand more than 0.5 m above the local ground. In simulation the pose is exact, so no SLAM is
  needed; on the real Jackal, SLAM (e.g. slam_toolbox) or GPS + odometry would give the pose.
- **Check:** same cells as the LiDAR area label on **16 / 16** recorded drives.
- Evidence: `ml/exploration/live_map.py`, `results/20261019_live_map/`.

## 8. Step 5: frontiers and the reference trajectory

- **Frontier:** seen, drivable cells next to unknown cells. Each cluster gives one **candidate goal** (the dots
  #1, #2… in RViz; the number is the rank by score).
- **Drivable cell:** land (sand or grass), slope ≤ 15°, ≥ 2 m from water, ≥ 1 m from trees.
- **Path x:** **Dijkstra** from the robot's cell to the goal over drivable cells (8 neighbours, cost = distance):
  the shortest safe route, as a list of cells → (north, east) points.
- **Speed ẋ:** constant **0.7 m/s**.
- **For driving:** every 6th cell (about 1.5 m) becomes a waypoint for the path follower.
- Evidence: `ml/exploration/frontier.py`, `planner.py`.

### 2.5 m segments
- **What:** the path is cut every 2.5 m along its length.
- **Why:** a path crosses different ground (grass then sand, flat then uphill); segments let the model use each
  piece's own surface and slope. 2.5 m is also the window the IMU readings were measured in (about 3.6 s at 0.7 m/s),
  so predicted and measured costs compare piece by piece.
- **Per segment:** midpoint, heading, majority surface, grade (height difference of its ends), max slope, distance
  to water and obstacles.
- **The drone patch:** a 4 m square of the photo around the segment midpoint, rotated so the travel direction is up
  (pixel size known from the drone height). It is **shown** in the input sheet; the model uses the surface and slope
  under the segment, not the patch pixels.
- The planner computes the same thing cell by cell (every 0.25 m) and sums; the 2.5 m segments show the same numbers
  per piece.
- Evidence: `ml/exploration/input_sheet.py` (`segments`, `patch`).

## 9. Step 6: the model (what it predicts)

| Output | How |
|---|---|
| **Time T** | length ÷ speed |
| **Energy E** | battery model per segment, from speed, slope and the surface's rolling resistance |
| **Vibration V** | the surface's typical vibration Mz × (length ÷ 2.5 m); Mz measured by the IMU (grass 0.0176, sand 0.0258) |
| **New area A** | cells visible from the goal (15 m) not yet in the LiDAR map |
| **Risk** | steepest slope on the path, closest water, closest obstacle |

With learning on, T and E are multiplied by the learned factors (section 12).

**Example (decision 1, 19 Oct):** 13.2 m path, all grass → 18.9 s, 1.95 kJ, vibration 0.093, new area 445 m²,
max slope 1.8°, closest obstacle 14.0 m, closest water 42.3 m.

### The battery model (the simulator has no battery)
- **P = v·(m g Crr cosθ + m g sinθ + m a) + μ m g L/4·|ω|**: rolling + climbing + accelerating + skid-steer turning.
- Crr: grass 0.075, sand 0.12, asphalt 0.015 (from published ranges). Real Husky A200 values: 50 kg, 0.512 m.
- Battery power = 60 W idle + P / 0.5 efficiency; lead-acid voltage table.
- **Check:** 87–166 W at about 0.9 m/s; the A200's "3 h on 480 Wh" means about 160 W average.
- Honest: efficiency, internal resistance and voltage table are placeholders; every output says "modelled".
- Evidence: `ml/energy/drive_power.py`, `battery.py`, `scripts/sim_battery.py`.

## 10. ΔV (speed loss)

- **What:** ΔV = target speed − real speed, per 2.5 m. The simulator gives the true speed, so ΔV is measured exactly.
- **Why it is not used now:**
  1. The speed controller (closed loop, with braking) holds the speed: ΔV is −0.03 to −0.005 m/s (about 1 %), noise
     0.05 m/s. Nothing predicts it better than a constant.
  2. The simulated Husky (500 kg, no rolling resistance) barely feels the surface; only slope changes its speed.
- **Can we use it? Yes:**
  1. Drive at a **fixed throttle**: then terrain changes the speed (earlier: 1.33 vs 0.86 m/s on different slopes).
     In this simulator it would mostly measure slope.
  2. Keep the controller and use its **effort** (extra throttle) and **stall events** as difficulty / stall risk.
- **Real Jackal:** needs the true ground speed (drone track or GPS), because wheel odometry cannot see slip.
- **Say:** "We measure ΔV exactly, but our controller holds the speed so it is about zero. With a fixed throttle it
  becomes a terrain signal; we can run that test."

## 11. Step 7: the planner (what it decides)

For every candidate:
1. **Safety gate:** reject if slope > 15°, within 2 m of water, or within 1 m of an obstacle. Never traded off.
2. **Battery check:** reject if energy to go + energy to return home + 10 % reserve > energy left.
3. **Score:** **U = 1.0·A/100 − 0.3·T/60 − 0.5·E/10 kJ − 0.2·V/0.2**; the highest wins.

**Output:** the chosen path (solid yellow in RViz), with its predicted T, E, V, A. If nothing passes, go home.

### The weights
| Term | Weight | Typical size | Why |
|---|---|---|---|
| New area A | +1.0 | 100 m² | the goal (what we want more of) |
| Energy E | −0.5 | 10 kJ | the battery ends the mission |
| Time T | −0.3 | 60 s | matters, less than energy |
| Vibration V | −0.2 | 0.2 | wear and comfort |
| Compute C | 0.05 | 1 s | defined, **not used yet** |

- **+** = benefit, **−** = cost; each term is divided by its typical size so weights compare.
  100 m² of new area is worth the same as 33 kJ or 3.3 minutes.
- **Honest:** the weights are **design choices**, fixed in writing before testing (not tuned on results). They are
  not derived from data and no sensitivity sweep has been run yet.
- Evidence: `ml/exploration/explorer.py` (`DEFAULT_W`, `SCALE`), `results/20261015_explorer/PROTOCOL.md`.

## 12. Step 8–9: drive, measure, learn

- **Drive:** the Husky follows the chosen path (path follower with smooth throttle/brake).
- **Measure:** real time, energy (battery model on the **real** motion), vibration (IMU), new area (LiDAR map).
- **Learn:** per surface, a **time factor** and an **energy factor** = measured ÷ predicted, from a small regression
  over all legs so far, pulled towards 1.0 (as strong as about 3 legs) so one odd leg cannot swing it. Vibration per
  surface is updated too.
- **Never learned:** safety gate, weights, reserve. Stuck legs are not learned from.
- Evidence: `ml/exploration/online.py`, `results/20261016_online_learning/`.

---

## 13. Results (all numbers to know)

### A. Explorer comparison (48 offline missions: 8 starts × 2 energy allowances × 3 explorers; rules fixed before)
| Explorer | Home | Into water | Area per kJ |
|---|---|---|---|
| B1: geometry only | 4 / 16 | 11 / 16 | 68 m² |
| B3: + UAV safety gate | 4 / 16 | 0 / 16 | 71 m² |
| B4: + time/energy score + return reserve | **16 / 16** | **0 / 16** | **84 m²** |

"The UAV map keeps the robot out of the lake (B1 → B3). The resource terms bring it home (B3 → B4)." B4 gives up
about 4 % of total area to keep its reserve and finds 13 % more area per kJ. Offline, with the old ray-cast area.
Evidence: `results/20261015_explorer/`.

### B. Learning (3 starts, legs 5 and later, learning off vs on)
| | Off | On |
|---|---|---|
| Energy prediction error | 13.5 % | **5.7 %** |
| Time prediction error | 2.7 % | 2.3 % |
| Home safely, no water | 3 / 3 | 3 / 3 |

Evidence: `results/20261016_online_learning/learning.png`.

### C. Area: drone-map estimate vs LiDAR (84 drives)
| Median | Value |
|---|---|
| LiDAR area | 926 m² |
| Ray-cast estimate | 1329 m² (**1.46×**) |
| LiDAR cells inside the estimate | 100 % |

The excess is far from the track: LiDAR coverage of the estimate is 100 % at 0–3 m, 61 % at 10 m, 27 % at 14 m.
That is why the explorer now uses the LiDAR map. Evidence: `results/20261018_lidar_area_check/`.

### D. Mission with the LiDAR map (19 Oct, B4, 5 legs, learning off)
| Leg | New area pred → meas | Time error | Energy error |
|---|---|---|---|
| 1 | 445 → 523 m² | +10 % | +15 % |
| 2 | 387 → 533 m² | −3 % | +28 % |
| 3 | 308 → 344 m² | 0 % | +25 % |
| 4 | 280 → 299 m² | +1 % | +3 % |
| 5 | 263 → 359 m² | +1 % | +17 % |

131 → 2257 m² seen; home (1.0 m), 17.7 of 40 kJ, no water. Measured area is above the prediction because the LiDAR
also maps along the path; the prediction counts only the view from the goal. One mission: a working check.
Evidence: `experiments/20261019_155148_explore_B4_lidarmap_test/`, `results/20261019_live_map/`.

### E. What the simulated Husky measured (Lake, 48 drives, 362 windows of 2.5 m)
| Surface | Target | Real | ΔV | Mz | Energy (J/m) |
|---|---|---|---|---|---|
| Grass | 0.50 | 0.53 | −0.027 | 0.012 | 180 |
| Grass | 0.70 | 0.70 | −0.005 | 0.018 | 169 |
| Grass | 0.85 | 0.86 | −0.006 | 0.016 | 154 |
| Sand | 0.50 | 0.51 | −0.011 | 0.021 | 233 |
| Sand | 0.70 | 0.71 | −0.006 | 0.026 | 198 |
| Sand | 0.85 | 0.86 | −0.007 | 0.020 | 181 |

Sand vibrates more and costs more energy than grass; faster costs less energy per metre (idle power runs for less
time). Evidence: `results/20261014_sim_readings/lake/RESULTS.md`.

### F. Does the drone image predict costs better than speed? (preregistered)
| Output | Finding |
|---|---|
| Time | speed explains it; image adds nothing |
| Vibration | image helps a little (5–8 % lower error) |
| Bumpiness, tilt, obstacle distance, new area, ΔV | nothing beats a constant |
| Energy | image "helps" only by reading slope from shading (r = 0.74) |

Evidence: `results/20261015_predictor/RESULTS.md`.

---

## 14. Where DINO and ResNet18 fit (the earlier work)

**Paper reproduction (Fortin et al., ICRA 2025), September – 12 October.** Drone patch → frozen backbone (ResNet18,
DINOv2, DINOv3) → predict the robot's IMU labels (Mz vibration, Mω bumpiness, Mp power) → cost map → cheapest path.

| | Simulation (Husky) | Real Jackal |
|---|---|---|
| Drone vs robot camera | drone **+19 to +27 %** (with a gimballed camera) | **−1 %** (no reliable difference); drone better only beyond 7 m |
| Safer paths from drone maps | **−87 to −95 %** vibration; unseen field 12 / 12 drives | −17 % bumpiness (offline route choice) |
| Energy (Mp) | not available (simulated wheel energy failed physics tests) | per path 3–9 % error |
| Grass vs asphalt | — | vibration 2.2×, motor energy +60 % |

Real Jackal: 3 field sessions (26 Sep asphalt, 4 Oct grass slope, 7 Oct drone video), 887 paired drone /
robot-camera patches (SAFiR dataset), one speed (0.54 m/s).

**Backbones (real data, lower error is better):**
| Test | ResNet18 | DINOv2 | DINOv3 |
|---|---|---|---|
| Patch, same site: Mz | **0.195** | 0.207 | 0.206 |
| Whole frame, same site: Mz | 0.173 | **0.157** | 0.166 |
| New field: Mz | **0.207** | 0.274 | 0.270 |
| New field: Mω | 0.043 | 0.035 | **0.034** |

No backbone wins everywhere; models recognise the **surface type** and nothing finer (they never beat a model told
the true surface).

**Why the explorer uses segmentation, not DINO:** on our data, learned image features did not beat surface type.
So the explorer uses segmentation + IMU-measured costs per class. DINO is the way to get that segmentation on real
drone images and to catch differences within a surface type.

---

## 15. How the work was checked (research integrity)

- Test rules written and committed **before** running; scored unedited, even when they failed.
- Every result compared with **simple baselines** (constant, speed only, true surface).
- Failures kept and labelled (no-brake and shaking-brake drive sets, stuck legs, failed starts).
- Simulation vs real and modelled vs measured always stated.
- Mistakes corrected openly: "blur helps" was a data leak (train/test split by patch); the area over-count was
  measured and fixed with the LiDAR map.
- Two simulator faults found by checking the data: **no brake** (downhill 1.36 m/s regardless of target; fixed in the
  plugin → 0.55 m/s) and **a brake that shook the robot** (12 on/off switches per second, vibration 11× → smooth
  controller, about 1 switch per second).

---

## 16. Limits (say them before someone asks)

1. Simulation only for the explorer; energy modelled; one map, two surfaces, one sun angle.
2. Compute is logged but **not in the score**; no degraded modes yet (low battery, high load).
3. Weights are design choices; no sensitivity sweep yet.
4. B1/B3/B4 compared offline with the old area estimate; the LiDAR-map version has one mission so far.
5. ΔV measured, not predicted; tip-over only through max slope.
6. Segmentation is colour rules (simulation only).
7. No exploration run on the real Jackal yet.

## 17. Next steps

1. Compare drone-map estimate vs LiDAR map on the same starts (area really covered, energy, safety).
2. ΔV test with a fixed throttle on the 8 Lake lanes.
3. Weight sensitivity sweep: does B4 still win with other weights?
4. Compute in the score + degraded modes.
5. Real Jackal: drone video at 2–3 speeds; then supervised exploration (a person approves every motion).

---

## 18. Likely questions and short answers

**About the method**
- *How does the UAV image get into the model?* As maps: segmentation gives the surface per cell, the depth image
  gives height and slope. The model reads surface and slope under each 2.5 m segment of the path.
- *What is the reference trajectory?* The path x (Dijkstra shortest safe route to a frontier goal) and the speed ẋ
  (0.7 m/s).
- *Why 2.5 m segments?* Each piece gets its own surface and slope; 2.5 m is also the IMU measurement window, so
  predictions and measurements compare piece by piece.
- *Why do you need the robot's pose, energy and LiDAR?* Pose = where paths start; energy used = whether the path
  plus the trip home still fits; LiDAR map = what is already seen (frontiers, new area).
- *What does the model output? What does the planner output?* Model: time, energy, vibration, new area, risk per
  path. Planner: one chosen path (or go home).
- *Why are some weights positive and some negative?* Positive = what we want more of (area); negative = costs (time,
  energy, vibration).
- *Where do the weights come from?* Design choices fixed before testing; a sensitivity sweep is the next check.
- *How do you know the model predicts correctly?* We drive the chosen path and compare: time within 0–10 %, energy
  3–28 % over-predicted without learning, 13.5 → 5.7 % error with learning; area measured by the LiDAR.

**About the data and results**
- *Is this a real-robot result?* No, the explorer is the simulated Husky with modelled energy. The real Jackal work is
  the paper reproduction and the SAFiR dataset.
- *Why not DINO / ResNet18 in the explorer?* On our data they did not beat surface type; segmentation with
  IMU-measured costs gives the same information, simpler and explainable.
- *Where is ΔV?* Measured, about zero because the controller holds the speed; a fixed-throttle test makes it useful.
- *How is energy "measured" in simulation?* The battery model applied to the robot's real driven motion; the
  simulator has no battery.
- *How do you know the elevation map is right?* Compared with the robot's real height on 8 lanes: 4.4–7.9 cm.
- *Why did B1 and B3 not get home?* No energy model: they spend the allowance and then try to return.
- *How is discovered area counted?* From the LiDAR map built while driving (0.5 m cells with a LiDAR return within
  15 m); the older ray-cast estimate over-counted by 46 %.
- *Why not reinforcement learning?* It needs thousands of runs (one leg takes about a minute), is hard to explain and
  hard to keep safe. We use online fitting; safety stays fixed.
- *Could this be SLAM?* The LiDAR map is the mapping part of SLAM. In simulation the pose is exact; on the Jackal,
  slam_toolbox or GPS + odometry would supply it.
- *Why is the drone map available before driving?* It is made from the drone survey and saved as `world.npz`; the
  LiDAR map is the only layer that grows while driving.

---

## 19. Glossary

| Term | Meaning |
|---|---|
| Frontier | border between seen and unseen ground; a candidate place to go |
| Reference trajectory | path x + speed ẋ the robot is asked to follow |
| Segment | 2.5 m piece of a path |
| Mz | vertical vibration from the IMU per 2.5 m |
| Mω | bumpiness: roll and pitch rates |
| ΔV | target speed − real speed |
| Risk gate | hard safety rules (slope, water, obstacle) |
| Return reserve | energy kept to come home, + 10 % |
| Utility U | score: area minus time, energy and vibration costs |
| Dijkstra | shortest-path search on the grid |
| Occupancy grid | map of unknown / free / obstacle cells (as in Nav2) |
| Segmentation | giving each cell a class (water, sand, grass, tree) |
| Preregistered | test rules written before running |
| Baseline | simple predictor (constant, speed only) a model must beat |

## 20. Demo commands

```bash
rae clean --yes
rae sim start --ue 54 --map /Game/Brushify/Maps/Forest/Lake_Showcase   # wait for READY
rae status
rae rviz start --height        # 3D LiDAR + terrain, Husky and drone
rae explore rviz               # mission view
rae dashboard                  # live readings: http://localhost:8765
rae explore --policy B4 --budget-kj 40 --area east --max-legs 5 --learn --place-ne -0.1 100.0 --tag demo
```

Presentations: `docs/reports/presentations/` (Model Input/Output 20 Oct, How It Works, Input to Output, Final).
