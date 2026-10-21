# SURVEY — Safety / Risk-Constrained Planning for Off-Road Ground Robots

**Date:** 2026-10-21
**Scope:** Literature benchmark for our FYP risk gate (OUTPUT 5 = LiDAR `d_min` + gyro tip-over risk,
acting as a **non-tradable hard constraint** on candidate-frontier acceptance in
`U(f) = w_A*A − w_T*T − w_E*E − w_V*Trav`, Clearpath Jackal: skid-steer drivetrain, IMU 50 Hz,
VLP-16 10 Hz, D435, BMS 1 Hz).
**Question:** How does published practice structure (a) tip-over/rollover prediction, (b) LiDAR
clearance constraints, (c) hard-constraint vs penalty safety in exploration/RL, and (d) analytic or
learned stability metrics used as gates? What should our pre-drive gate borrow?

**Verification policy:** every paper cited below was checked against its publisher/abstract page,
arXiv abs page, or Crossref metadata on 2026-10-21 (method noted in the References appendix).
One reference searched for ("RISK-MAp", Lynch/Hays/Fox) **could not be verified** with any
accessible metadata source and is therefore deliberately excluded.

---

## 1. Framing: three distinct places where "risk gates" live in the literature

Read across the four sub-areas, published work separates safety enforcement into three layers, and our
gate design must be defensible against all three:

| Layer | What it restricts | Typical mechanism | Where we sit |
|---|---|---|---|
| **Decision layer** (our layer) | *Which frontier/goal to commit to* | Accept/reject candidate on predicted margins | pre-drive hard gate |
| **Planning layer** | *Which path to the frontier* | Risk-aware cost, safe-reachability, CBF-QP path constraints | (we use map clearance + slope) |
| **Control layer** | *Which velocity to command now* | CBF safety filter, projection | we do **not** have this today |

Key observation from the survey: the *control-layer* CBF literature (Harms 2025; Paudel 2026;
Sankaranarayanan 2026; Goswami 2024) enforces constraints that are **identical in kind** to ours
(min LiDAR distance; boundary of explored frontier) — but *reactively* at control rate against an
unsafe reference, whereas we gate *proactively at decision time*. A decision-time gate with the same
margins subsumes a large part of what the filter would do, which is exactly the argument for our
design; the counter-argument (SEAMLiS 2026) is that a decision-time gate over an *incomplete* map can
still be violated by newly perceived obstacles, so margins should reserve sensing/braking slack.

Our current gate (aerial-map cell clearance + 15° slope) is thus closest in spirit to:
1. **REF (Patel et al. 2023, JIRS)** — frontier accepted only if *all cells within a risk margin* `m·v_res` are free — a hard per-cell clearance check around frontier candidates;
2. **Diaz-Calderon & Kelly (IJRR 2005)** — a *stability margin* (distance-like quantity to tip-over) computed online from IMU + terrain, treated as a hard safety indicator;
3. CBF clearance filters (Harms 2025; Paudel 2026) — min-distance `d_min` as a *hard* barrier, enforced by feasibility, not by penalty.

---

## 2. Area (a) & (d): Tip-over / rollover prediction and stability-margin gates

### A1. Díaz-Calderón & Kelly — "On-Line Stability Margin and Attitude Estimation for Dynamic Articulating Mobile Robots"
- **Venue/Year:** Int. J. Robotics Research 24(10), pp. 845–866, **2005**
- **Link:** https://www-robotics.jpl.nasa.gov/media/documents/ijrr-2005.pdf (JPL/CMU)
- **Authors:** Antonio Díaz-Calderón (JPL), Alonzo Kelly (CMU)
- **Method:** Formulates *stability margin* (proximity to tip-over) as an estimation problem in the
  general case of accelerated articulating motion over rough terrain. Fuses inertial (IMU),
  articulation, and terrain-relative velocity sensing in an optimal (Kalman) estimation framework;
  explicitly handles a *moving center of mass* (articulation) and *non-level ground*. Implemented on an
  industrial lift truck.
- **Key result:** Stability margin and attitude from the same inertial measurement chain, usable
  online; margin sign/magnitude directly indicates proximity to rollover regardless of terrain slope.
- **Borrowable for our gate:**
  - The exact mental model we want: a **single scalar "distance to tip-over" computed from IMU +
    known CG + ground inclination**, compared to a threshold = a hard gate. Our 15° slope gate is the
    static special case; this paper justifies adding the *dynamic* term (roll rate, lateral accel) to
    the same gate.
  - Practical pattern: treat margin estimation as a **filter** (low-pass the 50 Hz IMU, correct bias
    with map slope) rather than an instantaneous check — robust to single-frame IMU spikes.

### A2. Lapapong & Brennan — "Terrain-aware rollover prediction for ground vehicles using the zero-moment point method"
- **Venue/Year:** Proceedings of the 2010 American Control Conference, pp. 1501–1507, **ACC 2010**
- **Link:** https://doi.org/10.1109/acc.2010.5531270 (abstract verified on IEEE Xplore via DOI)
- **Authors:** Sittikorn Lapapong, Sean N. Brennan (Penn State)
- **Method:** Uses the Zero-Moment Point concept (from walking-robot dynamics) on a lower-order roll
  model: the lateral ZMP location is computed from IMU states **plus explicit terrain bank angle
  (road slope/shoulder)** terms. ZMP outside the support polygon ⟹ wheel lift. The ZMP index is a
  *rollover threat index* that can be *previewed* over a short horizon.
- **Key result:** Multi-body simulation validation shows the ZMP index tracks rollover onset across
  road-geometry scenarios (banked curves, median slopes, shoulder downslope) and that preview horizons
  of **0.1–0.7 s** suffice for threat prediction (companion work, Stankiewicz et al. 2015).
- **Borrowable for our gate:**
  - **Put the map slope into the index itself** (terrain-aware), rather than gating on slope alone:
    `ZMP_lat = f(roll, roll_rate, a_lat, φ_terrain)`. Our gate already has `φ_terrain` from the map —
    this gives a closed-form upgrade path from "slope < 15°" to "rollover index < threshold".
  - The **0.1–0.7 s preview window** is the right scale for a decision-time gate (we are not
    real-time control, so a ~0.5 s "what if I start this maneuver" rollout is cheap and literature-backed).
  - IMU-only computability (no tire/suspension force sensors) matches our Jackal sensor suite exactly.

### A3. Ataei, Khajepour & Jeon — "A general rollover index for tripped and un-tripped rollovers on flat and sloped roads"
- **Venue/Year:** Proc. IMechE Part D: J. Automobile Engineering, vol. 233, pp. 304–316, **2019** (online 2018)
- **Link:** https://doi.org/10.1177/0954407017743345 (abstract verified on SAGE)
- **Authors:** Mansour Ataei, Amir Khajepour, Soo Jeon
- **Method:** Lateral load transfer ratio (LTR)-based **general rollover index (GRI)** derived
  analytically in terms of measurable states; explicitly covers **both lateral (un-tripped) and
  vertical (tripped) road inputs** — curbs, soft soil, bumps — **on flat *and* sloped roads**.
  Sensitivity analysis w.r.t. CG height, track, speed.
- **Key result:** Validated in high-fidelity CarSim for an SUV; GRI detects tripped rollovers that
  classic SSF/DSI metrics miss; single threshold separates rollover from non-rollover.
- **Borrowable for our gate:**
  - This is the **closest published analogue to our two-term risk** (dynamic slope/accel + obstacle
    "tripping"): GRI = f(slope, a_lat, a_vert, CG, track). A tripped event (hitting a rock/curb —
    exactly what our LiDAR `d_min` terms against) shows up as a vertical-road-input rollover; the
    correct composite gate is **conjunctive**: `rollover_index(state) < τ_roll` **AND**
    `d_min > d_safe`, not a weighted sum — which is precisely our "non-tradable" posture.
  - Closed-form in measured quantities → runs at IMU rate on any MCU.

### A4. Nalecz, Lu & d'Entremont — "An Investigation into Dynamic Measures of Vehicle Rollover Propensity" (RPER)
- **Venue/Year:** SAE Technical Paper 930831, Int. Congress & Exposition, **1993**
- **Link:** https://doi.org/10.4271/930831 (abstract + authors verified on SAE Mobilus)
- **Authors:** Andrzej G. Nalecz, Zhengyu Lu, Kenneth L. d'Entremont (Univ. of Missouri-Columbia)
- **Method:** **Rollover Prevention Energy Reserve (RPER)** = (min potential energy to lift the
  vehicle to tip-over configuration) − (rotational kinetic energy convertible into that lift).
  A signed *energy margin*: RPER < 0 before the vehicle actually tips in a rollover event; always ≥ 0
  in non-rollover events. Applicable to both un-tripped and tripped cases.
- **Key result:** Validated against full-scale U. Missouri-Columbia truck/car rollover and
  non-rollover maneuvers on varied roadside geometries (soil transitions, curbs).
- **Borrowable for our gate:**
  - The **energy-margin pattern**: our gate should output a *margin with physical meaning* (J or
  equivalent), not a unitless score — then thresholds can be calibrated from the machine's own
  parameters (mass, CG, track width) and remain valid across payloads.
  - RPER's countdown property (monotone drop crossing zero only in true rollovers) is a good
  **audit-telemetry target**: logging per-candidate RPER-like margin gives post-hoc evidence that
  the gate was correctly conservative/optimistic.

### A5. Chen & Peng — "Rollover warning for articulated heavy vehicles based on a Time-To-Rollover metric"
- **Venue/Year:** ASME J. Dynamic Systems, Measurement and Control 127, pp. 406–414, **2005**
- **Link:** https://huei.engin.umich.edu/wp-content/uploads/sites/186/2015/02/JDSMC_2005_Chen_and_Peng.pdf (authors/abstract verified from the paper)
- **Authors:** Bo-Chiuan Chen (NTUT), Huei Peng (Univ. of Michigan)
- **Method:** **Time-To-Rollover (TTR)**: forward-simulate a simple yaw/roll model for up to X seconds
  assuming the current steering/inputs persist; TTR = time until critical roll angle. Super-real-time
  model + neural-network correction (inputs: simple-TTR, roll angle, roll-rate) to hit a target
  countdown behavior (line of slope −1) across all scenarios.
- **Key result:** Accurate "count-down" threat index across speed/steering scenarios; NN keeps the
  cheap model honest without expensive full-model simulation.
- **Borrowable for our gate:**
  - **Evaluate the gate under the candidate motion, not the current state**: roll the Jackal's
    simple slip/roll model forward ~0.5 s for the specific candidate frontier (heading change + target
    speed) and check the rollover index along that rollout. This converts "am I on a slope now?" into
    "is this maneuver safe?", which is the semantically correct decision-time gate.
  - The cheap-model + calibration residual is a practical pattern if we later fit a Jackal roll
    model from our own rosbags.

### A6. Ding, Liu, Hou & Ma — "Online Dynamic Tip-Over Avoidance for a Wheeled Mobile Manipulator With an Improved Tip-Over Moment Stability Criterion"
- **Venue/Year:** IEEE Access 7, pp. 67632–67645, **2019**
- **Link:** https://doi.org/10.1109/ACCESS.2019.2915115 (abstract + authors verified via DOI/DOAJ)
- **Authors:** Xiaojun Ding, Yi Liu, Jin Hou, Qin Ma (HUST)
- **Method:** Improved **tip-over moment stability criterion** for a *wheeled* vehicle, including
  wheel-terrain interaction (terrain reaction) and dynamic coupling; real-time tip-over avoidance by
  adjusting posture or **changing running velocity** to keep the tip-over moment within limit.
- **Key result:** Sim + 4-Wheeled mobile platform experiments validate real-time tip-over moment
  evaluation and avoidance.
- **Borrowable for our gate:**
  - Confirms the **velocity-awareness** of a tip-over gate: the same slope is safe at low speed and
    unsafe at high speed (centrifugal/inertial moment). Our gate currently gates on slope *only*;
    a "max speed for slope φ" term (the natural consequence of a moment-margin gate) is a direct,
    cheap upgrade and is standard in this line of work.
  - Tip-over *moment* (not angle) is the right primitive for a skid-steer machine with dynamic
    weight transfer.

### A7. Agheli & Nestinger — "Force-based stability margin for multi-legged robots"
- **Venue/Year:** Robotics and Autonomous Systems 106, pp. 138–149, **2016**
- **Link:** https://doi.org/10.1016/j.robot.2016.05.012 (title/authors/venue verified via Crossref)
- **Authors:** Mahdi Agheli, Stephen S. Nestinger (USC)
- **Method:** **Foot Force Stability Margin (FFSM)**: a force-based stability margin using measured
  contact normal forces (generalizes McGhee's static margin; relates to Papadopoulos & Rey's
  force-angle metric); explicitly assumes tumbling (tip-over) instability and finite friction.
- **Key result:** Comparable-to-or-better-than force-angle/energy margins in legged gait contexts;
  usable online with force sensing.
- **Borrowable for our gate:**
  - The **margin-as-distance-to-tipping-edge** abstraction generalizes: for the Jackal the tipping
    edge is a track corner and the "force" is gravity + inertial loads on a tilted CG. If we later
    have any force sensing (or a reliable CG model), FFSM-style margins are the analytic family to
    cite when choosing *which* scalar to gate on.

### A8. Cully, Clune, Tarapore & Mouret — "Robots that can adapt like animals"
- **Venue/Year:** Nature 521, pp. 503–507, **2015**
- **Link:** https://www.nature.com/articles/nature14422 (abstract + authors verified on Nature)
- **Authors:** Antoine Cully, Jeff Clune, Danesh Tarapore, Jean-Baptiste Mouret
- **Method:** Evolves gaits using a **hard lethality gate**: any behavior whose execution ends in
  terminal failure (fall/tip-over, i.e., no speed signal) is treated as lethal — a *non-tradable*
  constraint in the evolutionary fitness — while performance is a soft scalar.
- **Key result:** Legged robots discover fast gaits and recover from damage in < 2 minutes; the hard
  failure gate is what makes exploration of the behavior space safe.
- **Borrowable for our gate:**
  - Strong precedent that **hard gates coexist well with soft utility maximization** at the
    planning/learning layer — exactly our `U(f)` minus non-tradable risk design. If we ever add a
    learned component, "lethality = constraint, quality = reward" is the published pattern.

---

## 3. Area (b): LiDAR clearance constraints as hard barriers

### B1. Paudel, Joshi, Madai, Bartaula, Rimal, Neupane — "A Closed-Form Dual-Barrier CBF Safety Filter for Holonomic Robots on Incrementally Built Occupancy Grid Maps"
- **Venue/Year:** arXiv preprint (v2, **2026, under review**)
- **Link:** https://arxiv.org/abs/2605.05182 (verified on arXiv abs page)
- **Method:** Two **simultaneous hard barriers** on an incrementally built occupancy grid:
  (1) avoid *mapped* obstacles; (2) do **not cross the explored-frontier boundary** into unobserved
  space. Both derived analytically from the signed-distance field → **closed-form** filter (small
  linear solve per cycle), runs on a Raspberry Pi alongside SLAM. **Adaptive gain**: relaxes the
  frontier constraint in information-rich regions, tightens in well-mapped areas. Velocity-space,
  minimally invasive correction; composes with any nominal controller.
- **Key result:** Zero obstacle contacts across multiple indoor flight runs (PX4 quadrotor); the
  front-facing-sensor case (nearest to us) is explicitly handled by the frontier barrier.
- **Borrowable for our gate:**
  - **Architecture precedent: dual conjunctive hard barriers = our exact structure** (`d_min`
    barrier + frontier/slope barrier) instead of a single fused risk score — this is the strongest
    published support for our design in the survey.
  - **Adaptive margin by map confidence**: tighten clearance when map confidence is low (our aerial-
    map proxy is precisely a low-confidence cell model), relax where well-mapped.
  - Closed-form (no generic QP) keeps the gate cheap enough to run **before every frontier
    acceptance** at map rate, not just at control rate.

### B2. Harms, Jacquet & Alexis — "Safe Quadrotor Navigation using Composite Control Barrier Functions"
- **Venue/Year:** IEEE ICRA, **2025** (arXiv:2502.04101, "Accepted for Presentation at ICRA 2025" per abs page)
- **Link:** https://arxiv.org/abs/2502.04101
- **Authors:** Marvin Harms, Martin Jacquet, Kostas Alexis
- **Method:** A **single composite CBF** (soft-min log-sum-exp aggregation) over *all* LiDAR point
  constraints → one QP safety filter enforcing min-distance to thousands of LiDAR returns at control
  rate; third-order dynamics; analysis of **recursive feasibility** (infeasible set negligible).
  Minimally invasive: touches nominal input only when a constraint would be violated.
- **Key result:** Guarantees safety against *adversarial* nominal policies, indoor + outdoor clutter
  with onboard LiDAR; scales to thousands of constraints.
- **Borrowable for our gate:**
  - **Min-over-points is the correct aggregation** for clearance: gate on the worst LiDAR return
    within a validity mask (e.g., front hemisphere where VLP-16 has ground returns; ignore sky
    returns > max range), not on mean/median.
  - **Feasibility framing**: a hard gate should be defined as "candidate is admissible iff the
    safe set under candidate is non-empty" — the recursive-feasibility discussion gives vocabulary
    and a criterion (infeasible set must measure zero for the chosen margin) for choosing our
    `d_safe` threshold.
  - "Minimally invasive" = our gate should fire *only when margin < d_safe*, never reshape utility;
    matches "non-tradable" exactly.

### B3. Sankaranarayanan et al. — "Reactive Robot-Centric Safety for Autonomous Navigation in Constrained and Dynamic Environments"
- **Venue/Year:** arXiv preprint (**2026, under review**)
- **Link:** https://arxiv.org/abs/2605.15782 (verified on arXiv abs page)
- **Authors:** Viswa Narayanan Sankaranarayanan, Vignesh K. (et al.)
- **Method:** 3D-LiDAR perception-driven **composite CBF** with a **body-frame axis-aligned
  ellipsoid** safety envelope (anisotropic, matches platform footprint) instead of a sphere around
  each point; time-varying CBF per LiDAR point in world frame; 800–1300 simultaneous constraints at
  control frequency on embedded hardware.
- **Key result:** Field experiments (quadruped, underground): traverses narrow passages where a
  sphere-based distance constraint **deadlocks**, handles unmapped dynamic obstacles and >100 m
  odometry jumps.
- **Borrowable for our gate:**
  - **Anisotropic clearance**: for a skid-steer robot in narrow passages, a *directional* clearance
    margin (ellipse in footprint plane, longer in heading direction) is measurably better than an
    isotropic radius — prevents false rejects in narrow gaps while keeping the same physics.
  - Evidence that **sphere/radius gates deadlock in narrow passages** — directly relevant to our
    clearance cell gate producing false "unpassable" verdicts; an asymmetric margin is a cheap fix.

### B4. Goswami et al. — "Collision Cone Control Barrier Functions: Experimental Validation on UGVs for Kinematic Obstacle Avoidance"
- **Venue/Year:** arXiv 2023; submitted to **ACC 2024** (per abs-page comment)
- **Link:** https://arxiv.org/abs/2310.10839 (verified on arXiv abs page)
- **Method:** CBF class for **nonholonomic UGVs** (unicycle/bicycle models) built from *collision
  cones* (steering-rate feasibility): safe ⟹ there exists a steering input that moves the obstacle
  vector away; theoretical guarantees + real-vehicle validation (Copernicus, FOCAS-Car).
- **Borrowable for our gate:**
  - The right *test* for a skid-steer Jackal whose "clearance" isn't symmetric under rotation:
    clear of the obstacle **in the direction we will actually move** (heading toward the frontier),
    i.e., clearance evaluated in the cone of feasible motion — a sharper accept/reject test than
    nearest-distance-in-all-directions.

---

## 4. Area (c): Hard constraints vs penalties in exploration/RL; safety-aware frontier selection

### C1. Achiam, Held, Tamar & Abbeel — "Constrained Policy Optimization (CPO)"
- **Venue/Year:** ICML, **2017**
- **Link:** https://arxiv.org/abs/1705.10528 (verified on arXiv abs page)
- **Method:** First general-purpose policy search for **constrained RL** with **near-constraint-
  satisfaction guarantees at every iteration** (not just in the limit); theoretical bound relating
  returns of two policies to average divergence.
- **Borrowable for us:**
  - Canonical reference for *"risk = constraint, not reward term"* — the exact status OUTPUT 5 has in
    our contract. Use it to argue that penalty-weighted risk (w-risk in U) is the *theoretically
    weaker* formulation; hard-constraint guarantees are the published standard when violations are
    catastrophic.

### C2. Stooke, Achiam & Abbeel — "Responsive Safety in Reinforcement Learning by PID Lagrangian Methods"
- **Venue/Year:** ICML, **2020** (arXiv:2007.03964; abs page lists "ICML 2020")
- **Link:** https://arxiv.org/abs/2007.03964 (verified on arXiv abs page)
- **Method:** Shows plain **Lagrangian/penalty** safe-RL oscillates and overshoots (constraint
  violations between updates); adds proportional/derivative multiplier updates; SOTA on Safety Gym;
  invariance to reward/cost scale.
- **Borrowable for us:**
  - The **counter-case**, stated precisely: penalty-based safety is *adaptive but not guaranteed* —
    violations are possible exactly when they cost the most. For a 10 Hz gate protecting a physical
    machine, this is the documented failure mode our non-tradable design avoids. (And if we ever use
    risk in *cost* for soft terms — e.g., time/traversal risk — this is the reference for doing it
    stably.)

### C3. İşleyen, van de Molengraft & Arslan — "Action-Aware Pro-Active Safe Exploration for Mobile Robot Mapping"
- **Venue/Year:** arXiv preprint (**2025**; "submitted to a journal")
- **Link:** https://arxiv.org/abs/2503.09515 (verified on arXiv abs page)
- **Method:** Frontier exploration that **couples the risk of collision into the path plan**: minimizes
  collision risk **and** distance-to-frontier simultaneously; viewpoint selection gated by *safe
  reachability* (only safe, reachable frontiers considered); proactive preventive replanning when a
  viewpoint lacks actionable information.
- **Borrowable for us:**
  - **Safe reachability as a frontier precondition**: a frontier is only a candidate if the path
    *to* it is safe — i.e., risk checked along the whole planned approach, not just at the frontier
    cell. Our gate should consume "min margin along approach path" as its `d_min` input.
  - The two-term objective (risk + information gain) matches our `U = w_A·A − w_T·T − …` shape with
    risk handled at the feasibility level.

### C4. Kim, Kumar, Menon, Lin & Panagou — "SEAMLiS: Visibility-Aware Safety for Perception-Limited Multi-Robot Exploration"
- **Venue/Year:** arXiv preprint (**2026**)
- **Link:** https://arxiv.org/abs/2607.09959 (verified from full-text header)
- **Method:** Modular **execution-layer safety** for frontier exploration under limited sensing:
  (1) *gatekeeper* attitude filter keeping the known-free/unknown boundary in view with **sufficient
  braking margin**; (2) CBF positional filter vs known + newly-detected obstacles; proves sufficient
  collision-avoidance conditions.
- **Key result (as claimed):** collision-free single/multi-robot exploration while retaining most of
  the efficiency of visibility-maximizing motion; identifies the failure mode where a CBF becomes
  *infeasible* because an obstacle was detected **too late under bounded actuation**.
- **Borrowable for us:**
  - The formal statement that a safety margin must be **bounded by braking/reaction distance**, not a
    fixed radius: our `d_safe` should be at least `max(v·t_react + v²/2a_max_brake, footprint)` — a
    velocity-dependent hard margin, exactly the safety-margin formula used in context-based mobile
    robot navigation work.
  - The **visibility/braking trade-off** warns that a gate which only checks the *current* LiDAR
    frame can be late for a 10 Hz sensor; our pre-drive gate over the *map* partially compensates —
    argue this in related work.

### C5. Patel, Lindqvist, Kanellakis, Agha-mohammadi & Nikolakopoulos — "REF: A Rapid Exploration Framework for Deploying Autonomous MAVs in Unknown Environments"
- **Venue/Year:** J. Intelligent & Robotic Systems 108:35, **2023**
- **Link:** https://doi.org/10.1007/s10846-023-01836-z (title/authors/venue verified via Crossref; method from publisher abstract)
- **Method:** **Hard frontier clearance margin**: a frontier node is "safe" iff it has enough unknown
  neighbors **and** every neighboring voxel within `m·v_res` is free (occupancy threshold). `m` is an
  explicit risk-margin parameter; frontiers violating it are *eliminated as candidates* (hard filter,
  not score penalty). Collision-checked path planning to survivors.
- **Borrowable for our gate:**
  - **The clearest published precedent of our exact move**: margin parameter `m` around frontier
    candidates, candidate rejection (not reweighting) when violated, and `m` interpretable in voxels —
    our cell-clearance gate should cite this pattern and define our threshold in the same physical
    units.

---

## 5. Comparison to our gate design

| Axis | Our gate (current) | What the literature adds |
|---|---|---|
| Clearance definition | min free-space cell radius (aerial proxy) | min-over-LiDAR-returns within validity mask (Harms); body-frame anisotropic ellipse (Sankaranarayanan); velocity-dependent braking margin (SEAMLiS); margin in map-voxel units (REF) |
| Slope definition | static 15° vs cell slope | slope *in* a dynamic index (Lapapong: ZMP w/ bank; Ataei: GRI w/ slope; Ding: moment margin; Chen&Peng: TTR rollout) |
| Predictive vs current | current (pre-drive) | 0.1–0.7 s rollout under candidate (Lapapong preview; Chen&Peng TTR) |
| Hard vs soft | hard, non-tradable | hard at decision (REF, Cully) / hard at control (CBF family); penalty = adaptive but violation-prone (CPO, Stooke) |
| Threshold semantics | fixed constants | margins with units, calibrated from machine params (RPER; FFSM; SSF↔15° link: static tip limit tanθ = T/(2h) ≈ 35–40° for Jackal-class geometry ⇒ 15° is a large static reserve — defensible as "static margin + dynamic reserve" split) |
| Uncertainty handling | constant | adaptive to map confidence (Paudel adaptive gain; dual-barrier frontier barrier) |
| Auditability | (none specified) | log RPER-like / ZMP-like countdown per candidate (Nalecz; Chen&Peng) |

*(The SSF figure is our own sanity estimate from static mechanics — not a cited result; treat as
engineering check, flag in the FYP if used.)*

## 6. Borrowable design elements (action list)

1. **Two conjunctive hard margins** (`d_min` and rollover margin), never fused into one score —
   supported by Paudel (dual-barrier), REF (frontier margin filter), and the CBF family (independent
   barriers). Our "non-tradable" OUTPUT 5 is the decision-layer version of exactly this.
2. **Compute the rollover margin from IMU + terrain, not from slope alone**:
   `margin = g(track, h_CG, roll, roll_rate, a_lat, φ_map)` — Lapapong (ZMP + bank), Ataei (GRI),
   Ding (tip-over moment), Agheli (FFSM family); gate at 50 Hz IMU rate is trivially fast.
3. **Evaluate under the candidate motion** (roll simple model ~0.3–0.7 s for the candidate's
   heading/speed) — Chen & Peng (TTR), Lapapong preview; turns the gate from "state check" to
   "maneuver feasibility".
4. **Velocity-dependent clearance floor**: `d_safe = v·t_react + v²/(2a_brake) + footprint`
   (SEAMLiS; standard in nav safety-metric work) instead of a constant radius; keeps it hard while
   removing false rejects at low speed.
5. **Anisotropic clearance** (ellipse in footprint plane) to avoid narrow-passage deadlocks
   (Sankaranarayanan) — directly attackable improvement over our isotropic cell radius.
6. **Margin by confidence**: tighten both margins where the aerial-map proxy is low-confidence
   (Paudel adaptive-gain pattern) — this justifies the proxy-based gate as a *confidence-weighted*
   hard constraint rather than a fixed one.
7. **Threshold with physical units + logged countdown** per candidate (RPER; TTR) for post-hoc
   calibration and for the FYP's risk-output plots.
8. **Hard at the gate, soft only for tradeable costs**: cite CPO (guarantees) and Stooke (penalty
   limitations) together so the review sees both sides; if any soft risk term remains in U, the
   Stooke-style stable update is the reference for doing it without oscillation.

## 7. What the literature does *not* cover (our gap to claim)

- **No found paper combines tip-over and clearance in a single non-tradable *decision-time* gate for a
  wheeled UGV selecting frontiers** — CBF work is control-layer; rollover-metric work is
  vehicle-level; safe-exploration work (REF, İşleyen, SEAMLiS, Paudel) is collision-layer. Our gate is
  a decision-layer feasibility test of both, which is a clean, citable delta.
- Most clearance work assumes a full 360° or dense 3D LiDAR; our VLP-16 (10 Hz, elevation-limited) is
  closer to the *front-facing, sparse* case that Paudel explicitly addresses — a good fit to cite.
- Rollover literature is overwhelmingly automotive (track-wide CG models); the legged/robotic
  stability-margin line (Diaz-Calderón, Agheli) is the transfer path for a compact skid-steer UGV.

## 8. References (verification log, 2026-10-21)

| # | Paper | Verified via | Status |
|---|---|---|---|
| A1 | Díaz-Calderón & Kelly, IJRR 24(10):845–866, 2005 | JPL-hosted PDF (authors, abstract, vol/pp) | ✅ |
| A2 | Lapapong & Brennan, ACC 2010, 1501–1507 | DOI abstract (IEEE Xplore) + Crossref metadata | ✅ |
| A3 | Ataei, Khajepour, Jeon, IMechE Part D 233:304–316, 2019 | SAGE abstract page + Crossref | ✅ |
| A4 | Nalecz, Lu, d'Entremont, SAE 930831, 1993 | SAE Mobilus abstract + Crossref | ✅ |
| A5 | Chen & Peng, JDSMC 127:406–414, 2005 | Author-hosted PDF (abstract, authors, citation block) | ✅ |
| A6 | Ding, Liu, Hou, Ma, IEEE Access 7:67632–67645, 2019 | DOI page (abstract+authors) + DOAJ record | ✅ |
| A7 | Agheli & Nestinger, RAS 106:138–149, 2016 | Crossref metadata | ✅ |
| A8 | Cully, Clune, Tarapore, Mouret, Nature 521:503–507, 2015 | Nature abstract page + Crossref | ✅ |
| B1 | Paudel et al., arXiv 2605.05182 (2026, under review) | arXiv abs page (authors, abstract, v2 date) | ✅ |
| B2 | Harms, Jacquet, Alexis, ICRA 2025 (arXiv 2502.04101) | arXiv abs page (incl. "ICRA 2025" acceptance note) | ✅ |
| B3 | Sankaranarayanan et al., arXiv 2605.15782 (2026, under review) | arXiv abs page | ✅ |
| B4 | Goswami et al., arXiv 2310.10839 (ACC 2024 submission) | arXiv abs page | ✅ |
| C1 | Achiam, Held, Tamar, Abbeel, ICML 2017 (arXiv 1705.10528) | arXiv abs page ("Accepted to ICML 2017") | ✅ |
| C2 | Stooke, Achiam, Abbeel, ICML 2020 (arXiv 2007.03964) | arXiv abs page ("ICML 2020") | ✅ |
| C3 | İşleyen, van de Molengraft, Arslan, arXiv 2503.09515 (2025) | arXiv abs page (authors, abstract) | ✅ |
| C4 | Kim, Kumar, Menon, Lin, Panagou, arXiv 2607.09959 (2026) | arXiv full-text header (authors, abstract) | ✅ |
| C5 | Patel, Lindqvist, Kanellakis, Agha-mohammadi, Nikolakopoulos, JIRS 108:35, 2023 | Crossref metadata + publisher abstract | ✅ |

*Excluded after failed verification:* a "RISK-MAp" risk-mapping/navigation paper (attributed in
memory to Lynch/Hays/Fox) — not found in Crossref, OpenAlex, or web search as a robotics
publication; omitted rather than cited unverified.
