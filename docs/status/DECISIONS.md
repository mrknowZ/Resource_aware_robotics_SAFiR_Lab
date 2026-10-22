# Decision Log

Record durable research and architecture choices here. Add a new entry when a decision changes; do not rewrite the earlier entry. Each entry should include the date, status, rationale, and consequences.

## D-001: Begin with Classical Resource-Aware Frontier Planning

- Date: 2026-08-26
- Status: Accepted
- Decision: Develop and evaluate a classical resource-aware frontier planner before considering reinforcement learning (RL) or constrained Markov decision process (CMDP) approaches.
- Rationale: An interpretable classical baseline is necessary to isolate the effects of information gain, distance, traversability, energy, and compute cost.
- Consequence: RL/CMDP work remains outside the active phase until the classical baseline has been implemented and evaluated.

## D-002: Preserve Local Navigation Safety Authority

- Date: 2026-08-26
- Status: Accepted
- Decision: Local perception and Nav2 remain responsible for immediate collision avoidance and motion safety.
- Rationale: Global priors may be incomplete, stale, or lower resolution than onboard observations.
- Consequence: Aerial or global layers may influence long-range costs and goals but must not bypass local safety checks.

## D-003: Use Aerial Information as a Long-Range Prior

- Date: 2026-08-26
- Status: Accepted
- Decision: Aerial and satellite information provides long-range prior information for traversability, energy, and exploration utility.
- Rationale: Global imagery can guide exploration beyond the local sensor horizon while onboard sensing corrects the prior near the robot.
- Consequence: Global predictions require confidence handling and must yield to local observations for immediate decisions.

## D-004: Compare Aerial Feature Alternatives Empirically

- Date: 2026-08-26
- Status: Accepted
- Decision: Evaluate DINOv2, DINOv2 with JAFAR, and DINOv3 satellite-image features rather than assuming one representation is best.
- Rationale: Their relative value for off-road traversability, data efficiency, spatial detail, compute cost, and transfer must be established experimentally.
- Consequence: The aerial-feature pipeline will expose common inputs, outputs, datasets, and metrics so the alternatives can be compared fairly.

## D-005: Assign HERCULES to Photorealistic and Aerial Simulation

- Date: 2026-08-26
- Status: Accepted
- Decision: Use HERCULES for large-scale photorealistic off-road and aerial-data simulation.
- Rationale: This separates high-fidelity dataset generation from the initial ROS/Nav2 baseline.
- Consequence: HERCULES integration begins only after the baseline phases required by `../plans/PHASES.md` are complete.

## D-006: Assign Clearpath/Gazebo to the ROS/Nav2 Baseline

- Date: 2026-08-26
- Status: Accepted
- Decision: Use Clearpath/Gazebo for ROS 2 interfaces, robot configuration, sensor validation, and Nav2 baseline testing.
- Rationale: It provides the smallest environment for validating the core navigation stack before introducing photorealistic simulation complexity.
- Consequence: Phase 1 acceptance tests are performed in the Clearpath/Gazebo simulation environment.

## D-007: Validate on Real Robots After Simulation

- Date: 2026-08-26
- Status: Accepted
- Decision: Real Jackal and Husky validation follows simulation validation.
- Rationale: Simulation should expose integration and safety problems before physical hardware is involved.
- Consequence: No physical-robot motion is authorized by the development plan; every physical motion action requires explicit human approval.

## D-008: Protect the GPU Software and Hardware Configuration

- Date: 2026-08-26
- Status: Accepted
- Decision: GPU/CUDA installation, removal, update, inspection, use, or configuration is prohibited unless the user explicitly approves it later.
- Rationale: The workstation GPU configuration must remain stable and outside the default project setup workflow.
- Consequence: CPU-only work may proceed. Any task requiring NVIDIA drivers, firmware, CUDA, `nvcc`, GPU packages, GPU settings, or GPU workloads must stop and request approval.

## D-009: Retain the Existing FAT32 Secondary Filesystem

- Date: 2026-08-26
- Status: Accepted — final storage decision
- Decision: Do not repartition, reformat, convert, repair, wipe, or otherwise modify `/dev/sda` at the filesystem or partition level. Retain its existing approximately 2 TB FAT32/vfat filesystem and limit approved bulk research data to its currently free space, recorded as approximately 1.1 TB at the time of this decision.
- Context: `/dev/sda` is a Seagate `ST24000NM002H-3KS133` with approximately 24 TB / 21.8 TiB physical capacity, mounted at `/media/holetown/F0FD-3C17`, with approximately 994 GB used and 1.1 TB free at the time of the decision.
- Rationale: Preserve the existing filesystem and protect unrelated data already stored on the disk. Reclaiming unused physical capacity is explicitly outside the project storage plan.
- Primary tier: Keep the Git repository, ROS 2 workspace and build outputs, source, environments, configuration, documentation, HERCULES/Unreal software, active experiment code, and small temporary data on the NVMe under `~/resource_aware_exploration/`.
- Secondary tier: Reserve `/media/holetown/F0FD-3C17/Research-SAFiR/` as the intended bulk-data root described in `../guides/DATA_MANAGEMENT.md`. A read-only check found no exact-path conflict, but the directory does not yet exist and must not be created without explicit approval.
- Consequence: Every future file stored on the FAT32 filesystem must remain below approximately 4 GB. ROS bags will require splitting, long camera recordings segmentation, point-cloud exports chunking, HERCULES outputs many smaller files, and large ML outputs a pre-save size check.
- Protection: Existing unrelated files must not be deleted or modified. Do not create storage symlinks or move repository files or datasets to the HDD without explicit approval.

## D-010: Own J100 Nav2 Compatibility Configuration in the Repository

- Date: 2026-08-26
- Status: Accepted
- Decision: Use the project-owned `resource_aware_bringup` package for the research J100 Nav2 compatibility configuration instead of editing installed Clearpath packages or `/etc/clearpath`.
- Upstream reference: `/opt/ros/humble/share/clearpath_nav2_demos/config/j100/nav2.yaml`, SHA-256 `9f4393828df40c8d880114995a62666c65bd803be999577f43914a0f19b52007`.
- Rationale: The stock Humble J100 profile configures both costmap observation sources for `sensors/lidar2d_0/scan` and resolves its namespaced map input to `/j100_0000/map`, while the verified research J100 exposes `/j100_0000/sensors/lidar3d_0/scan` as `sensor_msgs/msg/LaserScan` and the verified SLAM pipeline publishes `/map`.
- Exact parameter deviations: Change only the local voxel-layer and global obstacle-layer scan-topic leaves from `sensors/lidar2d_0/scan` to `sensors/lidar3d_0/scan`; preserve all other Clearpath J100 parameters and the `map`, `odom`, and `base_link` frame IDs.
- Launch policy: Push the explicit `j100_0000` namespace by default, remap both costmap-scoped lidar3d scan names to `/j100_0000/sensors/lidar3d_0/scan`, and remap `/j100_0000/map` to `/map`. Retain Nav2's relative TF remaps so the namespace continues to use `/j100_0000/tf` and `/j100_0000/tf_static`.
- Simulation-time policy: Keep `use_sim_time` configurable and default it to `true` for the active Phase 1 simulation baseline; this intentionally differs from the stock Clearpath launch default of `false`.
- Consequence: Installed Clearpath files remain immutable and reproducible, while project-specific compatibility is version-controlled. The package is J100-specific, does not dynamically validate the platform, and must complete a bounded no-motion runtime validation before any Nav2 baseline is claimed.

## D-011: Require Visible Gazebo and RViz Supervision for Simulation Motion

- Date: 2026-08-28
- Status: Accepted
- Decision: Every runtime simulation test involving robot movement must keep the Gazebo GUI and RViz2 open, visible, and available for continuous user monitoring. Motion-enabled simulation must not run headlessly.
- Required RViz evidence: When applicable, show RobotModel, TF, the lidar3d LaserScan, `/map`, local and global Nav2 costmaps, and the planned Nav2 path using verified topic names.
- Pre-goal gate: If the Gazebo GUI is absent, the robot is not visibly stationary, RViz fails, a required display is unavailable or incorrect, or the user cannot continue visual supervision, stop before sending any navigation goal.
- Rationale: The first motion baselines need independent visual evidence of model state, sensing, mapping, costmaps, path generation, and unexpected motion in addition to logged ROS telemetry.
- Consequence: The repository owns a visualization-only Phase 1 RViz profile with no goal-submission tool. Future motion protocols and experiment records must treat both visible GUIs as mandatory safety gates, not optional diagnostics.

## D-012: Use HERCULES Exclusively for Future Simulation Research

- Date: 2026-09-06
- Status: Accepted
- Decision: Stop all new Gazebo work. Preserve the existing Clearpath/Gazebo Fortress, Nav2, and watchdog baseline exactly as frozen historical evidence, but use only HERCULES for subsequent simulation integration, development, and research experiments.
- Supersedes: D-005 and D-006 only where they assign future simulation work between HERCULES and Gazebo. It does not rewrite, delete, invalidate, or authorize changes to completed Gazebo experiments or their frozen artifacts.
- Primary simulated platform: Integrate the laboratory's Clearpath Jackal J100 as a custom HERCULES skid-steer vehicle using the installed J100 description and the actual `j100-0000` configuration as the reference. A stock HERCULES Husky must not be represented as a Jackal result.
- Rationale: The project requires one photorealistic simulation environment for the remaining aerial-ground, perception, traversability, energy, exploration, and resource-aware planning research.
- Consequence: No future task may launch, extend, repair, retest, or otherwise use Gazebo unless the user explicitly reverses this decision. HERCULES work must remain isolated from `/opt/ros/humble`, `/etc/clearpath`, and the frozen repository-owned Fortress/Nav2/watchdog code. The official phase status remains unchanged; HERCULES readiness or simulation evidence alone does not mark any phase PASS.

## D-013: Parallelize Simulation-Track Development Across Phases

- Date: 2026-09-14
- Status: Accepted
- Decision: Simulation/offline development for Phases 2-8 may now proceed in parallel with each other and with Phase 1's remaining real-Jackal catch-up, instead of waiting for the prior phase to freeze. Per-phase requirements are unchanged: the Mandatory Phase Validation Sequence (simulation/offline validation first, then real-Jackal stationary validation, then a controlled real-Jackal short-motion test, then the phase experiment, then simulation-versus-real comparison, then documented PASS/freeze) still applies to every phase individually. No phase may execute a real-Jackal step before its own simulation validation is complete, and no phase may be marked PASS/frozen out of numeric order.
- Rationale: The project window is fixed at 12 weeks (2026-08-06 to 2026-11-02). As of 2026-09-14 (week 6 of 12, ~44% of total time elapsed), only Phase 1 has begun and it is not yet frozen — P1-B (sim motion) is unpassed and no real-Jackal gate (P1-E-H) has started. Strict serial phase execution cannot fit the remaining 7 weeks against 7.x remaining phases, each of which repeats the same real-hardware bottleneck that has already consumed 3+ weeks on Phase 1 alone.
- Consequence: `../plans/PHASES.md`'s original "Phases 2-8 are planned and must not be implemented automatically" rule is superseded to the extent that simulation/offline implementation on those phases may begin now, ahead of Phase 1's freeze. Real-Jackal execution for any phase beyond Phase 1 remains blocked until that phase's own simulation validation is complete and separately authorized, exactly as before — this decision changes development sequencing only, not the safety gates or the completion/freeze order.

## D-014: Prioritize UAV-Assisted Paper Reproduction and DINO Comparison

- Date: 2026-09-14
- Status: Accepted by the user in the project conversation.
- Decision: Make the UAV-assisted terrain-awareness reproduction and DINO feature extension the immediate workstream. Preserve ResNet18 as the paper baseline; use DINOv2 as the working extension choice pending a pinned checkpoint/configuration. Defer the broader resource-aware exploration deliverable.
- Consequence: ../plans/RESEARCH_SCOPE.md, ../plans/PROJECT_PLAN.md and the M1–M6 milestones govern current development. The former Phase-1-only implementation restriction is superseded, consistently with D-013. Original phase PASS/freeze evidence and physical safety gates are unchanged. D-012 still freezes Gazebo. No implementation, training result or physical experiment is implied by this documentation alignment.
- Limits: Mz/Momega first; Mp only with valid measured current/voltage. No automatic motion or onboard-service change. Preserve historical paths/evidence and distinguish reported field observations from locally verified artifacts.

## D-015: Include DINOv3 in the Paper Feature Comparison

- Date: 2026-09-14
- Status: Accepted — explicit user request in this conversation.
- Decision: M4 compares DINOv2 and DINOv3 feature regressors against the paper's ResNet18 baseline and a constant predictor. DINOv3 is no longer deferred. Preserve identical label definitions and site splits, comparable heads/budgets, and recorded checkpoint/license/preprocessing differences.
- Consequence: Persist this choice in AGENTS.md and ../plans/RESEARCH_SCOPE.md; update the active Mermaid diagrams. Neither DINO implementation or research training is claimed. M1–M3 data/safety prerequisites remain; this does not authorize field motion or mark any phase complete.

## D-016: Add Trajectory-Outcome Prediction to the Active Scope

- Date: 2026-10-01
- Status: Accepted by the user in the project conversation ("ok please", in reply to the plan and to the request for scope approval).
- Decision: Extend the active workstream with the trajectory-outcome model in ../plans/TRAJECTORY_OUTCOME_PLAN_2026-10-01.md: from the UAV aerial view and a reference trajectory (x, ẋ), for a fixed robot and fixed sensors, predict time, energy, discovered area, traversability (IMU vibration and speed loss ΔV) and risk (closest obstacle, tip-over). The terrain-awareness reproduction and DINO comparison remain the core and are its basis.
- Consequence: Energy (the paper's Mp) and discovered area move from deferred to planned; ../plans/RESEARCH_SCOPE.md points here. Work proceeds step by step through the plan's gates.
- Limits: Energy only from verified battery voltage and current; no proxy is called energy and energy is not inferred from vibration. Frontier exploration as a planner, degraded modes, JAFAR and reinforcement learning remain deferred. Simulation results are not Jackal results. No automatic motion of the physical robot.

## D-017: Return to the Resource-Aware Exploration Project

- Date: 2026-10-13
- Status: Accepted. The user asked in the project conversation to "move toward the original project, resource-aware robotics" (the internship project) and to update all documentation.
- Decision: The active objective is again the internship project in `../archive/pre_dino_alignment_20260914/PROJECT_PLAN.md`: resource-aware off-road exploration for the Jackal. It maximises the area discovered per unit of time, energy and compute while respecting terrain risk, and it uses an aerial prior together with local sensing. The supervisor's input/output list (D-016, `../field/PAPER_INPUTS_OUTPUTS.md`) becomes the per-candidate predictor that feeds the frontier utility. The paper reproduction and the DINO comparison (D-014, D-015) are complete as a workstream. Their code and results are kept as the aerial-prior component, and their open measurement items (camera mount, independent sites) remain open.
- Supersedes: D-014's "defer the broader resource-aware exploration deliverable". It also supersedes D-016's deferral of frontier exploration as a planner and of degraded modes.
- Consequence: `../plans/RESEARCH_SCOPE.md`, `../plans/PROJECT_PLAN.md`, `../plans/PHASES.md`, `README.md` and `AGENTS.md` were rewritten for this scope on 2026-10-13. The previous paper-scope versions are in git at commit `c4a692e0`. Development follows milestones R1–R7 and the staged baselines B0–B4.
- Limits: unchanged. HERCULES is the only simulator (D-012) and Gazebo stays frozen. There is no automatic motion of the physical robot. Energy is called energy only when it comes from verified battery voltage and current (the M6 audit is PARTIAL). Simulation results are not Jackal results. JAFAR and RL/CMDP remain deferred (D-001). Original Phase 1 is not marked passed.

## D-018: Fixed Input/Output Contract and Project Title

- Date: 2026-10-21
- Status: Accepted. Stated by the user in the project conversation: "I need these inputs and outputs, not more than that, not less", and asked that all documentation be corrected to match.
- Title: *Resource-Aware Off-Road Robotic Exploration Using Aerial Traversability Priors.*
- Decision: the predictor f and every document use exactly these items.
  - Inputs: (1) UAV aerial view; (2) robot type (kinodynamics), assumed fixed; (3) sensor configuration, assumed fixed; (4) trajectory reference (x, ẋ).
  - Output metrics: (1) time; (2) energy use with the current remaining battery; (3) discovered area (m²); (4) traversability: IMU and Δv between the reference and the real speed; (5) risk: LiDAR closest obstacle and the gyro for tip-over.
- Refines D-016:
  - The gyro-based measures (Mω, peak roll/pitch rate) move from traversability to the tip-over **risk**. Traversability is the IMU vibration (Mz) and Δv.
  - Energy is reported as energy used and the remaining battery (SoC).
  - The surface map, height map and image features are intermediate representations of input 1, not extra inputs.
  - Compute (CPU/GPU/RAM) is a run-level resource log, not a per-frontier output, and is not in U(f).
- Consequence: canonical definition in `../field/PAPER_INPUTS_OUTPUTS.md`. README, AGENTS.md, RESEARCH_SCOPE, PROJECT_PLAN, PHASES, CURRENT_STATUS, the I/O flowchart and the explorer/predictor labels were corrected on 2026-10-21. Dated plans, reports and results keep their original wording as history.
- Limits: unchanged from D-017. Energy in simulation stays **modelled**. Simulation results are not Jackal results. No automatic motion of the physical robot.
