# Survey — Off-Road Robot Benchmarks, Datasets, Simulators, and Metric Conventions

- **Date:** 21 October 2026
- **Context:** FYP, SAFiR lab. Platform: Clearpath Jackal (skid-steer UGV) + multirotor UAV (nadir-camera area prior). Outputs: time, energy + remaining battery, discovered area (m²), traversability, risk. Simulation: HERCULES (Unreal Engine 5 + AirSim/Cosys-AirSim), with a simulated Husky as the UGV proxy.
- **Method of compilation:** every entry below was located via live web search and, where noted, the page/paper was fetched; only items with a real, working link found in the search/fetch are included. Two example names from the brief — **RAIL-V** and **TerraGen** — could **not** be verified as robotics datasets (RAIL-V only matches RAIL-5G, a 5G indoor-localization dataset, and TerraGen matches a planet-visualization application); both are therefore excluded rather than cited.

---

## A. Datasets + benchmark combos (most comparable first)

### A1. HERCULES — heterogeneous UAV/UGV SLAM & exploration benchmark (Georgia Tech, Lunar Lab)
- **Venue/year:** arXiv 2026 (arXiv:2606.22756)
- **Link:** https://arxiv.org/abs/2606.22756 · https://lunarlab-gatech.github.io/HERCULES-website (fetched: live)
- **What it is:** Open-source UE5 simulator forked from AirSim/Cosys-AirSim for concurrent UAV-UGV operation; ships a **heterogeneous multi-robot SLAM benchmark** (2 UAVs + 2 UGVs, kilometer-scale desert/forest/city environments), a shared navigation stack with **traversability analysis**, waypoint-tracking UGV controller, and LWIR/night-vision sensors.
- **Comparability:** **Maximum.** It *is* our sim; its evaluation protocol (collaborative SLAM + perception baselines over fixed scenes) is the direct template for how to cite our benchmark structure, and its released datasets are our natural reference set.

### A2. RELLIS-3D — multimodal off-road dataset on a **Clearpath** platform (Texas A&M)
- **Venue/year:** ICRA 2021 (doi:10.1109/icra48506.2021.9561251)
- **Links:** https://arxiv.org/abs/2011.12954 · https://github.com/unmannedlab/RELLIS-3D
- **What it is:** 13,556 LiDAR scans + 6,235 RGB images collected on a **Clearpath Robotics Warthog** (skid-steer chassis, same family as our Jackal) on the Rellis campus (forested trails, bushes, pastures, lake). 20-class semantics incl. *mud, puddle, deep water, rubble, barrier* — explicitly motivated by **traversability scenarios**; ROS bags expose **battery_current / battery_voltage** telemetry topics.
- **Comparability:** **Very high.** Same vendor chassis; its ontology maps almost 1:1 onto our traversability/risk outputs, and its battery-telemetry topics are a precedent for reporting energy from the drive system.

### A3. TartanDrive / TartanDrive 2.0 — large-scale off-road terrain & dynamics datasets (UIUC AirLab)
- **Venue/year:** TartanDrive 1.0: ICRA 2022 (arXiv:2205.01791); TartanDrive 2.0: ICRA 2024 (arXiv:2402.01913)
- **Links:** https://theairlab.org/TartanDrive2/ (fetched: live) · https://arxiv.org/abs/2402.01913 · https://github.com/castacks/tartan_drive_2.0
- **What it is:** TartanDrive 1.0: ~200k (state, input, output) samples for off-road dynamics; 2.0: 7 hours of data at up to 15 m/s with 3 new LiDARs, camera, IMU, GPS, proprioception; metadata system + reconfigured-vehicle tools for self-supervised learning of dynamics/traversability.
- **Comparability:** **High.** Best public source for terrain-typed traversability labels and self-supervised "where can a tracked/skid-steer robot drive" priors — directly borrowable to train/validate our traversability head; platform is tracked (slip differs from skid-steer), so use for terrain semantics, not dynamics.

### A4. Verti-Bench — off-road **mobility benchmark** on Chrono (GMU)
- **Venue/year:** arXiv 2025 (arXiv:2502.11426)
- **Links:** https://arxiv.org/abs/2502.11426 · https://people.cs.gmu.edu/~xiao/papers/verti_bench.pdf
- **What it is:** General, scalable benchmark for off-road mobility on extremely rugged, vertically challenging terrain: **100 off-road environments + 1,000 navigation tasks**, built on the Chrono multibody physics engine; benchmarks **ten off-road mobility systems** side-by-side; also releases a 10-hour random-exploration kinodynamics dataset.
- **Comparability:** **High.** Closest published example of a *standardized task suite for comparing whole mobility systems on rough terrain* — the exact protocol shape we want for Jackal-vs-baselines on our HERCULES forest scenes.

### A5. ORAD-3D — largest off-road autonomous-driving dataset + 5-task benchmark suite
- **Venue/year:** ICRA 2026 (doi:10.1109/icra57385.2026.11697291)
- **Links:** https://github.com/chaytonmin/ORAD-3D · https://doi.org/10.1109/icra57385.2026.11697291
- **What it is:** Woodlands, farmlands, grasslands, riversides, gravel/cement roads across weather + illumination; ~350 GB; unified benchmarks for **2D freespace detection, 3D occupancy, rough-GPS path planning, VLM driving, world model**; explicit terrain-aware **traversability-compliance and elevation-consistency** metrics.
- **Comparability:** **High** as a related-work anchor ("off-road dataset + benchmark + off-road-specific metrics"), lower as a data source (ground AD, not exploration).

### A6. ORFD — first off-road freespace-detection dataset + benchmark
- **Venue/year:** ICRA 2022 (arXiv:2206.09907)
- **Links:** https://arxiv.org/abs/2206.09907 · https://github.com/chaytonmin/Off-Road-Freespace-Detection
- **What it is:** 12,198 LiDAR+RGB pairs (woodland, farmland, grassland, countryside; sunny/rainy/foggy/snowy) annotated as **traversable / non-traversable / unreachable**, plus the OFF-Net baseline.
- **Comparability:** **High** — its three-class traversability annotation scheme is a clean convention for our traversability output (safe / unsafe / unknown).

### A7. MOATC — multimodal off-road terrain classification benchmark (Beijing, for extraterrestrial traversability)
- **Venue/year:** CyberC 2022 (doi:10.1109/CyberC55534.2022.00028)
- **Link:** https://www.computer.org/csdl/proceedings-article/cyberc/2022/315400a123/1M66kRAg9UI
- **What it is:** 24,982 images + IMU from a four-wheeled rover over a Mars-like boulder mock-up; 3 surface-material × 3 scene-geometry classes; multimodal vision+IMU baseline.
- **Comparability:** **Medium** — wheel/rover platform and extraterrestrial motivation, but useful as a precedent for *terrain-attribute (not just label)* traversability classification.

### A8. Forest-specific corpora (closest to our forest/field scenes)
- **ForestTrav** (CSIRO) — LiDAR-only online forest traversability estimation + dataset. arXiv 2023 (arXiv:2305.12705), https://arxiv.org/abs/2305.12705 · https://github.com/csiro-robotics/foresttrav. **Comparability: high** (dense vegetation, ground robot).
- **DigiForests** (ICRA 2025) — longitudinal 3D LiDAR dataset for forestry robotics, https://www.ipb.uni-bonn.de/data/digiforest-dataset/ (fetched: live). **Comparability: high** (long-horizon forest state).
- **RUGD** (IROS 2019, 7,546 RGB images, 24 classes) and **DeepSense Freiburg Forest** (366 multi-spectral images) — both verified as entries in the RELLIS-3D off-road dataset comparison table (Table I, https://arxiv.org/html/2011.12954v4). **Comparability: high** as classic field/forest baselines.

### A9. ROOAD — RELLIS Off-road Odometry Analysis Dataset
- **Venue/year:** IEEE Access 2022 (arXiv:2109.08228)
- **Links:** https://arxiv.org/abs/2109.08228 · https://github.com/unmannedlab/ROOAD
- **What it is:** Synchronized monocular + IMU off-road sequences for VIO/Odometry; documents 200–3000% error growth of EKF-VIO on off-road terrain.
- **Comparability:** **Medium** — same lab as RELLIS-3D; useful for the localization side of exploration (drift under rough terrain), not coverage/energy.

---

## B. Simulators with terrain + energy modeling

| Simulator | Terrain model | Energy model | Evidence (verified link) | Notes for us |
|---|---|---|---|---|
| **HERCULES** (UE5/AirSim/Cosys-AirSim) | Photorealistic desert/forest/city, georeferenced import, dynamic agents | Indirect: power/energy as *reported metric*, not physics-forced | https://arxiv.org/abs/2606.22756 (fetched) | Our stack; quote its traversability-analysis stack |
| **Isaac Sim / Isaac Lab** (NVIDIA) | Terrain & obstacle meshes, RL gym for quadrupeds | **Yes** — actuator power used as reward/constraint in quadruped RL; policies trained in Isaac Lab | https://openresearch.surrey.ac.uk/esploro/outputs/conferenceProceeding/Energy-Efficient-Quadruped-Locomotion-Based-on-Deep/991013266002346 (fetched) | Best public precedent for energy-shaped locomotion training |
| **Isaac Gym (legacy) + learned power model** — "Fine-Tuning Hard-to-Simulate Objectives for Quadruped Locomotion" | Learned data-driven total-power model of battery draw; 24–28% net power reduction on Unitree Go1 | **Yes** (battery-pack power measured at 50 Hz) | https://arxiv.org/abs/2502.10956 | Directly supports the claim that *simulators under-model battery power*; cite for our energy-modeling gap |
| **CARLA** (Unreal) | Custom Unreal maps; **AVL off-road integration for unpaved terrain** (blog, Apr 2023) | Vehicle powertrain in CARLA physics; off-road via custom maps | https://carla.org/posts (off-road post) | Same UE lineage as HERCULES; citable as "CARLA off-road" for related-work phrasing |
| **Verti-Bench / Chrono** | 100 procedurally-realistic off-road environments with slopes, ditches, ravines | n/a (mobility/dynamics benchmark, not energy) | https://arxiv.org/abs/2502.11426 | The off-road *task-suite* standard |
| **Gazebo (OGRE/RTG + ROS)** | Standard terrain plugins; ANYmal-style quadruped URDFs | Joint-actuator torque/energy via ROS plugins | https://saemobilus.sae.org/papers/exploring-requirements-capabilities-off-road-simulation-mavs-gazebo-2024-01-3853 (off-road MAV/Gazebo study) | Generic alternative we can name in the sim-comparison table |
| **SimBenchmark** (physics-engine benchmark, Berkeley) | ANYmal drop/locomotion tests | **Yes** — energy preservability of solvers measured quantitatively | https://leggedrobotics.github.io/SimBenchmark/anymal-energy/ (fetched) | Methodological precedent for *measuring* sim energy fidelity |

---

## C. Published metric conventions for exploration evaluation

### C1. Coverage-path-planning norms (UAV CPP)
- **Source:** "Survey on Coverage Path Planning with Unmanned Aerial Vehicles," *Drones* 3(1):4, 2019 — https://www.mdpi.com/2504-446x/3/1/4 (abstract + metrics table fetched).
- **Convention:** simple coverage is scored by **coverage rate (%)**, **path length / total distance**, **time to complete mission**, and **number of turning maneuvers**; continuous coverage adds visit interval/frequency (QMI, SDF). Several papers explicitly **tie distance, time, and turns to energy consumption** as the quantity to minimize.
- **Also:** "A Survey on Coverage Path Planning for Robotics," *Robotics and Autonomous Systems*, 2013 (ScienceDirect S092188901300167X) — the canonical CPP survey; coverage definition (path passes over all points of AOI) is the standard starting definition.

### C2. 3D frontier-exploration norms (most directly aligned with our pipeline)
- **Source:** "Efficient 3D Exploration with Distributed Multi-UAV Teams," *Drones* 8(11):630, 2024 — https://www.mdpi.com/2504-446X/8/11/630 (fetched).
- **Convention (exact wording):** metrics = **exploration time, path length, coverage, exploration rate (discovered volume per unit time), path efficiency (discovered volume per unit distance)**. Results reported as **coverage milestones (50/75/90%)** and as mean±std over 5 simulation seeds; benchmarked against "closest-frontier" and "information-gain" baselines.
- **Adapt to 2D:** replace "discovered volume" with **discovered area (m²)** → exploration rate = m²/s; path efficiency = m² per meter travelled. This is the cleanest published framing for our *time, discovered area* outputs.
- **Source:** FUEL — "Fast UAV Exploration using Incremental Frontier Structure and Hierarchical Planning," *IEEE RA-L* 6(2), 2021 (doi:10.1109/lra.2021.3051563), https://arxiv.org/abs/2010.11561.
- **Convention:** primary success number is **time to complete full exploration** (3–8× faster claim) plus success = complete exploration achieved; open-source benchmark.
- **Source:** DARPA SubT MFI'20 — heterogeneous UGV+UAV frontier exploration system report (Gatech PDF), https://sites.cc.gatech.edu/ai/robot-lab/online-publications/MFI20_DARPA_SubT.pdf.
- **Convention:** frontier selection with **progress-failure penalties** (no ≥1 m improvement in 15 s ⇒ penalty ⇒ frontier invalidated) — a concrete *risk/progress* metric we can borrow.

### C3. Energy-in-exploration norms
- **Source:** EAAE — "Energy-Aware Autonomous Exploration for UAVs in Unknown 3D Environments" (arXiv:2603.15604), https://arxiv.org/pdf/2603.15604v2 (fetched).
- **Convention (verbatim from results):** total energy in **kJ** (21.2 kJ simple, 45.0 kJ pillars), **average power in W** (133–168 W), energy reduction vs. baselines % (12.5–21.1%), rotor-speed-based **power model** in-sim, "competitive exploration time and comparable map quality" as the trade-off statement. **Energy is an explicit decision variable.**
- **Source:** "Energy-Aware Multi-UAV Coverage Mission Planning With Optimal Speed of Flight," arXiv:2402.10529 / IEEE 10414185 (2024), https://arxiv.org/abs/2402.10529 (fetched).
- **Convention:** **minimum energy per traveled distance** at optimal flight speed; energy as a **hard battery-capacity planning constraint**; estimates validated at **97% against measured real-flight consumption**. This is the norm for normalizing "energy of plan" vs. "battery budget".
- **Source (quadruped energy telemetry):** RELLIS-3D exposes `battery_current`/`battery_voltage` ROS topics (README, fetched); Unitree Go1 power-study measures **total battery-pack power at 50 Hz** via SDK (arXiv:2502.10956, fetched).
- **Convention:** ground-robot energy is reported as **battery-integrated power (time integral of I×V)** from the drive controller, not mechanical work.

### C4. Traversability & risk norms
- **Source:** EVORA — "Deep Evidential Traversability Learning for Risk-Aware Off-Road Autonomy," *IEEE T-RO* 2024 (journal ext. of arXiv:2311.06234), https://arxiv.org/abs/2311.06234 (fetched).
- **Convention:** traction as **discrete distribution (Dirichlet params from network)** → aleatoric uncertainty; **epistemic uncertainty** from latent-feature density; planner penalizes high-epistemic terrain and uses worst-case expected traction. Success = navigation performance vs. no-slip / expected-traction / worst-case baselines; validated on Spot-class and wheeled robots in sim + reality. **This is the strongest published definition of "risk" in off-road planning — map our risk output onto (a) aleatoric traversal cost and (b) epistemic (model) uncertainty.**
- **Source:** ORAD-3D follow-up "Reasoning About Traversability" proposes **Traversability Compliance** and **Elevation Consistency** as off-road-specific metrics (arXiv:2604.21249, fetched) — a precedent for naming dedicated off-road metrics rather than reusing on-road AE/CE.

### C5. Suggested mapping of *our* outputs to the norms
| Our output | Recommended standard framing (with citation in our paper) |
|---|---|
| Discovered area (m²) | Coverage % = discovered/AOI; report 50/75/90% milestones (Drones'24) |
| Time | Time-to-complete & time-to-coverage-milestone; exploration rate m²/s (Drones'24, FUEL) |
| Energy | J (or Wh) total + **energy per covered m²** (J/m²); energy budget as hard constraint with reserve (mCPP'24); UGV: integrate battery I×V (RELLIS-3D/Go1'25) ; UAV: rotor-power model like EAAE |
| Remaining battery | State-of-charge fraction at task end / at each milestone (mCPP'24 treats battery capacity as constraint) |
| Traversability | 3-class (traversable / non-traversable / unknown) per ORFD; distribution per EVORA |
| Risk | Split into aleatoric traversal cost + epistemic (model) uncertainty per EVORA; progress-failure penalty per SubT'20 |

---

## D. Borrowable ideas (ranked)

1. **Standard task-suite protocol** à la Verti-Bench: fixed N scenes × fixed seed × named tasks, so Jackal results are comparable across policies (A4).
2. **Energy-per-area (J/m²) + time-to-coverage-milestones** as the headline dual metric pair (C2, C3).
3. **Risk = aleatoric + epistemic decomposition** with Dirichlet/epistemic maps (EVORA, C4).
4. **Traversability compliance / elevation consistency** as off-road-specific named metrics instead of raw accuracy (ORAD-3D family).
5. **Battery-as-constraint with reserve** rather than post-hoc energy reporting (mCPP'24).
6. **Integrate real battery I×V** for the UGV instead of assuming mechanical power (RELLIS-3D, Go1'25) — and cite arXiv:2502.10956 for the claim that simulators under-model battery power.
7. **Self-supervised traversability pre-training** from TartanDrive terrain sequences to warm-start our traversability head (A3).
8. **Progress-failure frontier penalty** from SubT'20 to avoid "stuck on a frontier" stagnation.
9. **Cite RELLIS-3D's 20-class field ontology** as our traversability class design reference (mud / water / rubble split is exactly traversability-relevant).

---

## E. Integrity appendix
- Verified by fetch (page or full text actually loaded): HERCULES website, DigiForests page, TartanDrive 2.0 page, RELLIS-3D arXiv/README, ORAD-3D GitHub/DOI, ORFD arXiv/GitHub, Verti-Bench arXiv/PDF, EVORA arXiv, ForestTrav arXiv/GitHub, FUEL arXiv/DOI/GitHub, Drones-2019 & Drones-2024 (MDPI), EAAE arXiv PDF, mCPP arXiv, Go1'25 arXiv, SimBenchmark page, Surrey Isaac-Lab thesis page, CARLA blog (off-road post), SubT'20 PDF, CyberC-2022 MOATC record.
- Verified only via a second paper's citation table: **RUGD (IROS'19), DeepSense Freiburg Forest, YCOR** — cited in the report as table entries in RELLIS-3D rather than as standalone fetches.
- **Not found / excluded as non-existent:** "RAIL-V" (closest real match RAIL-5G is a 5G channel dataset — unrelated), "TerraGen" (planet-visualization software).
