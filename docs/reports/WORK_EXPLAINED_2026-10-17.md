# What was done, and why — a learning guide (13–17 October 2026)

For learning the work in detail and presenting it. Each part has the same order: **what** was done, **why**, **how it
works**, **result and evidence**, and **what to say**.

Everything here is **simulation**, run in HERCULES on Unreal Engine 5.4 with the **simulated Husky**. Energy is
**modelled**, never measured. Nothing here is a Jackal result.

Interactive results page: https://claude.ai/artifact/ATZtDSv6x8vgKTqT6sArWe

---

## 0. The big picture in one minute

**Goal:** a ground robot explores off-road terrain. It should discover as much area as possible for the time,
battery energy and computing it spends, and never take an unsafe risk.

**Idea:**
- A drone photographs the area from above.
- From that picture and a planned path, a model **predicts** what driving the path will cost:
  - time and energy;
  - new area seen;
  - vibration;
  - risk.
- The explorer uses these predictions to choose where to go next. It keeps enough battery to come home.

```
drone photo + planned path (x, speed)  →  model f  →  time, energy, new area, vibration, risk
                                                         ↓
                    frontier explorer: score every candidate, reject unsafe ones, keep a return reserve
                                                         ↓
                    drive the chosen path → measure what really happened → learn → better next prediction
```

**What we built and tested, in order:**
1. A clean simulator setup.
2. A simulated battery.
3. Careful driving readings, after fixing two simulator faults.
4. A predictor study.
5. The explorer, compared offline.
6. A live tool to watch it in RViz.
7. Online learning, so the predictions improve with every leg.

---

## 1. The project direction (decision D-017, 13 Oct)

- **What:** the documentation was switched back to the internship project, **resource-aware exploration**. The
  earlier paper-reproduction work (Fortin et al., ICRA 2025, ResNet18 vs DINOv2/DINOv3) became one **component**:
  the aerial terrain prior.
- **Why:**
  - The supervisor's input/output list describes a model for planning: inputs are the drone view and a reference
    trajectory; outputs are time, energy, area, traversability and risk.
  - That is exactly what an explorer needs to score its options.
- **Evidence:** `docs/status/DECISIONS.md` (D-017), `docs/plans/RESEARCH_SCOPE.md`,
  flowchart `docs/diagrams/11_supervisor_io_flow.png`.
- **Say:** "The paper work is not thrown away. It became the aerial-prior part of a bigger system that decides
  where the robot should explore."

## 2. Cleaning the simulator setup (13–14 Oct)

| What | Why | Evidence |
|---|---|---|
| Removed UE 5.2 (57 GB) and its zip (21 GB) | Unused, and the disk was full (17 GB free) | `docs/knowledge_base/tooling.md` |
| Made `HERCULES54` a standalone repository, rebuilt its ROS bridge, and pointed every script at it; then removed the old checkout | `HERCULES54` depended on the old checkout's git history and ROS bridge | Live check: simulator READY, bridge topics at 1.6 Hz |
| Fixed the Fab download crash (`VK_ERROR_DEVICE_LOST`) by starting the editor with `r.Vulkan.KeepSwapChain=0` | When a download starts, Unreal rebuilds the progress-window surface every frame; with the NVIDIA 595 driver, reusing the old surface hung the GPU | `docs/knowledge_base/simulator.md`; Brushify downloaded (588 files) |

**How the crash was found:**
1. Four hypotheses were ruled out one by one: resume data, asset version, the browser's GPU use, display events.
2. Verbose Vulkan logging then showed the window surface being rebuilt on every frame just before the hang.

**Say:** "Debugging was evidence-based: one hypothesis at a time, each confirmed or rejected from the logs."

## 3. Two robots: never mix them

- **Real robot:** Jackal (`docs/field/JACKAL_REFERENCE.md`).
- **Simulation robot:** Husky (`docs/reference/HUSKY_SIM_REFERENCE.md`).

| | Real Husky A200 (manufacturer) | Simulated Husky (what HERCULES actually does) |
|---|---|---|
| Mass | 50 kg | **500 kg** |
| Top speed | 1.0 m/s | **0.85 m/s** (engine limit in the simulator) |
| Wheels | 0.165 m, skid-steer | 0.15 m, rear-wheel drive, steering by a twist on the body |
| Battery | 24 V, 20 Ah lead-acid (≈ 480 Wh), 3 h typical | **none**: we model it (section 4) |

**Say:** "Simulation numbers describe the simulated Husky, not the Jackal. To use the method on the Jackal, we must
collect real Jackal data."

## 4. The simulated battery (14 Oct)

- **Why:** the simulator has no battery. Its own wheel-energy counters failed physics checks earlier (a 500 kg
  vehicle with no rolling resistance, where turning costs nothing).
- **How it works:** `ml/energy/drive_power.py` + `ml/energy/battery.py` + `scripts/sim_battery.py`.
  - From the simulated motion we take speed **v**, acceleration **a**, slope angle **θ** and turning rate **ω**.
  - Mechanical power:
    **P = v·(m·g·Crr·cosθ + m·g·sinθ + m·a) + μ·m·g·L/4·|ω|**
    - **m·g·Crr·cosθ:** rolling resistance. Crr depends on the surface: grass 0.075, sand 0.12, asphalt 0.015,
      from published ranges.
    - **m·g·sinθ:** climbing.
    - **m·a:** accelerating.
    - **μ·m·g·L/4·|ω|:** skid-steer turning, which scrubs the tyres sideways.
  - Battery power = idle 60 W + P / efficiency 0.5. The voltage follows a lead-acid table, with internal-resistance
    losses, and state of charge drops as current is drawn.
  - The real A200 numbers are used: 50 kg, 0.512 m wheelbase.
- **Check:** at about 0.9 m/s, about 87–166 W depending on surface. The A200's "3 hours on 480 Wh" means about 160 W
  average, so the model is in the right range.
- **Honest labels:**
  - Every output says `"status": "modelled"`.
  - The efficiency, internal resistance and voltage table are placeholders.
  - Energy depends on the surface table **we** chose, so a model that "predicts" it from images is not terrain
    evidence.
- **Say:** "A physics-based battery model on top of the simulated motion, with real Husky specs, clearly labelled as
  modelled."

## 5. Measuring the computer too

`scripts/monitoring/resource_logger.py` logs CPU, RAM, GPU use, GPU memory, temperatures and GPU power once per
second during every drive set and mission. It is the start of milestone R1, the resource monitor.

## 6. Taking the readings (Phase A/B, 14–15 Oct)

### 6.1 Choosing the map
- **Woodland was rejected:** at 5 survey points the drone saw only treetops and fog, never the ground the robot
  drives on.
- **Lake_Showcase was chosen:** open grass slopes, a sandy beach and a lake.

**Say:** "The drone must see the ground the robot drives on, or the aerial input means nothing."

### 6.2 Survey, surface map, lanes
1. The drone photographed the area from 80 m at 5 points (`experiments/20261014_lake_survey/`).
2. The **surface map** classifies each pixel as water, sand, grass or tree. Water and sand come from colour; trees
   come from the depth image.
   - The depth image treats the lake as flat free ground, so **water had to be masked**.
   - You checked and approved the map.
3. Eight straight 25–28 m lanes:
   - 6 come from the route search (clear of obstacles, at least 3 m from water);
   - 2 run along the beach (all sand).

### 6.3 Driving: 3 speeds × 2 repeats × 8 lanes = 48 drives
Each drive records IMU, pose, LiDAR, drone images and the computer load. It is checked automatically: speed, IMU
rate, drone in view, and the robot in the frame.

### 6.4 Two simulator faults found by checking the data (the most important lesson)

**Fault 1: no brake.**

| | |
|---|---|
| Symptom | Targets 0.5 / 0.7 / 0.85 m/s were reached only uphill. On flat and downhill lanes the robot ran at 0.94–1.38 m/s whatever the target. |
| Cause | The plugin always set the brake to 0. |
| Fix | We changed one function in the plugin (`HERCULES54` branch `api-brake`), rebuilt it, and added braking to the controller. |
| Proof | Downhill 1.36 → 0.55 m/s. |

**Fault 2: the brake shook the robot.**

| | |
|---|---|
| Symptom | With the first brake, vibration (Mz) at 0.5–0.7 m/s was **11× higher** than without braking (same lane, same speed: 0.149 vs 0.0135). |
| Cause | The controller switched the brake on and off about 12 times per second. |
| Fix | A **smooth controller** (`--smooth-brake`): one command whose positive part is throttle and negative part is brake, both filtered. |
| Proof | About 1 switch per second, and vibration back to normal. |

**Also fixed:** "sand" was missing from the battery table, so sand used a default value. It was added, with a test.

**Say:** "A green exit code is not a valid result. Only by looking at the numbers did we find that the speed was not
held and that the brake was shaking the robot. Both runs are kept as records; neither was hidden."

### 6.5 What the final readings show (`results/20261014_sim_readings/lake/RESULTS.md`)
- **Data:** 48 drives, 515 segments of 2.5 m. Speed held: 0.50–0.54 / 0.70–0.71 / 0.85–0.86 m/s.
- **Vibration:** sand shakes more than grass (Mz 0.020–0.026 vs 0.012–0.018), with a large spread.
- **Energy:** uphill costs the most. Faster costs less per metre, because idle power runs for less time.
- **Kept and flagged:** 3 drives where the wheels slipped uphill at 0.5 m/s.

## 7. The predictor (Phase C, 15 Oct) — does the drone image help?

- **Question:** given the drone patch under a 2.5 m segment and the planned speed, can we predict that segment's
  outputs better than from speed alone?
- **How:**
  1. Cut a 4 m patch from the **pre-drive** survey photo for every segment, rotated so the direction of travel is up.
  2. Turn it into numbers with frozen DINOv2 and ResNet18 networks, on the GPU.
  3. Reduce those to 16 components and fit a ridge regression together with speed.
- **Fair comparison:**
  - Baselines: constant, speed-only, and a surface oracle (the true surface label).
  - Tested on **lanes and areas never seen in training**: leave one lane out, leave one area out.
  - Confidence intervals by resampling whole drives.
  - Rules written down **before** fitting (`results/20261015_predictor/PROTOCOL.md`).
- **Result** (`results/20261015_predictor/RESULTS.md`):

  | Output | Finding |
  |---|---|
  | Time | Speed explains it; the image adds nothing. |
  | Vibration | The image helps a little (5–8 % lower error). |
  | Bumpiness, tilt, obstacle distance, new area | Nothing beats the constant. |
  | Energy | The image helps, but only by **reading slope from shading**: sunlit patches are the uphill lanes (brightness vs slope r = 0.74). |

  Slope from shading only works for this sun angle.
- **Say:** "On this map the drone image adds little beyond speed and slope. We checked why it seemed to help and
  found a confound."

## 8. The explorer (Phase D, 15 Oct)

### 8.1 The world map
`results/20261015_explorer/world.npz` holds surface classes plus an **elevation map** made from the drone's depth
image, with trees filtered out.
- **Validated:** along every driven lane, map height vs the robot's real height has an error of only 4–8 cm.

### 8.2 How one decision works (`ml/exploration/`)
1. **Discovered area:** cells the robot's 15 m sensor has seen so far, with tree cells blocking the view.
2. **Frontiers:** edges between seen and unseen ground. Each frontier cluster is a candidate goal.
3. **Path** to each candidate: shortest route over drivable cells.
4. **Predicted outputs** of each path, segment by segment:
   - time = length / speed;
   - energy from the battery model with that segment's slope and surface;
   - vibration from the surface table;
   - risk: steepest slope and closest obstacle or water;
   - new area: what would be seen from the goal.
5. **Hard risk gate:** reject any path with slope > 15°, closer than 2 m to water, or closer than 1 m to an
   obstacle. **Never traded off against score.**
6. **Battery check (B4):** energy to go + energy to come home + 10 % reserve ≤ energy left. Otherwise reject.
7. **Score (B4):** U = 1.0·A/100 − 0.3·T/60 − 0.5·E/10 kJ − 0.2·V/0.2. Pick the highest.

### 8.3 Three explorers, each adding one capability
- **B1:** geometry only. It sees obstacles, **but the lake looks like flat ground**.
- **B3:** B1 + the aerial risk gate (water, slope, clearance from the drone map).
- **B4:** B3 + the time/energy/vibration score + the return reserve.

### 8.4 Offline comparison (48 simulated missions: 8 starts × 2 energy allowances × 3 explorers)

Rules were written before running (`results/20261015_explorer/PROTOCOL.md`).

| | Gets home | Drives into water | Area per kJ |
|---|---|---|---|
| B1 | 4/16 | **11/16** | 68 |
| B3 | 4/16 | 0 | 71 |
| B4 | **16/16** | 0 | **84** |

- **Say:** "The aerial map is what keeps the robot out of the lake. The resource terms are what bring it home. B4
  gives up about 4 % of total area to always keep its reserve, and finds 13 % more area per unit of energy."
- **Figure:** `results/20261015_explorer/fig_paths_L8_60kJ.png`.

## 9. Watching it live (`rae explore`, 15 Oct)

- `rae explore rviz` opens the view. `rae explore --policy B4 --budget-kj 40 --step` drives in the simulator.
- **In RViz:**
  - the map;
  - the discovered area;
  - every candidate with its path, coloured by score (grey = rejected, with the reason);
  - the chosen path (thick yellow);
  - the robot and its track;
  - battery and area text.
- **Input sheet** (an image panel, also saved per decision):
  - the path on the drone photo;
  - for each 2.5 m segment: the drone patch, surface, slope and speed;
  - per-segment predicted time, energy and vibration;
  - totals, the risk gate, the battery check and the score broken into its parts.
- **Note:** the drone view enters the explorer through the surface and elevation maps. The DINO image model is not
  used, because section 7 showed it adds almost nothing.

## 10. Learning from every run (16–17 Oct)

- **What:** after every driven leg, compare predicted with measured time and energy, and update the model.
- **What is learned** (`ml/exploration/online.py`):
  - per surface, a **time factor** and an **energy factor** (measured / predicted);
  - the average **vibration**.
- **How the factors are updated:**
  - A small regression over all legs so far, pulled towards 1.0 (the starting model).
  - The pull is as strong as about 3 legs of evidence, so one odd leg cannot swing the model.
  - Different surface mixes let sand and grass separate.
- **Never learned:** the risk gate, the score weights and the reserve. Safety stays fixed.
- **Not learned from:** stuck legs.
- **Test:** 3 starts × learning OFF/ON, rules written before running.

  | Legs 5+ | OFF | ON |
  |---|---|---|
  | Energy prediction error | 13.5 % | **5.7 %** |
  | Time prediction error | 2.7 % | 2.3 % |
  | Home safely, no water | 3/3 | 3/3 |

  - The fixed model over-predicted energy by about 10 %; the learned energy factors settled at 0.82–0.94.
  - Chart: `results/20261016_online_learning/learning.png`.
- **Honest limits:**
  - One run per start.
  - The energy "truth" is the battery model on the **real** motion, so learning fixes the planner's simplifications
    (constant speed, no turning cost, grid path), not the battery model.
- **Say:** "This is self-supervised learning from the robot's own driving, not reinforcement learning. It is
  explainable, it is safe, and it halved the energy prediction error after a few legs."

## 11. Record keeping and research integrity

- **Every mission folder** (`experiments/*_explore_B4_*`) has:
  - a screen video and a screenshot per decision;
  - a drone video per leg and the input sheets;
  - a resource log;
  - `RUN_RECORD.md` (date, commit, settings, time, area, energy, CPU/GPU/RAM/temperature, success, and predicted vs
    measured per leg).
- The best files for the talk are listed in `results/20261016_online_learning/media/INDEX.md`.
- **Integrity practices you can present:**
  - test rules written and committed before running;
  - every result compared with simple baselines;
  - failures kept and labelled: no-brake set, chatter set, failed placements, stuck legs;
  - simulation vs real, and modelled vs measured, always stated.

## 12. What is still open (say it before someone asks)

1. **Compute cost:** the score formula lists a compute term (C), but the B4 code does not use it yet. Compute is
   logged, not used in decisions.
2. **Discovered area:** a ray-cast estimate on the map, not yet checked against the real LiDAR returns.
3. **Not run:** B2 (local traversability only) and degraded modes (behaviour on low battery or high compute load).
4. **Live comparison:** B1/B3/B4 were compared offline only. Live driving was done for B4 and online learning.
5. **Scope:** one simulated map, one sun angle, two surfaces; modelled energy; a simplified simulated Husky (500 kg,
   no rolling resistance).
6. **Jackal:** no real-robot result in this part. The next step for real data is a Jackal field session with drone
   video at 2–3 speeds (`docs/plans/FIELD_SESSION4_PROTOCOL_2026-10-14.md`).

## 13. Suggested presentation (10–12 slides)

| Slide | Content | Figure / file |
|---|---|---|
| 1 | Goal and the supervisor's I/O model | `docs/diagrams/11_supervisor_io_flow.png` |
| 2 | Setup: HERCULES, simulated Husky vs Jackal, Lake map | Husky table (section 3), survey photo |
| 3 | The battery model | Formula (section 4) |
| 4 | Readings and verification: no brake → fixed; chatter → fixed | Results page, verification charts |
| 5 | What the readings show | Results page, readings charts |
| 6 | Predictor: speed explains time; the image reads slope from shading | Results page, predictor and shading charts |
| 7 | How the explorer decides (gate, battery check, score) | An input sheet, `inputs_decKK.png` |
| 8 | B1 vs B3 vs B4 | `fig_paths_L8_60kJ.png` + table |
| 9 | Live demo | `screen.mp4` from a mission |
| 10 | Learning from every run | `learning.png` + table |
| 11 | Integrity and limits | Section 11 and section 12 |
| 12 | Next steps | Jackal session, LiDAR area check, compute term, degraded modes |

## 14. Likely questions and short answers

- **"Is this a real-robot result?"** No. It is the simulated Husky with modelled energy. The method is ready to run
  on Jackal data.
- **"Why not reinforcement learning?"**
  - It needs thousands of runs; one leg takes about a minute in this simulator.
  - It is harder to explain and harder to keep safe.
  - We use online fitting instead, and safety stays fixed.
- **"Does the drone image predict terrain cost?"**
  - Only a little on this map, and mostly through slope shading.
  - The drone map's real value here is safety: water and slopes.
- **"Why is time so easy to predict?"** After the brake fix the controller holds the speed, so time is
  length / speed.
- **"How do you know the elevation map is right?"** We compared it with the robot's real height on 8 lanes: 4–8 cm
  error.
- **"Why did B1 and B3 not get home?"** They have no energy model. They spend the allowance and then try to return.
- **"How is energy 'measured' in simulation?"** It is the battery model applied to the robot's real driven motion.
  It is modelled, not measured; the simulator has no battery.

## 15. Glossary

| Term | Meaning |
|---|---|
| Frontier | The border between explored and unexplored ground; a candidate place to go next. |
| Mz | Vibration: ln(1 + band power of vertical acceleration), per 2.5 m. |
| Mω | Bumpiness: roll and pitch rates. |
| DEM | Elevation map (ground height per cell). |
| Ridge regression | A linear fit pulled towards a default, so it doesn't overreact to little data. |
| Leave-one-lane-out | Train on 7 lanes, test on the unseen 8th, repeated for every lane. |
| Bootstrap CI | A confidence range from re-sampling whole drives many times. |
| Oracle | A baseline given the true surface label, which a real planner would not have. |
| Return reserve | Energy kept back so the robot can always get home, plus 10 %. |
| Preregistered protocol | Test rules written and committed before the test runs. |
