# Aerial Priors for Ground-Robot Terrain Traversability — Literature Survey

Date: 2026-10-21
Project: Resource-Aware Off-Road Robotic Exploration Using Aerial Traversability Priors
Scope: (a) UAV/drone vision predicting ground-robot terrain cost/traversability (cross-embodiment); (b) self-supervised terrain awareness where the robot's own IMU/joint/energy signals label the terrain; (c) deep-learning traversability prediction / learned cost maps for off-road UGVs and quadrupeds; (d) cross-modal / cross-view terrain understanding informing path planning.

**Integrity note:** every paper below was verified by fetching its abstract page (arXiv abs page, PMLR page, IEEE Xplore record, or MDPI/Sensors page) during this survey, or by a web_search snippet that quoted the abstract verbatim. Only those sources are cited.

---

## Our fixed contract (what we benchmark against)

Inputs: UAV nadir aerial image · fixed robot kinodynamics · fixed sensor suite · trajectory reference.
Outputs: traversal time · energy + remaining battery · discovered area · traversability (IMU vibration + ΔV) · risk (LiDAR d_min + gyro tip-over). Downstream: frontier ranking for exploration.

The literature splits into three neighborhoods:
1. **The Laval/Norlab line** (HDIF ICRA 2023 → Fortin ICRA 2025): proprioception as self-supervision, then swapping the front camera for a hovering drone. Fortin 2025 is the closest published work to our contract.
2. **Proprioception-labeled cost maps** (ScaTE, COTRATE, RCA, Zhu 2024, Eder & Steinbauer-Wagner, FLINT, CAMEL): different label constructions (IMU bandpower, VaR from acceleration windows, proprioceptive experience regression, ride-comfort PMI, energy+velocity) — all directly reusable definitions of our "traversability = IMU vibration + ΔV" and "energy" heads.
3. **Aerial-to-ground cooperative perception** (Li et al. 2022, GLIDE, Garzón 2013, SwarmDiffusion/EmbodiedDiffusion): the drone's image is fed to the ground robot's map/planner — the architectural pattern we need, though none predict *ground-robot physical consequences* from aerial imagery with a kinematics-conditioned model.

**Gap (our claim space):** no verified paper conditions a terrain model on (fixed robot kinematics + fixed sensors + trajectory reference) while predicting the *resource consequences* (time, energy/remaining battery) together with traversability and risk from a *nadir aerial image*, and uses all of that to rank exploration frontiers. Fortin 2025 comes closest but only predicts vibration/bumpiness/power from aerial images without kinematics conditioning, without battery/time decomposition, without a risk head, and without frontier ranking.

---

## (a) UAV/drone vision → ground-robot terrain cost or traversability

### A1. UAV-Assisted Self-Supervised Terrain Awareness for Off-Road Navigation  ⚑ closest match
- **Authors (first 3):** Jean-Michel Fortin, Olivier Gamache, William Fecteau (et al.: Effie Daum, William Larrivée-Hardy, François Pomerleau, Philippe Giguère — Université Laval / NorLab)
- **Venue/Year:** IEEE ICRA 2025
- **Links:** https://arxiv.org/abs/2409.18253 · https://doi.org/10.1109/ICRA55743.2025.11128050 · https://norlab.ulaval.ca/publications/uav-assisted-terrain-awareness/
- **Method:** Hovering drone flies above a driving UGV; aerial (top-down, terrain-aligned via RTK GNSS) and onboard (first-person) images are captured simultaneously while the UGV samples the terrain. A simple predictor is trained **self-supervised** on IMU/proprioception labels (vibration, bumpiness, energy/power) — no human annotation. Trains one network per viewpoint and compares. 2.8 km forest dataset: 13,484 ground images, 12,935 aerial images.
- **Key results:** drone imagery improves terrain-property prediction by **21.37% overall and 37.35% in high vegetation** vs. ground-camera baseline. Real-world: drone scouts an unseen campus field, the predictor builds vibration/bumpiness/power traversability maps, Dijkstra planning → UGV executes a path that avoids a log pile, a puddle, and a large depression the shortest-path baseline failed on.
- **Borrowable for our contract:** (1) *Exact pipeline template*: aerial patch → per-patch physical-consequence labels (vibration, bumpiness, power) — this is literally our traversability+energy pair; (2) terrain-aligned imaging + RTK georeferencing to register aerial patches to the ground trajectory (our "discovered area" bookkeeping); (3) scouting-before-driving protocol (drone survey → cost map → plan → execute) as our frontier-valuation procedure; (4) ablation attributing gains to uniform ground-sample-distance and occlusion — the argument for why nadir beats front camera; (5) their power-consumption head directly validates predicting energy from aerial appearance.
- **Differentiator we keep:** they do not condition on robot kinodynamics, do not decompose time vs. energy/battery, have no risk head (tip-over / LiDAR clearance), and no frontier ranking.

### A2. GLIDE: A Coordinated Aerial-Ground Framework for Search and Rescue in Unknown Environments
- **Authors (first 3):** Seth Farrell, Chenghao Li, Henrik I. Christensen (UC San Diego)
- **Venue/Year:** arXiv preprint 2025 (v1 2025-09; v4 2026-06)
- **Link:** https://arxiv.org/abs/2509.14210
- **Method:** Two UAVs + one UGV (GEM e6 golf cart + 2× X500 UAVs) in SAR. A **terrain-scouting UAV flies ahead of the UGV's planned route (~15 m lead offset)** and produces mid-level traversability updates (segmentation/georegistration of aerial images into a known-label map, non-traversable regions flagged). The UGV fuses aerial cues with local LiDAR (10 m window) and runs time-efficient **A\* planning with continuous replanning** as aerial information arrives. Baselines: ground-truth map, onboard-LiDAR-only.
- **Key results:** terrain-scouting + aerial-guided A\* improves reach time and navigation safety vs. LiDAR-only local planning in simulation ablations and the hardware demo.
- **Borrowable for our contract:** (1) the *lead-offset scouting geometry* (drone position = planned path + lead distance) — a concrete survey strategy to maximize **discovered area** per battery unit; (2) the UGV-side *aerial-cue-fused A\*** — we can plug a learned traversability/cost head in as the cost term; (3) explicit role separation (goal-scout vs. terrain-scout) → maps to our frontier-ranking agent; (4) georeference pipeline robust to altitude/blur/illumination that we should match.
- **Caveat:** their aerial "traversability" is semantic (obstacle/non-traversable), not a predicted physical cost — our learned heads replace their segmenter.

### A3. Energy-Efficient Ground Traversability Mapping Based on UAV-UGV Collaborative System
- **Authors (first 3):** Jianqiang Li, Yanyan Cheng, Jin Zhou (et al.: Jie Chen, Zun Liu, Shuqing Hu)
- **Venue/Year:** IEEE Transactions on Green Communications and Networking, 6(1):69–78, 2022
- **Link:** https://ieeexplore.ieee.org/document/9521583 (DOI 10.1109/TGCN.2021.3107291)
- **Method:** Heterogeneous UAV+UGV system building a UGV occupation**/ traversability grid map by fusing wide-area sparse aerial image samples with a small amount of ground data**, using Multi-task Gaussian Process Classification (MTGPC) over sensor data of different modalities; the probabilistic formulation enables **active perception** (choose where to sample next) to minimize mapping energy.
- **Key results:** >70% real-scene accuracy; active perceptual sampling beats random sampling in speed and accuracy; authors claim first occupancy-grid build from sparse aerial samples + ground LiDAR.
- **Borrowable:** (1) **active sampling to save energy** — the same objective as our drone-budget vs. discovered-area trade-off; (2) probabilistic (GP) fusion of sparse aerial + dense ground observations — a defensible prior for cells our predictor has not seen; (3) explicit energy-aware mapping objective, mirroring our energy+remaining-battery output.

### A4. An Aerial-Ground Robotic System for Navigation and Obstacle Mapping in Large Outdoor Areas
- **Authors (first 3):** Mario Garzón, João Valente, David Zapata (et al.: Antonio Barrientos — UPM-CSIC, Madrid)
- **Venue/Year:** *Sensors* 13(1):1247–1267, 2013
- **Link:** https://www.mdpi.com/1424-8220/13/1/1247 (DOI 10.3390/s130101247)
- **Method:** UAV hovers above a medium UGV; a single onboard UAV camera provides the UGV's visual field (UAV altitude/position controlled to give the UGV a **pseudo-zoom** and reconnaissance outside its FOV). Obstacles in the aerial image are **projected to the world frame using the UGV's GPS/odometry as the reference**, giving geo-referenced obstacle maps; steering-behaviors (potential fields) drive the UGV.
- **Key results:** simulation + outdoor experiments (10.2 m trajectory, UAV ~4.5 m altitude) show reliable simultaneous navigation and obstacle mapping in large outdoor areas with a mini quadrotor.
- **Borrowable:** (1) **UAV-altitude-as-zoom** — cheap way to control aerial resolution per frontier (high-res on the promising frontier, coarse on the rest) at bounded battery cost; (2) using the *UGV's* localization (not the drone's) as the georeferencing reference — robust when drone localization is weak; (3) the 2013 baseline: our learned predictors should demonstrably beat this handcrafted projection+potential-field stack.

### A5. (d-cross-embodiment) SwarmDiffusion / EmbodiedDiffusion — End-to-End Traversability-Guided Diffusion for Embodiment-Agnostic Navigation of Heterogeneous Robots
- **Authors (first 3):** Iana Zhura, Sausar Karaf, Faryal Batool (et al.: N. D. W. Mudalige, V. Serpiva, …, Dzmitry Tsetserukou — University of Southampton)
- **Venue/Year:** arXiv:2512.02851, Dec 2025 (v3 "SwarmDiffusion"; v5 re-titled "EmbodiedDiffusion", noted as RA-L accepted Aug 2026 in the preprint header)
- **Link:** https://arxiv.org/abs/2512.02851
- **Method:** One model jointly predicts a **traversability map and a feasible trajectory from a single frontal RGB image**, with **embodiment conditioning**: a robot-state vector conditionally modulates a frozen visual encoder (FiLM) and cross-attends into a diffusion UNet. Trained **without expert trajectories** via planner-free synthetic supervision (randomized waypoints + Bézier smoothing + connectivity/safety/thinness regularization). Two embodiments: Unitree Go1 quadruped and a custom UAV; 4,000 RGB images each.
- **Key results:** 80–100% navigation success indoors, 0.09–0.099 s inference; adapting to a new robot needs ~500 additional visual samples; quadruped clearance 0.41–1.19 m, aerial 0.31–0.45 m; beats DTG and APF+VLM baselines. (v5 header reports 89–100% success and best clearance at 50% data.)
- **Borrowable:** (1) **embodiment-token conditioning** (FiLM on a compact robot-state vector) is exactly the pattern for injecting our *fixed kinodynamics* into an aerial-image predictor; (2) the category-level traversability prompts (floor/walls for ground; gaps/ceilings for aerial) as a cheap multi-task framing for our multiple heads (time/energy/traversable/risk); (3) single-image → (map, trajectory) head architecture if we later fuse our two outputs; (4) the honest limitation noted — monocular depth ambiguity degrades long-range planning — which our LiDAR risk head mitigates.

---

## (b) Self-supervised terrain awareness from the robot's own signals (beyond Fortin 2025)

### B1. How Does It Feel? Self-Supervised Costmap Learning for Off-Road Vehicle Traversability (HDIF)
- **Authors (first 3):** Mateo Guaman Castro, Samuel Triest, Wenshan Wang (et al.: Jason M. Gregory, Felix Sanchez, John G. Rogers III, Sebastian Scherer — Washington University in St. Louis)
- **Venue/Year:** IEEE ICRA 2023 (pp. 931–938)
- **Links:** https://arxiv.org/abs/2209.10788 · DOI 10.1109/ICRA48891.2023.10160856
- **Method:** Self-supervised costmap prediction from **BEV local map patches (RGB + height statistics) + Fourier-parameterized robot velocity** → per-patch continuous traversability cost. The pseudo-ground-truth cost is **1–30 Hz bandpower of IMU vertical linear acceleration** (Welch PSD), validated against human roughness ratings (Pearson 0.66). ResNet18 backbone + velocity MLP; integrated into a standard navigation stack (top-down metric representation drops straight into planning).
- **Key results:** smoother navigation on short courses; on 400–3,150 m off-road trials, **up to 57% fewer interventions** vs. occupancy-based baseline on two all-terrain robots (including a large 8-wheel vehicle); velocity-conditioned cost correctly captures speed-dependent feel (3→10 m/s).
- **Borrowable:** (1) **IMU bandpower as the label** — a defensible, published choice for our "traversability = IMU vibration" definition (we add ΔV as a second vibration term); (2) **Fourier-feature velocity conditioning** = the mechanism for our "fixed trajectory reference / kinodynamics" input; (3) the *costmap-as-top-down-metric-map* convention so a learned cost feeds Dijkstra/A\* without re-engineering the planner; (4) their label-vs-human-agreement protocol for validating our risk head.

### B2. ScaTE: A Scalable Framework for Self-Supervised Traversability Estimation in Unstructured Environments
- **Authors (first 3):** Junwon Seo, Taekyung Kim, Kiho Kwak (et al.: Jihong Min, Inwook Shim — UNIST, Korea)
- **Venue/Year:** IEEE Robotics and Automation Letters 8(2):888–895, 2023 (also IROS 2023)
- **Links:** https://arxiv.org/abs/2209.06522 · https://doi.org/10.1109/LRA.2023.3234768
- **Method:** Learns **vehicle-specific traversability by regressing the proprioceptive experience a vehicle would undergo on each cell, from 3D point clouds** (i.e., external perception → predicted ground-robot consequence — the same direction as our aerial→ground prediction). Novel **positive-unlabeled (PU) learning** simultaneously flags non-traversable regions where the experience-prediction could be overconfident. Trained on driving data from several vehicles (sim + real); integrated with an MPC.
- **Key results:** distinct, driving-characteristic-appropriate maneuvers per vehicle; validated avoidance of non-traversable regions; framework scales across vehicle types from interaction data alone.
- **Borrowable:** (1) **experience-regression framing** — predict the *consequence* (vibration/energy) rather than a class: exactly our contract; (2) **PU learning head = our "risk" head** (overconfident regions ≈ risk of tip-over / close-obstacle failure) — a principled way to output LiDAR d_min-based risk from a learned model; (3) cross-vehicle transfer from one experience distribution — a route to reuse our labels across similar robots.

### B3. Predicting Energy Consumption and Traversal Time of Ground Robots for Outdoor Navigation on Multiple Types of Terrain
- **Authors (first 3 / all listed):** Matthias Eder, Gerald Steinbauer-Wagner
- **Venue/Year:** IEEE/RSJ IROS 2023
- **Link:** https://arxiv.org/abs/2308.15978 (abstract states: "Accepted for publication in 2023 IEEE/RSJ IROS")
- **Method:** Data-driven path **cost** prediction with two objectives: **energy consumption and traversal time**. Because the two are entangled through distance, they factor the target function per unit path length: a ResNet trained on field-recorded data predicts **average power (W) and mean velocity (v) per environment patch**, from extracted environment data along the path (grayscale orthophoto + terrain-class map); energy and time then follow by integration along any planned path.
- **Key results:** prediction error **within 11%** of field ground truth across multiple terrain types and slope angles; outperforms the physics/height-based baseline on generalization.
- **Borrowable:** (1) the **power-per-patch + velocity-per-patch decomposition** is the cleanest published template for our "time" and "energy + remaining battery" outputs from a *per-aerial-patch* predictor — we replace their orthophoto/terrain-class input with the drone nadir image and fix v as a policy input; (2) integrating W(v) along the trajectory reference to get total energy/remaining battery — the exact post-processing we need; (3) terrain-class conditioning as an optional auxiliary input channel.

### B4. Self-Supervised Classification for Planetary Rover Terrain Sensing
- **Authors (first 2 / all listed):** Christopher A. Brooks, Karl D. Iagnemma (MIT)
- **Venue/Year:** 2007 IEEE Aerospace Conference (Big Sky, MT), March 2007
- **Link:** https://ieeexplore.ieee.org/document/4161557 (DOI 10.1109/AERO.2007.352693)
- **Method:** The canonical self-supervised terrain paper: a **vibration-based (contact-microphone PSD) SVM classifier labels terrain classes**, and those labels train a **vision classifier** (color + wavelet texture + stereo geometry, SVM + naïve-Bayes fusion) over forward-looking stereo on the TORTOISE rover in Mars-analog terrain (sand / rock / beach-grass). Compares local-training (belly camera) vs. remote-training (retrieved forward-stereo appearance of the patch currently being driven over).
- **Key results:** self-supervised visual classifier approaches manual-training accuracy in favorable regimes; identifies the supervising-classifier quality/training-data amount as the bottleneck; demonstrated for a four-wheeled rover at 6 cm/s in sandy Mars-analog terrain.
- **Borrowable:** (1) the **local-sensor-labels → remote-vision mapping** pattern is precisely ours, with the drone camera playing the "remote" role; (2) their local- vs. remote-training analysis is the methodological precedent for *why aerial beats belly/front* — mirrors Fortin's occlusion argument; (3) the non-geometric-hazard (loose sand) motivation justifies predicting power/vibration instead of occupancy.

### B5. CAMEL: Learning Cost-maps Made Easy for Off-road Driving
- **Authors (first 3 / all listed):** Kasi Vishwanath, P.B. Sujit, Srikanth Saripalli (IISc Bangalore)
- **Venue/Year:** arXiv 2022 (Sep 2022)
- **Link:** https://arxiv.org/abs/2209.12413
- **Method:** Fully-convolutional network trained by **imitation learning: expert human driving demonstrates the cost map**. Multi-modal input — RGB image + LiDAR (height map, slope, reflectance, semantic projections) → 2D navigation cost map; navigation stack extracts steering from the cost map. Trained on RELLIS-3D-style multimodal data; validated in MAVS simulator, IISER-B field data, and a real ground rover.
- **Key results:** robust, collision-free off-road driving on unstructured terrain; cost-map invariance to sensor-calibration perturbations and system biases — "manually crafted cost-maps completely obsolete."
- **Borrowable:** (1) a **multi-modal sensor-fusion cost map (RGB + LiDAR)** matches our fixed-sensor stack (RGB + LiDAR d_min risk) instead of single-modality predictors; (2) the FCN encoder + cost-head architecture; (3) the robustness-to-calibration claim as a testing criterion we should reproduce for our aerial→BEV registration; (4) demonstration/imitation as an alternative supervision when proprioceptive labels are scarce.

### B6. RCA: Ride Comfort-Aware Visual Navigation via Self-Supervised Learning
- **Authors (first 3 / all listed):** Xinjie Yao, Ji Zhang, Jean Oh (CMU)
- **Venue/Year:** IEEE/RSJ IROS 2022
- **Link:** https://arxiv.org/abs/2207.14460
- **Method:** Self-supervised traversal-cost prediction from **first-person-view monocular images**, with the label derived from **vehicle-state amplitude spectra** — a *perceived motion intensity* (PMI) formulation of ride comfort: cost = amplitude-spectrum mean across vehicle-state classes. Navigation then optimizes paths by this comfort-aware cost; human evaluation study validates that the label matches perceived comfort.
- **Key results:** robot experiments + human evaluation show the learned comfort cost matches human-preferred ride comfort.
- **Borrowable:** (1) a **frequency-domain vibration label (PMI)** — an alternative/complement to bandpower for our IMU-vibration traversability term; (2) human-evaluation as validation that the learned cost *means* what we claim; (3) shared-autonomy framing (user plan = high-level; comfort = low-level cost) parallels our frontier-ranking + trajectory-reference split.

### B7. Learning-based Traversability Costmap for Autonomous Off-road Navigation
- **Authors (first 3):** Qiumin Zhu, Zhen Sun, Songpengcheng Xia (et al.: Guoqing Liu, Kehui Ma, Ling Pei, Zheng Gong — Zhejiang University)
- **Venue/Year:** arXiv 2024 (v1 Jun 2024, v2 Sep 2024); a 2025 Springer chapter version exists (10.1007/978-981-96-1614-5_21)
- **Link:** https://arxiv.org/abs/2406.08187
- **Method:** **Risk-aware traversability costmap**: input = semantic + geometric map patches (from RGB-D point cloud) + linear/angular robot velocity; network = ResNet18 + MLP → **LSTM** over the driven-trajectory patch sequence → per-cell continuous cost. **Label = Value-at-Risk (VaR)** computed from 5-frame IMU vertical linear-acceleration windows — i.e., the tail of the vibration distribution, not its mean.
- **Key results:** best costmap accuracy/MSE vs. baselines; navigation with the learned costmap gives highest success rate, lowest normalized trajectory length and time cost, highest mean stability across two off-road scenarios (explicitly beating HDIF [their ref. 19/20]).
- **Borrowable:** (1) **VaR of IMU acceleration = a natural definition of our "risk" head** (worse-than-average vibration ⇒ tip-over margin erosion) — borrowable almost verbatim; (2) **LSTM temporal context** over map patches along the trajectory — a cheap way to make predictions temporally coherent along our trajectory reference; (3) the two-scenario benchmark protocol (accuracy + MSE + success + trajectory stats).

### B8. Self-Supervised Online Robot-Agnostic Traversability Estimation for Open-World Environments (COTRATE)
- **Authors (first 3):** Julia Hindel, Simon Bultmann, Houman Masnavi (et al.: Daniele Cattaneo, Abhinav Valada — University of Bonn)
- **Venue/Year:** arXiv 2026 (May 2026)
- **Link:** https://arxiv.org/abs/2605.28442
- **Method:** **Online** self-supervised visual traversability: a robot-agnostic, learning-based **online terrain-assessment module on proprioception/inertial signals (IMU, joint motors, odometry, velocity commands)** produces continuous scores that supervise a visual traversability network via an **alignment loss** between visual embeddings and online terrain assessments; **diversity-aware feature replay** controls catastrophic forgetting cheaply; demonstrates knowledge transfer across two platforms with different locomotion kinematics. ~50,000 images, 11 outdoor terrains, two platforms; open-sourced.
- **Key results:** outperforms all self-supervised baselines and LangSAM across three outdoor environments on both robots; lowest-effort paths; learned scores correlate with energy efficiency; beats handcrafted scores (IMU z-PSD, traction, raw motor current) in Tab. III of the HTML version.
- **Borrowable:** (1) **online continual adaptation** as we accumulate more ground-truth IMU/energy data after each scout-and-drive loop — the natural training regime for a resource-aware explorer; (2) the **alignment loss** (vision ↔ proprioceptive-score) as a loss design for our multi-head predictor; (3) robot-agnostic score construction (works across kinematics) if our fixed kinodynamics later change; (4) the open dataset/protocol to benchmark against.

### B9. FLINT: Fast Lightweight Inference for Traversability
- **Authors (first 3):** William Bonilla, Maxime Boisvert, David-Alexandre Poissant (et al.: David Meger, Louis Petit — McGill)
- **Venue/Year:** arXiv 2026 (Sep 2026)
- **Link:** https://arxiv.org/abs/2609.26857
- **Method:** A **21.6M-parameter** traversability backbone (38× smaller than a comparable foundation-model backbone) using a **RGB camera as the only sensor**, run at **14.7 FPS on CPU alone**. Systematically compares **self-supervised learning signals** for the costmap head; deploys in closed-loop field trials.
- **Key results:** scores higher on held-out terrain probes than the large backbone; beats the deployed WildOS foundation-model system on **23 of 24 replayed field logs**; best self-supervised head reaches **99% route autonomy**, outperforming a human-label-trained baseline deployed live on the same course.
- **Borrowable:** (1) the **single-RGB + lightweight-head** regime matches our fixed-sensor/edge-compute constraint — a target for our aerial-image predictor size; (2) the **self-supervised signal ablation** (which proprioceptive signals — vibration/slip/energy — carry the label) is a template for choosing our label terms (IMU vibration, ΔV, power); (3) closed-loop autonomy % as an evaluation metric.

### B10. Learning to Predict Mobile Robot Stability in Off-Road Environments
- **Authors (first 3):** Nathaniel Rose, Arif Ahmed, Emanuel Gutierrez-Cornejo (et al.: Parikshit Maini)
- **Venue/Year:** RSS 2025 Workshop on Resilient Off-road Autonomous Robotics (accepted poster); arXiv Jul 2025
- **Link:** https://arxiv.org/abs/2507.12731
- **Method:** **IMUnet**: a lightweight network estimating wheeled-robot **platform stability directly from proprioception (IMU + velocity)** without force sensing, terrain geometry, or a COM model. Supervision: a **C3 score**, a scalar instability proxy computed from a vision-based ArUco tracking method capturing image-space perturbations over time — a fully self-generated training signal.
- **Key results:** generalizes to unseen terrain types and speeds across collected datasets; positioned as a gating signal for precision tasks and as a **supervision mechanism for perception-based traversability estimation and planning**.
- **Borrowable:** (1) a **learned tip-over/stability signal from IMU+gyro is exactly our "gyro tip-over" risk term** — this is the published precedent; (2) the C3-style image-space instability score as a self-supervised label when direct stability sensing is unavailable; (3) using a stability head to *gate* other heads (e.g., suppress low-cost paths that are unstable) — a clean fusion rule for our risk output.

### B11. STERLING: Self-Supervised Terrain Representation Learning from Unconstrained Robot Experience
- **Authors (first 3):** Haresh Karnan, Elvin Yang, Daniel Farkash (et al.: Garrett Warnell, Joydeep Biswas, Peter Stone — UT Austin)
- **Venue/Year:** CoRL 2023, PMLR 229:2393–2413
- **Links:** https://proceedings.mlr.press/v229/karnan23a.html · https://arxiv.org/abs/2309.15302
- **Method:** **Non-contrastive (VICReg-style) multi-modal self-supervised representation learning** from cheap, unlabeled, unconstrained robot experience with two novel objectives: **viewpoint-invariance** and **multi-modal-correlation**. No labels, no expert demonstrations. Features then drive preference-aligned visual navigation.
- **Key results:** on par with fully supervised baselines and SOTA on preference-aligned navigation; completed a 3-mile autonomous trail hike with only **2 manual interventions**.
- **Borrowable:** (1) the **viewpoint-invariance objective is exactly what an aerial↔front camera pair needs** — a self-supervised way to align the two views of the same terrain *before* any proprioceptive labels; (2) multi-modal-correlation (image ↔ proprioception) as our alignment loss between the predictor and IMU/energy streams; (3) an encoder-first strategy: learn a terrain embedding in a pretraining stage, then attach the time/energy/traversability/risk heads.

---

## (d) Cross-modal / cross-view terrain understanding that informs planning (cross-reference notes)

- The cross-view literature (aerial ↔ ground, RGB ↔ LiDAR ↔ depth) appears mainly *inside* the papers above: GlIDE (aerial + local LiDAR fusion), CAMEL (RGB+LiDAR fusion), SwarmDiffusion (single RGB, embodiment-conditioned), COTRATE (visual + proprioceptive alignment). 
- The older air-ground mapping line (Garzón 2013; Li et al. 2022) establishes the *geometric* fusion pattern (UAV image + UGV pose → world frame), which is the substrate our learned predictor sits on.
- The "cross-embodiment" line (SwarmDiffusion v5/EmbodiedDiffusion; COTRATE's robot-agnostic transfer; ScaTE's cross-vehicle transfer) is the closest thing to "aerial image → ground-robot consequence" *as a learned mapping* — but all are either single-view front-camera or indoor, and none condition on a fixed kinodynamics + trajectory reference.

---

## Gap analysis / positioning of our contribution

Verified coverage of our contract:

| Contract output | Closest published label/head | Paper |
|---|---|---|
| Traversability (IMU vibration + ΔV) | 1–30 Hz bandpower (HDIF); PMI amplitude spectra (RCA); IMU z-accel VaR (Zhu 2024); vibration PSD (Brooks & Iagnemma) | B1, B6, B7, B4 |
| Risk (LiDAR d_min + gyro tip-over) | PU/overconfidence head (ScaTE); IMUnet/C3 stability (Rose et al.); LiDAR-fused cost (CAMEL) | B2, B10, B5 |
| Time + energy + remaining battery | Power + velocity per patch (Eder & Steinbauer-Wagner); power consumption head (Fortin 2025); energy-aware mapping objective (Li et al. 2022) | B3, A1, A3 |
| Discovered area (drone budget) | Lead-offset scouting (GLIDE); active perception sampling (Li et al. 2022); altitude-as-zoom (Garzón) | A2, A3, A4 |
| Aerial image input | Fortin 2025 (only verified paper that predicts ground-robot physical consequences from a drone nadir image) | A1 |
| Kinematics/trajectory conditioning | Velocity conditioning (HDIF, Zhu 2024); embodiment tokens (SwarmDiffusion) | B1, B7, A5 |
| Frontier ranking downstream | None verified — all surveyed works end at path planning on a known goal (Dijkstra/A*/MPC) | — |

**Claim-safe statement:** "To our knowledge (as of 2026-10-21, verified via arXiv/IEEE/PMLR abstract retrieval), no published work jointly predicts, from a nadir UAV image conditioned on a fixed ground-robot kinematics and a trajectory reference, the time, energy/battery, traversability (vibration + ΔV), and risk consequence of a frontier — and uses those predicted resource costs to rank exploration frontiers." Fortin et al. ICRA 2025 is the nearest prior (aerial → vibration/bumpiness/power, no conditioning, no resource decomposition, no frontier ranking); HDIF/ScaTE/RCA/Zhu 2024 are the nearest label-construction priors; GLIDE is the nearest scouting architecture.

---

## Verified source list (links actually used for verification)

1. https://arxiv.org/abs/2409.18253 (Fortin ICRA 2025) + https://doi.org/10.1109/ICRA55743.2025.11128050 + NORLab project page
2. https://arxiv.org/abs/2209.10788 (HDIF, ICRA 2023) + CMU RI record + author list via arXiv/alphaXiv snippets
3. https://arxiv.org/abs/2308.15978 (Eder & Steinbauer-Wagner, IROS 2023)
4. https://ieeexplore.ieee.org/document/9521583 (Li et al., IEEE TGCN 2022)
5. https://arxiv.org/abs/2509.14210 (GLIDE, 2025)
6. https://www.mdpi.com/1424-8220/13/1/1247 (Garzón et al., Sensors 2013)
7. https://arxiv.org/abs/2512.02851 (SwarmDiffusion/EmbodiedDiffusion, 2025/2026)
8. https://proceedings.mlr.press/v229/karnan23a.html + https://arxiv.org/abs/2309.15302 (STERLING, CoRL 2023)
9. https://arxiv.org/abs/2406.08187 (Zhu et al., 2024)
10. https://ieeexplore.ieee.org/document/4161557 (Brooks & Iagnemma, AAS AERO 2007) — full text also retrieved via slideblast mirror
11. https://arxiv.org/abs/2209.12413 (CAMEL, 2022)
12. https://arxiv.org/abs/2207.14460 (RCA, IROS 2022)
13. https://arxiv.org/abs/2605.28442 (COTRATE, 2026)
14. https://arxiv.org/abs/2609.26857 (FLINT, 2026)
15. https://arxiv.org/abs/2507.12731 (Rose et al., RSS 2025 workshop)
16. https://arxiv.org/abs/2209.06522 + https://doi.org/10.1109/LRA.2023.3234768 (ScaTE, RA-L 2023)

Unverified (mentioned only in gap analysis if at all; do **not** cite without fetching the abstract): RELLIS-3D benchmark details; WildOS dataset specifics beyond FLINT's abstract; any paper seen only in a bibliography snippet of another paper without its own abstract retrieval.
