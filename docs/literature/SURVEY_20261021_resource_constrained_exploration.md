# Resource-Constrained Frontier Exploration — Literature Survey

**File:** `SURVEY_20261021_resource_constrained_exploration.md`
**Date compiled:** 2026-10-21 (all links verified via live retrieval on this date)
**Lab:** SAFiR — Clearpath Jackal + aerial teammate
**Scope:** Published work (2019–2026 preferred) on (a) energy/battery/time-constrained frontier exploration, (b) energy/battery-aware path planning for UGVs, (c) utility-based frontier scoring (gain vs cost), (d) battery/energy prediction used *inside* a planner.
**Our fixed contract being matched:** inputs = UAV aerial image + fixed robot kinodynamics + fixed sensors + trajectory reference (x, ẋ) → outputs = (time; energy used + remaining battery; discovered area m²; traversability from IMU & ΔV; risk from LiDAR closest-obstacle & gyro tip-over) → used to **rank candidate frontiers**.

## Verification protocol (repo integrity rule)

Every paper in §3 was fetched from its abstract/landing page before inclusion (arXiv abs page, publisher page, MERL PDF, PMLR page, project page, or Crossref record). No citation was included from memory. Papers where the publisher blocked full extraction (MDPI/IEEE Xplore) were verified against the search-index abstract of the exact DOI plus an independent bibliographic record (Semantic Scholar / Crossref); this is flagged per entry. Authors below are first 3 only.

## 1. What the literature says (synthesis)

The problem decomposes into four sub-problems in the literature, and we have found **no single published system that does all four on a UGV with aerial priors**. The closest full-stack analog of *our* pipeline is Wei & Isler (CoRL 2020), who go the other direction (aerial image → terrain classes → energy map → energy-aware planning), and Yao et al. (arXiv 2026), who go the *frontier ranking* direction with an explicit mobility (energy/time) budget. Combining the two is exactly what our contract encodes; that combination is the novelty gap.

Key recurring design patterns across the verified papers:

1. **Terrain class → energy cost lookup, refined online.** Wei & Isler (2020) build a coarse per-class energy map from a *segmented aerial image*, then treat its absolute values as uncertain and refine with a Gaussian Process updated by measured energy. Quann et al. (2020) regress power directly from {position, heading, slope, satellite imagery} with GPR. Visca et al. (2022) meta-learn one energy model per terrain class and adapt it from a few proprioceptive samples. → *Our verified result that terrain class (from aerial patches) + height + speed predicts Jackal energy is precisely this pattern; their GP-prior trick is the direct borrow.*
2. **Frontier utility = gain / cost with an explicit budget term.** MapExRL (2025) scores frontiers by predicted-map value, estimated sensor coverage ("discovered area"), frontier distance, and *remaining distance budget*. Yao et al. (2026) score frontiers by marginal (submodular) information gain of paths that fit a per-trajectory mobility budget (energy+time). FH-DRL (2024) uses an exponential–hyperbolic score coupling near-field distance with far-field gain. → *These validate our "area gained vs (time, energy, risk)" ranking structure; none of them uses IMU-derived traversability feedback as the cost, which is our differentiator.*
3. **Battery-as-hard-gate + safe return.** Polenakis et al. (2025) stop frontier expansion and force backtracking when battery < 50%; Xue et al. (2026, CERES-Q) replace the passive threshold with a "safe return switch" learned with Double Q-learning and report ~25% energy reduction and coverage-per-energy superiority over BFS/Boustrophedon/Co-Explore. → *Borrow: gate each frontier candidate by `cost(foreground path) + cost(return to base) ≤ remaining battery − reserve`.*
4. **Energy prediction inside the search (not post-hoc).** Sadrpour, Jin & Ulsoy (IJVAS 2014, classic — see §5) rank paths by a z-score combining expected energy, prediction uncertainty, and a failure threshold; Visca et al. (2022) integrate a neural energy estimator as the A* heuristic; Karumanchi et al. (2025) enforce energy feasibility with sufficient conditions for recursive feasibility. → *Borrow: make predicted J and its σ first-class terms in the frontier score, not just a gate.*

## 2. Closest matches, ranked against our contract

| Rank | Paper | Why it's closest |
|---|---|---|
| 1 | Wei & Isler, CoRL 2020 | Same inputs (aerial image, ground robot), same question (terrain → energy → plan); the "aerial segmentation as energy prior" trick is drop-in compatible with our patch classifier |
| 2 | Karapetyan et al., ICRA 2024 | **Runs on our exact platform class (Clearpath Jackal + VOXL drone)**; energy-constrained air–ground coverage with the UGV as battery |
| 3 | Yao et al., arXiv 2026 | Frontier selection under an explicit per-trajectory mobility (energy/time) budget — *is* our frontier-ranking step with a guarantee |
| 4 | Harutyunyan et al. (MapExRL), ICRA 2025 WS | Cleanest published **frontier utility function** = coverage + distance + remaining budget |
| 5 | Quann et al., JFR 2020 | UGV energy prediction from terrain features (slope, imagery) as planning input |
| 6 | Er et al., IROS 2026 | Energy-bounded exploration tours (orienteering) for a UAV–UGV team; same team topology |
| 7 | Visca et al., IEEE Access 2022 | Per-class adaptive energy models + energy-aware A* heuristic on a UGV |
| 8 | Polenakis et al., Electronics 2025 | Simplest, most implementable battery-gated frontier exploration rule |
| 9 | Karumanchi et al., MERL 2025/IROS 2025 | Energy-constrained frontier exploration with recursive-feasibility conditions |
| 10 | Moore et al., arXiv 2023 (URA*) | Aerial image → traversability-probability map → uncertainty-aware planner; validates "aerial prior + local IMU/ΔV override" |

## 3. Verified papers (2019–2026)

### 3.1 Energy-efficient Path Planning for Ground Robots by Combining Air and Ground Measurements
- **Authors (first 3):** Minghan Wei, Volkan Isler
- **Venue/Year:** CoRL 2020 (PMLR v100, pp. 766–775)
- **Link:** https://proceedings.mlr.press/v100/wei20a.html *(verified 2026-10-21)*
- **Method:** Starts from a *segmented aerial image*; shows a coarse per-terrain-class energy map can be built from the segmentation, but absolute energy per class (e.g., grass) varies across environments, so the segmentation is used as the **covariance function of a Gaussian Process** representation of energy. Online, measured energy during navigation updates the GP via regression, and an A*-like planner navigates under the energy estimate. Simulations + field experiments on a ground robot.
- **Key result:** Outperforms representative baselines in simulation; field experiments confirm practical applicability.
- **Borrowable:** (i) Use our *verified* aerial-patch → terrain-type prediction as a per-class energy-cost prior and pin the absolute level with Jackal's J/m measurements (GP or even a per-class affine fit); (ii) "height map + speed beats speed alone" corresponds to their class+location energy model — we can report it in their framing; (iii) energy as A* edge cost is a standard trick for the leg-level planner inside our ranking.

### 3.2 Off-road ground robot path energy cost prediction through probabilistic spatial mapping
- **Authors (first 3):** Michael Quann, Lauro Ojeda, William Smith (also Rizzo, Castanier, Barton)
- **Venue/Year:** Journal of Field Robotics, 2020 (first published 15 Dec 2019)
- **Link:** https://onlinelibrary.wiley.com/doi/full/10.1002/rob.21927 *(verified 2026-10-21; bibliographic record confirmed via Semantic Scholar DOI 10.1002/rob.21927)*
- **Method:** Gaussian Process Regression maps inputs (position, heading, slope, **satellite imagery**) → power consumption for an off-road UGV, building a probabilistic energy map that predicts future path energy cost under terrain uncertainty.
- **Key result:** Provides path-level energy cost estimates that feed directly into planning decisions (vs. point estimates).
- **Borrowable:** Feature vector for our energy regressor: terrain class (from aerial patches) + slope/height + heading + speed; using the GP predictive *variance* as the uncertainty term σ in a Sadrpour-style z-score frontier risk term.

### 3.3 AG-Cvg: Coverage Planning with a Mobile Recharging UGV and an Energy-Constrained UAV
- **Authors (first 3):** Nare Karapetyan, Ahmad Bilal Asghar, Amisha Bhaskar (also Shi, Manocha, Tokekar)
- **Venue/Year:** ICRA 2024 (DOI 10.1109/ICRA57147.2024.10610339)
- **Link:** https://arxiv.org/abs/2310.07621 *(verified 2026-10-21; IEEE record at https://doi.org/10.1109/icra57147.2024.10610339)*
- **Method:** Coverage path planning for an energy-constrained UAV + UGV team where the UGV is also a mobile recharging station. Heuristic: build energy-unaware coverage paths, cluster path segments, and use **graph matching to assign UAV clusters to UGV clusters** for rendezvous so the UAV never depletes. Proof-of-concept **on a VOXL m500 drone + Clearpath Jackal** — the closest platform match in the literature.
- **Key result:** ~11.33% average reduction in rendezvous overhead vs. greedy approach.
- **Borrowable:** (i) Their time-budget per leg and energy-feasibility checks for a Jackal can be transplanted into our per-frontier cost estimate (time; energy; remaining battery); (ii) if our mission becomes multi-frontier/multi-leg, their clustering+matching is a ready structure; (iii) citation anchor that "Jackal + drone, energy-aware planning" is a recognized problem class.

### 3.4 Mobility-Budget-Constrained Submodular Maximization for Distributed Semantic Multi-Robot Exploration
- **Authors (first 3):** Changxuan Yao, Sandilya Sai Garimella, Lu Gan (also Panagiotis Tsiotras)
- **Venue/Year:** arXiv preprint, 2026 (2610.17562, Georgia Tech/Tsiotras group)
- **Link:** https://arxiv.org/abs/2610.17562 *(verified 2026-10-21)*
- **Method:** Each robot clusters frontiers, runs **one budget-limited Dijkstra** over a heading-augmented graph with terrain- and heading-aware costs (budget = energy+time limits of a SWaP-constrained ground robot), and selects the feasible path with maximum **marginal information gain** (expected reduction in Dirichlet entropy). Per-round selection is exact; team-level gain ≥ ½ of the centralized optimum (submodularity); budget-sensitivity analysis shows an intermediate budget is optimal.
- **Key result:** Improved coverage/semantic accuracy at *lower traversal cost per distance* than shortest-distance frontier selection; only method respecting the per-trajectory budget.
- **Borrowable:** **This is the closest formalization of our exact decision step.** Adopt: (i) budget-limited shortest-path per frontier as the cost function (time/energy from our kinodynamics model), (ii) a submodular "expected new area" term (e.g., entropy of unexplored cells within sensor range) as the gain, so ranking = gain/budget with diminishing returns instead of raw m²; (iii) their budget-sensitivity result motivates reporting our rankings as a function of the energy budget B.

### 3.5 MapExRL: Human-Inspired Indoor Exploration with Predicted Environment Context and Reinforcement Learning
- **Authors (first 3):** Narek Harutyunyan, Brady Moon, Seungchan Kim (also Ho, Hung, Scherer)
- **Venue/Year:** ICRA 2025 Workshop
- **Link:** https://mapexrl.github.io/ *(verified 2026-10-21, project page incl. abstract)*
- **Method:** Learning-based exploration policy that selects among **frontiers** (not motion primitives), using a human user study to design features: predicted global map + its uncertainty, **estimated sensor coverage** (≈ area that would be discovered), **frontier distance**, and **remaining distance budget** as the strategic long-term value of each frontier.
- **Key result:** Up to **18.8% improvement over the strongest SOTA baseline** on a real indoor map dataset; larger gains over classical frontier methods.
- **Borrowable:** A *transparent, hand-engineered frontier utility function* (coverage, distance, budget) that beats learned baselines — argues our (area gained)/(time+energy+risk) utility is a legitimate and competitive design; shows **explicitly including "remaining budget" as a frontier feature** works; the user-study method is a template for validating our frontier-ranking choices.

### 3.6 Energy-Aware Collaborative Exploration for a UAV-UGV Team
- **Authors (first 3):** Cahit Ikbal Er, Saikiran Juttu, Yasin Yazicioglu
- **Venue/Year:** IROS 2026 (arXiv 23 Mar 2026; v2 17 Jul 2026)
- **Link:** https://arxiv.org/abs/2603.22507 *(verified 2026-10-21, abs page states IROS 2026 acceptance)*
- **Method:** UAV–UGV team in an unknown environment; UAV energy = max flight-time limit; each **tour is an energy-bounded path maximizing information gain** (formulated as coupled **orienteering problems**) over a sparsely-coupled air–ground layered PRM roadmap; shared time budget enforces rendezvous with the UGV (charging) between tours. Simulation + real-world experiments.
- **Key result:** Every executed tour respects the flight-time limit and the UGV's reachability budget; faster coverage than drone-only and deploy-and-wait baselines.
- **Borrowable:** The **orienteering formulation** of "maximize discovery under an energy budget" is the general template if we expand from single-frontier picks to multi-frontier legs; the roadmap-construction idea (frontier-guided sampling with collision-validated edges) can seed our candidate-frontier generation.

### 3.7 Energy-Constrained Multi-Robot Exploration for Autonomous Map Building
- **Authors (first 3):** Sambhu Karumanchi, Bhagawan Rokaha, Alexander Schperberg (also Abraham P. Vinod)
- **Venue/Year:** MERL Technical Report TR2025-131, Sept 2025 (also IEEE, Xplore doc 11247332)
- **Link:** https://merl.com/publications/docs/TR2025-131.pdf *(verified 2026-10-21, full PDF; IEEE record snippet at https://ieeexplore.ieee.org/document/11247332)*
- **Method:** Iterative solver for the energy-constrained multi-robot map-building problem combining **frontier-based exploration + graph-based path planning + task assignment** under robot dynamics limits; **sufficient conditions for recursive feasibility and finite-time termination**; cheap enough for rapid replanning; validated in Gazebo.
- **Key result:** Computationally inexpensive implementation enabling rapid replanning with formal feasibility guarantees.
- **Borrowable:** The **recursive-feasibility framing**: at each round, require `energy(frontier path) + energy(return-to-base) ≤ battery_now` to hold *with room for the next round* — directly applicable to gating our ranked frontier list; the graph-based planner over frontier clusters mirrors our candidate-frontier ranking.

### 3.8 A Low-Cost, Energy-Aware Exploration Framework for Autonomous Ground Vehicles in Hazardous Environments
- **Authors (first 3):** Iosif Polenakis, Marios N. Anagnostou, Ioannis Vlachos (also Markos Avlonitis)
- **Venue/Year:** Electronics (MDPI) 14(18):3665, Sept 2025
- **Link:** https://doi.org/10.3390/electronics14183665 *(abstract verified 2026-10-21 via search-index of the DOI page + Semantic Scholar record; MDPI site returned bot-wall on direct fetch — content identical)*
- **Method:** Frontier-style graph exploration for a low-cost AGV: traversal log + path log on SD card (movement history, energy events, remaining battery % per node); BFS/DFS/A* over the frontier; **when battery < 50%, expansion stops and the robot backtracks to base** along the logged path — a guaranteed-safe exit that never lets the battery reach zero mid-expansion.
- **Key result:** Robust, memory-light, energy-safeguarded exploration with zero-depletion guarantee in the implemented tests.
- **Borrowable:** The **50%-gate + logged-path backtracking** as a minimal, auditable rule for our "remaining battery" output: `accept frontier f only if E(f→) + E(→base from f) < battery_now − reserve`; also validates keeping an energy log as a first-class artifact (we can log per-frontier J/m measured vs. predicted — feeding back into the energy model of §3.1–3.2).

### 3.9 Deep Meta-Learning Energy-Aware Path Planner for Unmanned Ground Vehicles in Unknown Terrains
- **Authors (first 3):** Marco Visca, Robert Powell, Yang Gao (also Saber Fallah)
- **Venue/Year:** IEEE Access, 2022 (Xplore doc 9722866; DOI 10.1109/ACCESS.2022.3155161)
- **Link:** https://ieeexplore.ieee.org/document/9722866 *(full text retrieved 2026-10-21 via DOI redirect; bibliographic record confirmed via DBLP `journals/access/ViscaPGF22`)*
- **Method:** Deep **meta-learning** (LSTM) energy model per terrain class, trained to adapt from a *few* geometry-energy samples of an unknown terrain; a **meta-adaptive A\* heuristic** integrates the live energy estimator into the planner; evaluated over snow, dry sand, clay, Martian/Lunar simulants.
- **Key result:** Adapts to unforeseen terrain with little data; **13.7% less planning time** vs. an admissible-heuristic baseline at equal predicted path energy (678/720 runs identical solutions).
- **Borrowable:** (i) Per-class energy models + **online adaptation from proprioception (wheel slip, vibration ≈ our IMU signal)** is the mechanism that turns our "terrain patch" into "J/m" without hand-tuned tables; (ii) integrating the predictor into the A* heuristic (rather than a post-hoc re-rank) is the cleanest way to let energy shape the *path to* each frontier, not just the score.

### 3.10 URA*: Uncertainty-aware Path Planning using Image-based Aerial-to-Ground Traversability Estimation for Off-road Environments
- **Authors (first 3):** Charles Moore, Shaswata Mitra, Nisha Pillai (also M. Moore, Mittal, Bethel, Jingdao Chen)
- **Venue/Year:** arXiv preprint, 2023 (2309.08814)
- **Link:** https://arxiv.org/abs/2309.08814 *(verified 2026-10-21)*
- **Method:** **Ensemble CNN** performs pixel-level **traversability estimation from aerial images** (not ground), producing a grid of traversal probabilities; an uncertainty-aware planner (ARA* extension) treats cell cost as `1 − M(s)` and replans online as the robot gets local, higher-confidence observations. Tested on Massachusetts Road Dataset, DeepGlobe, and off-road proving grounds.
- **Key result:** Outperforms conventional planners in initial path quality/feasibility *and* replanned-path quality; notes 50–60% recall of aerial segmentation as the motivation for uncertainty-aware planning.
- **Borrowable:** (i) Our "traversability = f(IMU, ΔV)" is the *ground-truth-updated* channel; URA* justifies keeping the **aerial-patch traversability as a prior** that the IMU channel corrects — exactly our verified DINOv2-free split; (ii) probability-cost cells (expected cost + variance) plug straight into our risk-weighed frontier utility; (iii) the ensemble → uncertainty trick is a cheap way to attach a σ to each terrain class's cost.

## 4. Additional verified matches (outside top 10, still cited-worthy)

- **CERES-Q** — Yao Xue, Chee Keong Tan, Wai Peng Wong, **"Energy-aware multi-robot exploration and coverage in fragmented unknown environments using collaborative reinforcement learning,"** *Results in Engineering*, 2026. https://doi.org/10.1016/j.rineng.2026.109171 (ScienceDirect page https://www.sciencedirect.com/science/article/pii/S2590123026002148, verified 2026-10-21). Phase-aware frontier clustering/allocation + **safe-return switch** (learned, replacing the passive battery threshold) + safety Double Q-learning. ~20% better coverage and **~25% less energy** vs. BFS/Boustrophedon/Co-Explore; only method achieving high coverage **and** a completely safe return under severe power imbalance. *Borrowable:* promote our battery gate from threshold to an explicit learned "explore-vs-return" value comparison.
- **FH-DRL** — Seunghyeop Nam, Tuan Anh Nguyen, Eunmi Choi (+ Dugki Min), **"FH-DRL: Exponential–Hyperbolic Frontier Heuristics with DRL for Accelerated Exploration in Unknown Environments,"** arXiv, 2024. https://arxiv.org/abs/2407.18892 (verified 2026-10-21). Exponential–hyperbolic distance score coupling near-field feasibility with long-range gain + per-frontier occupancy measure; TD3 local navigation. Real-world (Turtlebot3) 22.85 m / 132.3 s vs. 32.2 m / 298.4 s for nearest-frontier. *Borrowable:* a concrete, explainable **distance-vs-gain** frontier score that we can extend by dividing by predicted J (energy) instead of raw distance.
- **OROS** (2023, IEEE) joint ROS/5G energy orchestration for time-limited exploration with battery estimation at each step — https://ieeexplore.ieee.org/document/10142027 (abstract verified 2026-10-21). *Borrowable:* online battery-level forecasting `b_{t+1}` as a planner input.

## 5. Foundational (pre-2019) anchors for the report

- **Sadrpour, Jin, Ulsoy (2014)**, "Real-time energy-efficient path planning for unmanned ground vehicles using mission prior knowledge," *Int. J. Vehicle Autonomous Systems* 12(3):221–246. (PDF verified 2026-10-21 via University of Michigan host, jhjin.engin.umich.edu.) Two-stage **explore/exploit** over candidate paths with recursive Bayesian energy prediction; ranks paths by a **z-score** = (failure threshold − E[energy]) / σ(energy) — *the* template for risk-aware frontier ranking and the natural home for our LiDAR/gyro risk term and IMU energy-variance term. Companion: Sadrpour et al. (2013) *J. Field Robotics* "Mission energy prediction for UGVs" (same host).
- **Yamauchi (1997)**, "A frontier-based approach for autonomous exploration," IROS. (cmu.edu PDF verified 2026-10-21.) The original frontier-selection baseline we are improving on.
- **TEMPEST / energy-optimal rover path planning** and the **IEEE 2012 complete-coverage energy scheme** (https://ieeexplore.ieee.org/document/6283527, abstract verified 2026-10-21) are the older rover-side line that our work continues at UGV scale.

## 6. Gap analysis & reading order

**Gap:** every verified 2019–2026 paper either (i) predicts *energy* from terrain (Wei, Quann, Visca) or (ii) selects *frontiers* under a budget (Yao, MapExRL, Karumanchi, CERES-Q), but **none** publishes the full closed loop: `aerial image → terrain class → energy(J/m)+time prior; ground IMU/ΔV → live cost & traversability update; LiDAR/gyro → risk` feeding a single frontier ranking, validated on a Jackal-scale robot. Our verified results (aerial patch terrain prediction; height+speed 86 vs. 141 J; strong IMU vibration signal) sit exactly in this gap, so the right move is to **adopt, not reinvent**: Wei-2020-style per-class energy prior, Yao-2026-style budgeted submodular gain, MapExRL-style explicit budget feature, and a Sadrpour-style z-score risk term.

**Recommended reading order for the group:**
1. Wei & Isler (CoRL 2020) — matches our inputs most directly.
2. Yao et al. (arXiv 2026) — formalizes our ranking step + guarantees.
3. MapExRL (ICRA 2025 WS) — best-documented frontier utility function.
4. Karapetyan et al. (ICRA 2024) — same robot platform; energy/recharge architecture.
5. Sadrpour et al. (IJVAS 2014) — risk-aware ranking template for our (d)-type output.
6. Visca et al. (IEEE Access 2022) — how to adapt energy models per class from proprioception.
7. Quann et al. (JFR 2020) — feature set for the energy regressor.
8. Polenakis et al. (Electronics 2025) — minimal battery-gate implementation.
9. Er et al. (IROS 2026) — tour/orienteering framing if we extend to multi-leg.
10. Moore et al. (arXiv 2023) — aerial traversability prior + uncertainty handling.

## 7. References (all links retrieved 2026-10-21)

1. https://proceedings.mlr.press/v100/wei20a.html
2. https://onlinelibrary.wiley.com/doi/full/10.1002/rob.21927
3. https://arxiv.org/abs/2310.07621 ; https://doi.org/10.1109/icra57147.2024.10610339
4. https://arxiv.org/abs/2610.17562
5. https://mapexrl.github.io/
6. https://arxiv.org/abs/2603.22507
7. https://merl.com/publications/docs/TR2025-131.pdf ; https://ieeexplore.ieee.org/document/11247332
8. https://doi.org/10.3390/electronics14183665
9. https://ieeexplore.ieee.org/document/9722866
10. https://arxiv.org/abs/2309.08814
11. https://doi.org/10.1016/j.rineng.2026.109171
12. https://arxiv.org/abs/2407.18892
13. https://ieeexplore.ieee.org/document/10142027
14. https://www.cs.utexas.edu/~xiao/papers/battery_iros.pdf (energy/range estimation background)

— end of survey —
