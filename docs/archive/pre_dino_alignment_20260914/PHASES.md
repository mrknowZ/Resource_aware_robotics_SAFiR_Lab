# Development Phases

This roadmap's completion order is sequential: a phase cannot be marked PASS/frozen before every phase ahead of it. Per [[D-013]] (2026-09-14, `docs/DECISIONS.md`), simulation/offline development effort on Phases 2-8 may now proceed in parallel rather than waiting for Phase 1 to freeze, given the fixed 12-week project window. Real-Jackal execution for any phase remains blocked until that phase's own simulation validation is complete and separately authorized. A phase advances when its completion gate is demonstrated and documented, not merely when its checklist has been started.

## Mandatory Phase Validation Sequence

Every major phase must complete the following sequence in order:

1. simulation or offline validation;
2. real Jackal stationary validation;
3. controlled real Jackal short-motion test;
4. the phase experiment;
5. simulation-versus-real comparison;
6. documented PASS and phase freeze; and
7. advancement to the next phase.

A technical or simulation result alone cannot complete a phase. Every phase requires a passing real-Jackal validation, documented comparison, and explicit PASS/freeze decision. The phase-specific technical gates below are necessary but are not sufficient by themselves.

## Phase 1: Baseline Navigation

**Status:** Active

**Goal:** Establish a reproducible CPU-only Clearpath ROS 2 and Nav2 baseline, validate it first in simulation and then on the real Jackal under approved safety procedures, and compare simulation with real behavior before freezing the phase.

**Required Phase 1 sequence:**

| Step | Gate | Status |
|---|---|---|
| P1-A | Stationary simulation preflight | **PASS — r04 proved the visible stationary stack, fresh map/TF/LiDAR/costmaps, exact nine-node ACTIVE lifecycle set, watchdog `READY`, zero-command observation, and clean code-0 teardown.** |
| P1-B | One controlled 1–2 m simulation Nav2 test | **NOT PASSED — r01 sent exactly one 1.0 m goal; Nav2 `SUCCEEDED`, then watchdog `COMMAND_STOP_TIMEOUT`; `aborted_for_safety`. The complete stage-aware static fix passes; runtime revalidation is pending.** |
| P1-C | Longer simulation navigation | Not started |
| P1-D | Map save/reload and repeatability | Not started |
| P1-E | Real Jackal stationary validation | Not started; requires a separate approved real-robot procedure |
| P1-F | Real Jackal controlled 1–2 m test | Not started; explicit human approval and execution required |
| P1-G | Several short real navigation trials (Phase 1 experiment) | Not started |
| P1-H | Simulation-versus-real comparison | Not started |
| Freeze | Phase 1 PASS/freeze | Not eligible until P1-A through P1-H pass |

**Planned work:**

- [x] Audit the development workstation without changing the system
- [x] Confirm a clean ROS 2 Humble environment without unrelated workspace overlays
- [x] Document the selected Clearpath/Gazebo baseline and launch configuration
- [x] Create the repository ROS 2 workspace and validate an empty colcon build (0 packages)
- [x] Verify simulated Jackal and/or Husky bringup
- [x] Verify TF, odometry, and configured simulated sensor topics
- [x] Verify bounded no-motion SLAM Toolbox scan, map, and TF behavior
- [x] Resolve the packaged J100 Nav2 `lidar2d_0`/root-map incompatibility with the repository-owned `resource_aware_bringup` package
- [x] Verify bounded no-motion Nav2 runtime compatibility in simulation
- [x] Define and statically review the first controlled-motion Nav2 simulation protocol
- [x] Create and statically validate the separate first-motion safety profile, no-recovery behavior tree, watchdog, and mandatory RViz configuration
- [x] Correct and statically validate the watchdog subscription-ownership and idempotent-cleanup defect
- [x] Repeat P1-A after the watchdog cleanup fix; r03 stopped without motion after watchdog initialization/lifecycle readiness failed
- [x] Diagnose and statically validate the r03 lifecycle-readiness failure with bounded lost-request retry and exact per-node states
- [x] Repeat only stationary P1-A; r04 proved watchdog `READY`, 60 seconds of healthy stationary monitoring, and clean code-0 shutdown
- [x] Record controlled simulated navigation run r01 with one goal and its `aborted_for_safety` result
- [x] Diagnose, correct, and statically validate the complete stage-aware r01 post-terminal watchdog blocker
- [ ] Runtime-revalidate the corrected watchdog in a separately authorized P1-B rerun
- [ ] Pass P1-B only after that runtime revalidation satisfies every gate
- [ ] Create a modular `resource_monitor` package
- [ ] Log CPU, RAM, temperature, process timing, and mission data without interacting with the GPU stack
- [x] Record the simulator smoke-test baseline, parameters, commands, and results

**Current Phase 1 state:** The paragraphs below preserve the gate chronology; readiness/failure statements inside earlier paragraphs describe their historical run state. The final P1-B paragraph and gate table above are authoritative for the current state.

The repository-owned `resource_aware_bringup` package passed static/build validation and prior no-motion runtime compatibility validation. During P1-A on 2026-08-28, visible Gazebo and RViz, SLAM map availability, TF/scan, all nine required Nav2 lifecycle nodes, both populated costmaps, the conservative 0.25 m/s and 0.40 rad/s profile, and watchdog readiness were demonstrated while the simulated J100 remained stationary throughout watchdog monitoring. No navigation goal, teleop input, or intentional velocity was sent. The bounded `/map` sample succeeded, but a separate 12-second rate probe received no refresh, so that historical P1-A run did not establish the protocol's map-freshness requirement.

P1-A nevertheless failed its safety gate. The live graph exposed three publishers on `/j100_0000/cmd_vel`: the Nav2 velocity smoother, the wait-only behavior server, and the Clearpath Gazebo command bridge. The visible Gazebo Teleop panel publishes Gazebo Transport `/j100_0000/cmd_vel`, which the bridge can inject into the ROS mux input independently of Nav2's conservative limits. The interactive-marker input also has a compatible publisher at mux priority 8, above Nav2/external priority 1. A separate ROS `/j100_0000/platform/cmd_vel` bridge targets the Gazebo model command topic if any publisher appears; none was present during P1-A, and its actuation effect was deliberately not exercised. The platform controller's velocity-limit enforcement flags are false. P1-B remains blocked until these command sources are isolated or otherwise made safe, map freshness is measured reliably, and a no-motion P1-A rerun passes.

A later repository-owned revision quarantined the known competing command paths, isolated the behavior-server output, and loaded controller-side conservative enforcement from repository configuration while leaving `/opt/ros/humble` and `/etc/clearpath` unchanged. Rerun `20260831T030341Z_j100_p1a-stationary-preflight_r02` demonstrated the effective isolated graph, enforced 0.25 m/s, 0.40 rad/s, and ±0.50 acceleration limits, wait-only/no-recovery runtime, repeated current map delivery, all nine active lifecycle nodes, visible Gazebo/RViz, and 60 seconds of stationary zero-command monitoring. The watchdog then raised an unhandled duplicate-subscription cleanup exception and its child exited 1 during requested Ctrl-C. Therefore P1-A still does not pass, P1-B remains blocked, and Phase 1 remains active.

Post-r02 static remediation now leaves subscription ownership with rclpy, makes node/context teardown idempotent, and passes focused cleanup tests plus a clean Humble package build. No full-stack runtime shutdown was executed, so the historical r02 result remains unchanged: P1-A is still failed and P1-B is still blocked pending a stationary teardown rerun.

Rerun `20260831T051823Z_j100_p1a-watchdog-shutdown_r03` repeated only the stationary stack in clean localhost-only domain 103. Visible Gazebo/RViz, robot stationarity, current SLAM map, TF, lidar, both costmaps, all nine independently queried active Nav2 lifecycle nodes, the isolated command path, and the 0.25 m/s, 0.40 rad/s, ±0.50 acceleration envelope passed before the watchdog gate. The corrected watchdog did not reproduce the r02 `ValueError`, but it never reached `READY`: its 20-second initialization timeout reported `lifecycle_ready=false`, invoked cancel-all/lifecycle-pause safety actions, and the child exited 42. No goal, intentional command, or unexpected velocity occurred. All task processes and windows were removed and the final graph was clear, but normal watchdog shutdown remains unproven. The run is classified `infrastructure_failure`; P1-A remains failed and P1-B remains blocked.

Post-r03 static diagnosis found that four correctly named `GetState` replies timed out in middleware delivery and the watchdog retained their pending futures forever, preventing any retry. The repository monitor now resolves the exact nine relative lifecycle-node names canonically under `/j100_0000`, excludes the non-lifecycle manager, distinguishes `UNKNOWN`, `DISCOVERING`, `INACTIVE`, `ACTIVE`, and `ERROR`, expires/detaches/cancels a lost request after the existing two-second lifecycle interval, retries at bounded cadence, and reports each blocker explicitly. All nine nodes must still provide fresh ACTIVE state ID 3 before `READY`; the 20-second monotonic initialization deadline, five-second stationary gate, post-ready fail-safe behavior, motion thresholds, and goal timeout are unchanged. Fifteen lifecycle tests, six cleanup tests, package-wide lint, clean-Humble build, and integrated colcon tests pass. No runtime was executed, so P1-A remains failed and P1-B remains blocked pending one stationary revalidation.

Rerun `20260831T150113Z_j100_p1a-stationary-preflight_r04` closed the stationary gate in clean localhost-only domain 104. Gazebo/RViz were visible with the J100 stationary; SLAM map freshness, TF, LiDAR, both costmaps, command isolation, controller enforcement, no-motion recoveries, and all nine independent lifecycle states passed. The corrected watchdog tolerated service-discovery delay, logged all nine required nodes ACTIVE, reached `READY`, remained healthy during a complete 60-second zero-command sample, and exited normally with child and wrapper status 0. No timeout, lost-future lockup, duplicate cleanup, `ValueError`, `ExternalShutdownException`, unexpected command, goal, or motion occurred. Ordered teardown left no task node or GUI. P1-A is **PASS** and P1-B is ready but was not executed; Phase 1 remains active until P1-B through P1-H pass.

P1-B run `20260831T182123Z_j100_warehouse_p1b_r01` then passed every pre-motion gate and sent exactly one live-map-selected 1.0 m forward goal in clean localhost-only domain 105. Nav2 returned `SUCCEEDED` in 3.361 seconds with velocity commands inside the conservative envelope and final platform-controller acceleration at the enforced 0.50 limits, plus three replans, no recovery, and no TF/lifecycle/corridor failure. Independent visual, zero-command, and raw/filtered odometry evidence showed the robot stopped, while formal watchdog stop confirmation did not complete. The watchdog latched `COMMAND_STOP_TIMEOUT`: upstream `/cmd_vel_nav` retained zero but did not publish a new post-terminal zero, although every required downstream command stage published fresh zero. It confirmed cancellation services and lifecycle pause but did not complete its stop-confirmation event or automatic exit. Classification precedence makes r01 `aborted_for_safety`; a later Gazebo GUI teardown fault also prevents a clean-shutdown PASS. The bag, one-goal guard, live-goal evidence, action transcript, metrics, and immutable log entry are preserved. P1-B remains **NOT PASSED**, P1-C is blocked, and no second motion run or physical-robot work is authorized.

Post-r01 analysis found an asynchronous stage-ownership mismatch: the final upstream `/cmd_vel_nav` zero preceded terminal status by 0.039 seconds, while the smoothed/muxed stages legitimately decelerated until +0.267 seconds and final controller output until +0.318 seconds. Commit `ff3e317` handled upstream quiescence but still treated those bounded downstream samples as post-terminal reactivation, so it was incomplete. The watchdog now accepts the recent retained zero only for the exact non-actuating upstream source after an ordinary terminal; downstream stages may converge until their first fresh zero within the unchanged 1.0-second deadline, after which any nonzero is a sticky fail-safe violation. Stale command evidence, missed zero deadlines, raw or filtered motion/staleness, and late settling remain fail-safe. Abort phases still require explicit fresh zeros from every active stage. The 2.0-second odometry settle deadline, two-second hold, motion/profile thresholds, publisher/lifecycle/clock checks, cancel/pause behavior, exit 42 latch, normal exit 0, and lack of motion publishers/action clients are unchanged. An exact r01 timeline replay and focused failure tests pass, along with clean-Humble build and integrated tests, without runtime execution. This is static evidence only: r01 remains `aborted_for_safety`, P1-B remains **NOT PASSED**, and P1-C remains blocked pending a separately authorized rerun.

**Completion gate:** P1-A through P1-H all pass; the simulation baseline, approved real-Jackal stationary and short-motion validations, several short real trials, and simulation-versus-real comparison are documented; permitted CPU-side resource data are recorded reproducibly; and an explicit Phase 1 PASS/freeze decision is entered. A simulated navigation success alone cannot complete Phase 1.

---

## Phase 2: Local Terrain Traversability

**Status:** Planned

**Goal:** Estimate local terrain traversability from onboard sensing and robot response.

**Candidate inputs:**

- LiDAR geometry, slope, and roughness
- camera observations
- odometry and IMU response
- commanded versus achieved motion
- platform-specific state

**Planned outputs:**

- a local traversability map with documented units and confidence
- a ROS-facing interface usable by Nav2 and data logging
- evaluation against labeled or physically measured terrain

**Phase-specific technical gate:** The local estimate improves a defined traversability or navigation metric over a geometry-only/local-costmap baseline in repeatable simulation trials.

---

## Phase 3: Aerial Feature Pipeline

**Status:** Planned

**Goal:** Build a reproducible geospatial feature pipeline and compare aerial representations without assuming a winner.

**Planned work:**

- define imagery provenance, coordinate reference systems, and tiling
- align robot observations with aerial pixels or tiles
- extract and cache comparable DINOv2, DINOv2 with JAFAR, and DINOv3 features
- compare resolution, predictive utility, latency, storage, and robustness
- document CPU/GPU execution requirements before any model execution; GPU use remains prohibited without explicit approval

**Phase-specific technical gate:** A versioned dataset can be transformed reproducibly into aligned feature products, and the three candidate feature approaches have a documented comparison protocol.

---

## Phase 4: Global Aerial Traversability Prediction

**Status:** Planned

**Goal:** Use sparse robot observations and aerial features to predict terrain cost beyond the locally observed area.

**Candidate baselines:**

- Random Forest
- XGBoost
- MLP
- Gaussian Process Regression or another uncertainty-aware method after baseline models

**Planned outputs:**

- predicted global traversability map
- calibrated uncertainty or confidence map
- fallback behavior for absent, stale, or out-of-distribution priors

**Phase-specific technical gate:** Held-out spatial evaluation demonstrates predictive value beyond simple geographic or image-only baselines, with uncertainty and failure cases reported.

---

## Phase 5: Terrain-Dependent Energy Prediction

**Status:** Planned

**Goal:** Predict energy consumption from terrain, route geometry, motion, and robot state.

**Candidate inputs:**

- path distance and slope
- terrain representation
- linear and angular speed
- turning behavior
- voltage, current, power, and accumulated energy
- robot platform and payload configuration

**Planned outputs:**

- energy-per-metre and route-energy estimates
- prediction uncertainty and platform-specific calibration
- estimated return energy plus a configurable safety reserve

**Phase-specific technical gate:** The model outperforms a distance-only energy baseline on held-out routes and provides sufficiently calibrated route estimates for planner experiments.

---

## Phase 6: Resource-Aware Frontier Exploration

**Status:** Planned

**Goal:** Implement and evaluate a classical, interpretable frontier planner using information gain, travel cost, traversability, energy, and compute cost.

**Planned capabilities:**

- frontier detection and candidate filtering
- weighted utility scoring
- feasibility and return-energy constraints
- local-only fallback when aerial priors are unavailable
- normal, moderate-resource, and low-resource modes
- rate and workload adaptation under compute constraints

**Phase-specific technical gate:** In controlled simulation, the planner is compared with B0-B3 baselines and demonstrates measurable benefit on predefined coverage, energy, compute, risk, or mission-success metrics. RL/CMDP is not a prerequisite and will not replace this baseline before it is validated.

---

## Phase 7: HERCULES Large-Scale Simulation

**Status:** Planned

**Goal:** Evaluate the system in large, photorealistic off-road environments with aerial and onboard viewpoints.

**Planned environment:**

- Unreal Engine
- HERCULES
- AirSim/Cosys-AirSim
- ROS 2 integration

**Candidate data products:**

- georeferenced aerial imagery
- first-person imagery
- LiDAR, depth, and segmentation
- pose and vehicle response
- traversability and energy labels

**Phase-specific technical gate:** A documented multi-environment campaign produces reproducible datasets and statistically meaningful comparisons of the staged planners and ablations.

---

## Phase 8: Integrated End-to-End Validation

**Status:** Planned

**Goal:** Validate the integrated frozen system end to end, including final approved Jackal and justified Husky field work, and consolidate the simulation-versus-real evidence from every prior phase.

The Phase 8 field campaign is additional to, and does not replace, the mandatory real-Jackal gates in Phases 1-7. Real validation is not deferred until Phase 8.

**Sequence:**

1. Complete integrated simulation/offline validation and safety review.
2. Repeat integrated real-Jackal stationary validation.
3. Complete an explicitly approved controlled real-Jackal short-motion test.
4. Conduct the approved integrated field experiment, extending to Husky only where justified.
5. Compare integrated simulation and real measurements.
6. Record the final PASS/freeze decision.
7. Conclude the staged roadmap and proceed to final reporting rather than an unplanned next implementation phase.

**Planned outputs:**

- experimental plots and statistical comparisons
- feature and planner ablations
- simulation-to-real analysis
- documented failures and interventions
- technical report and research paper draft

**Completion gate:** Approved real-world trials reproduce the core safety, navigation, and resource-aware findings with complete experiment records. No command capable of moving a physical robot may be executed automatically.
