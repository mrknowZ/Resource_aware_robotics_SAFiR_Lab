# SAFiR Codebase Visualization

> Scope update (2026-09-14): [RESEARCH_SCOPE.md](RESEARCH_SCOPE.md) governs the active paper/DINO workstream; [CURRENT_STATUS.md](CURRENT_STATUS.md) distinguishes current evidence from historical notes. Earlier phase restrictions and proposed architecture below are retained as historical context, not active scope.


This document is a source-backed view of the repository as it exists in Phase 1. Green elements are verified current components, yellow elements are partial/procedural or important constraints, gray dashed elements are proposed future work, and red elements are safety controls. A line marked *future* is not an implemented interface.

## Viewing Mermaid in VS Code

1. Open this Markdown file in VS Code.
2. Press `Ctrl+Shift+V` to open Markdown Preview.
3. If Mermaid does not render in the preview, manually enable or install a trusted VS Code extension that adds Mermaid support. No extension or package was installed while creating this document.

The reusable diagram sources are under [`docs/diagrams/`](diagrams/). The embedded versions below are kept identical to those standalone `.mmd` files.

## 1. High-level current and future system architecture

### Purpose

This diagram separates the working Phase 1 navigation baseline from planned perception, resource-aware planning, and real-robot validation. It preserves Nav2 and local perception as the immediate-safety layer while future global information supplies longer-range priors.

### Status

PARTIAL — the simulation, mapping, Nav2, safety-profile, watchdog, and visualization blocks are current; research and real-robot blocks are future.

### Source

- `docs/ARCHITECTURE.md`
- `docs/PROJECT_PLAN.md`
- `docs/PHASES.md`
- `docs/DECISIONS.md`
- `docs/CURRENT_STATUS.md`
- `ros2_ws/src/resource_aware_bringup/`

Standalone source: [`01_system_architecture.mmd`](diagrams/01_system_architecture.mmd)

```mermaid
flowchart TD
    classDef current fill:#d8f3dc,stroke:#2d6a4f,color:#102a1d
    classDef partial fill:#fff3bf,stroke:#b08900,color:#3d3300
    classDef future fill:#e7e7e7,stroke:#6c757d,color:#343a40,stroke-dasharray: 5 5
    classDef safety fill:#ffd6d6,stroke:#b02a37,color:#4a1016

    subgraph SIM["SIMULATION"]
        GZ["Gazebo Fortress<br/>warehouse world"]:::current
        J100["Clearpath J100 model<br/>simulated wheels"]:::current
        SIMSENS["VLP-16 LiDAR and odometry"]:::current
        HERCULES["HERCULES photorealistic<br/>simulation integration"]:::future
        GZ --> J100 --> SIMSENS
    end

    subgraph PER["PERCEPTION"]
        SCAN["LaserScan<br/>current Phase 1 input"]:::current
        POINTS["PointCloud2<br/>published, not yet consumed"]:::partial
        CAM["D435 / camera perception<br/>proposed, not configured"]:::future
        GEOM["Slope, roughness and<br/>geometric traversability"]:::future
        VISTRAV["Visual features and<br/>visual traversability"]:::future
    end
V
    subgraph MAP["MAPPING"]
        SLAM["SLAM Toolbox<br/>2D map and map-to-odom TF"]:::current
        MAPTOPIC["/map"]:::current
        COSTMAPS["Nav2 local and global costmaps"]:::current
        ELEV["Elevation / 2.5D terrain map"]:::future
        SLAM --> MAPTOPIC --> COSTMAPS
    end

    subgraph NAV["NAVIGATION"]
        NAV2["Nav2 first-motion baseline"]:::current
        DWB["DWB controller"]:::current
        VSMOOTH["Velocity smoother"]:::current
        PLATFORM["Platform controller"]:::current
        FRONTIERS["Frontier detection<br/>and exploration"]:::future
        RAPLANNER["Resource-aware planner"]:::future
        DEGRADED["Degraded-mode manager"]:::future
        NAV2 --> DWB --> VSMOOTH --> PLATFORM
    end

    subgraph SAFE["SAFETY"]
        PROFILE["Conservative profiles<br/>and isolated command sources"]:::safety
        WATCH["Independent watchdog<br/>detect, cancel, pause, verify stop"]:::safety
        VIS["Gazebo plus RViz<br/>mandatory motion-test gate"]:::safety
        GATE["Human-visible preflight<br/>and no-goal gate"]:::safety
    end

    subgraph RESEARCH["RESOURCE-AWARE RESEARCH — FUTURE"]
        AERIAL["Aerial priors<br/>DINOv2 / JAFAR / DINOv3"]:::future
        ENERGY["Terrain-dependent energy model"]:::future
        RESMON["CPU, RAM, temperature,<br/>process timing and mission data"]:::future
        UTILITY["Utility and feasibility evaluation"]:::future
        LOGGING["Experiment protocol and log<br/>current docs; runtime logger future"]:::partial
    end

    subgraph REAL["REAL ROBOT — FUTURE VALIDATION"]
        JACKAL["Clearpath Jackal"]:::future
        HUSKY["Clearpath Husky"]:::future
        HUMAN["Human approval and physical safety controls"]:::safety
    end

    SIMSENS --> SCAN
    SIMSENS --> POINTS
    SCAN --> SLAM
    SCAN --> COSTMAPS
    COSTMAPS --> NAV2
    PROFILE --> NAV2
    PLATFORM --> J100
    NAV2 --> WATCH
    VIS --> GATE
    WATCH --> GATE
    GATE -. authorizes one future test .-> NAV2
    HERCULES -. future synthetic data .-> POINTS
    HERCULES -. future synthetic data .-> CAM
    POINTS -. future input .-> GEOM
    CAM -. future input .-> VISTRAV
    GEOM -.-> ELEV
    GEOM -.-> ENERGY
    VISTRAV -.-> UTILITY
    ELEV -.-> FRONTIERS
    FRONTIERS -.-> UTILITY
    AERIAL -.-> UTILITY
    ENERGY -.-> UTILITY
    RESMON -.-> UTILITY
    ELEV -.-> UTILITY
    NAV2 --> LOGGING
    UTILITY -. future metrics .-> LOGGING
    UTILITY -.-> RAPLANNER
    DEGRADED -. policy and mode constraints .-> RAPLANNER
    RAPLANNER -. future Nav2 goals .-> NAV2
    HUMAN -. required approval .-> JACKAL
    HUMAN -. required approval .-> HUSKY
    JACKAL -. later LiDAR input .-> SCAN
    JACKAL -. later camera input .-> CAM
    HUSKY -. later LiDAR input .-> SCAN
    HUSKY -. later camera input .-> CAM
```

## 2. Current ROS 2 runtime graph

### Purpose

This is an important-node view of the runtime graph verified during the successful stationary P1-A preflight. It shows exact node and topic names without treating DWB as a node or the lifecycle manager as a lifecycle-managed node.

### Status

CURRENT — verified stationary runtime; commanded planning and motion remain untested.

### Source

- `docs/EXPERIMENT_LOG.md`
- `docs/environment_audit.md`
- `docs/EXPERIMENT_PROTOCOL.md`
- `ros2_ws/src/resource_aware_bringup/launch/j100_first_motion_simulation.launch.py`
- `ros2_ws/src/resource_aware_bringup/launch/j100_nav2_first_motion.launch.py`
- `ros2_ws/src/resource_aware_bringup/config/j100_first_motion_control.yaml`
- `ros2_ws/src/resource_aware_bringup/config/j100_nav2_first_motion.yaml`
- `ros2_ws/src/resource_aware_bringup/launch/j100_first_motion_watchdog.launch.py`
- `ros2_ws/src/resource_aware_bringup/launch/j100_phase1_rviz.launch.py`

Standalone source: [`02_ros2_runtime_graph.mmd`](diagrams/02_ros2_runtime_graph.mmd)

```mermaid
flowchart TD
    classDef node fill:#d8f3dc,stroke:#2d6a4f,color:#102a1d
    classDef topic fill:#e8f1ff,stroke:#315d9c,color:#10284a
    classDef auxiliary fill:#fff3bf,stroke:#b08900,color:#3d3300
    classDef isolated fill:#f1f1f1,stroke:#777,color:#333,stroke-dasharray: 5 5

    subgraph SIM["Verified simulator-side nodes"]
        GZ["Gazebo Fortress<br/>J100 warehouse"]:::node
        CLOCKBR["/clock_bridge"]:::node
        LIDARBR["/j100_0000/sensors/<br/>lidar3d_0_gz_bridge"]:::node
        ODOMBR["/j100_0000/<br/>odom_base_tf_bridge"]:::node
        EKF["/j100_0000/ekf_node"]:::node
        RSP["/j100_0000/<br/>robot_state_publisher"]:::node
        MUX["/j100_0000/twist_mux"]:::node
        PLATFORM["/j100_0000/<br/>platform_velocity_controller"]:::node
        CONTROL["/j100_0000/gz_ros2_control<br/>and controller_manager"]:::node
    end

    subgraph MAP["Mapping"]
        SLAM["/slam_toolbox"]:::node
    end

    subgraph NAV["Nav2 namespace /j100_0000"]
        BTN["/j100_0000/bt_navigator"]:::node
        PLAN["/j100_0000/planner_server"]:::node
        GC["/j100_0000/global_costmap/<br/>global_costmap"]:::node
        CTRL["/j100_0000/controller_server<br/>DWB FollowPath plugin"]:::node
        LC["/j100_0000/local_costmap/<br/>local_costmap"]:::node
        VS["/j100_0000/velocity_smoother"]:::node
        BEH["/j100_0000/behavior_server<br/>Wait only"]:::node
        PATHSM["/j100_0000/smoother_server"]:::auxiliary
        WAY["/j100_0000/waypoint_follower"]:::auxiliary
        LM["/j100_0000/lifecycle_manager_navigation<br/>manager, not a LifecycleNode"]:::auxiliary
    end

    WATCH["/j100_0000/<br/>first_motion_watchdog"]:::node
    RVIZ["/j100_nav2_phase1_rviz"]:::node

    TCLOCK["/clock"]:::topic
    TSCAN["/j100_0000/sensors/<br/>lidar3d_0/scan"]:::topic
    TPOINTS["/j100_0000/sensors/<br/>lidar3d_0/points<br/>no Phase 1 consumer"]:::auxiliary
    TODOM["/j100_0000/platform/odom"]:::topic
    TFILT["/j100_0000/platform/<br/>odom/filtered"]:::topic
    TTF["/j100_0000/tf and tf_static"]:::topic
    TMAP["/map and /map_metadata"]:::topic
    TGC["/j100_0000/global_costmap/costmap"]:::topic
    TLC["/j100_0000/local_costmap/costmap"]:::topic
    TPATH["/j100_0000/plan"]:::topic
    TNAV["/j100_0000/cmd_vel_nav"]:::topic
    TSMOOTH["/j100_0000/cmd_vel"]:::topic
    TPLAT["/j100_0000/platform/<br/>cmd_vel_unstamped"]:::topic
    TOUT["/j100_0000/platform_velocity_controller/<br/>cmd_vel_out<br/>limited-command telemetry"]:::topic
    STATUS["/j100_0000/navigate_to_pose/<br/>_action/status"]:::topic
    EVENT["/j100_0000/<br/>first_motion_watchdog/event JSON"]:::topic
    QUAR["quarantined Gazebo, marker,<br/>joy and direct-model sources"]:::isolated
    DEAD["isolated topics / disabled inputs<br/>NO actuator connection"]:::isolated

    GZ --> CLOCKBR --> TCLOCK
    GZ --> LIDARBR
    LIDARBR --> TSCAN
    LIDARBR --> TPOINTS
    PLATFORM --> TODOM --> EKF --> TFILT
    GZ --> ODOMBR --> TTF
    EKF --> TTF
    RSP --> TTF
    TSCAN --> SLAM
    TTF -. odom-to-base lookup .-> SLAM
    SLAM --> TMAP
    SLAM --> TTF
    TSCAN --> GC
    TSCAN --> LC
    TMAP --> GC
    TMAP --> LC
    TTF --> GC
    TTF --> LC
    GC --> TGC
    LC --> TLC
    GC -- in-process costmap API --> PLAN
    PLAN --> TPATH
    LC -- in-process costmap API --> CTRL
    BTN -- ComputePathToPose action --> PLAN
    PLAN -. computed path action result .-> BTN
    BTN -- FollowPath action --> CTRL
    CTRL --> TNAV --> VS --> TSMOOTH --> MUX --> TPLAT --> PLATFORM
    PLATFORM -. joint command interfaces .-> CONTROL
    CONTROL -. simulated hardware .-> GZ
    LM -. manages .-> BTN
    LM -. manages .-> PLAN
    LM -. manages .-> CTRL
    LM -. manages .-> VS
    LM -. manages .-> BEH
    LM -. manages .-> PATHSM
    LM -. manages .-> WAY
    CTRL -. hosts and transitions child LifecycleNode .-> LC
    PLAN -. hosts and transitions child LifecycleNode .-> GC
    QUAR --> DEAD
    TCLOCK --> WATCH
    TODOM --> WATCH
    TFILT --> WATCH
    TNAV --> WATCH
    TSMOOTH --> WATCH
    TPLAT --> WATCH
    PLATFORM -. publishes .-> TOUT
    TOUT --> WATCH
    BTN --> STATUS
    STATUS --> WATCH
    WATCH --> EVENT
    TMAP --> RVIZ
    TSCAN --> RVIZ
    TTF --> RVIZ
    TGC --> RVIZ
    TLC --> RVIZ
    TPATH --> RVIZ
```

## 3. Bringup and no-goal safety flow

### Purpose

This diagram records the operator-owned startup order and the gates that must pass before any later P1-B goal. The repository currently supplies separate launch files rather than one orchestration launch.

### Status

CURRENT for P1-A; FUTURE at the final P1-B transition.

### Source

- `docs/EXPERIMENT_PROTOCOL.md`
- `docs/EXPERIMENT_LOG.md`
- `ros2_ws/src/resource_aware_bringup/launch/j100_first_motion_simulation.launch.py`
- `ros2_ws/src/resource_aware_bringup/launch/j100_nav2_first_motion.launch.py`
- `ros2_ws/src/resource_aware_bringup/launch/j100_first_motion_watchdog.launch.py`
- `ros2_ws/src/resource_aware_bringup/launch/j100_phase1_rviz.launch.py`

Standalone source: [`03_bringup_launch_flow.mmd`](diagrams/03_bringup_launch_flow.mmd)

```mermaid
flowchart TD
    classDef step fill:#d8f3dc,stroke:#2d6a4f,color:#102a1d
    classDef gate fill:#fff3bf,stroke:#b08900,color:#3d3300
    classDef stop fill:#ffd6d6,stroke:#b02a37,color:#4a1016
    classDef future fill:#e7e7e7,stroke:#6c757d,color:#343a40,stroke-dasharray: 5 5

    START["Clean ROS 2 Humble shell<br/>source repository overlay"]:::step
    SIM["Operator launches<br/>j100_first_motion_simulation.launch.py"]:::step
    INSTALLED["Includes installed clearpath_gz<br/>warehouse simulation"]:::step
    SIMGATE{"Gazebo visible and<br/>J100 stationary?"}:::gate
    SLAM["Operator launches packaged<br/>SLAM Toolbox with verified remaps"]:::step
    MAPGATE{"Fresh /map, scan and<br/>map-to-odom-to-base_link TF?"}:::gate
    NAV["Operator launches<br/>j100_nav2_first_motion.launch.py"]:::step
    RVIZ["Operator separately launches<br/>j100_phase1_rviz.launch.py"]:::step
    NAVGATE{"RViz visible, nine lifecycle nodes ACTIVE,<br/>costmaps healthy, limits loaded?"}:::gate
    WATCH["Operator separately launches<br/>j100_first_motion_watchdog.launch.py"]:::step
    READYGATE{"Watchdog READY after<br/>stationary qualification?"}:::gate
    P1A["P1-A stationary preflight<br/>PASS and clean shutdown"]:::step
    P1B["P1-B: choose one safe 1–2 m goal<br/>and execute only under its protocol"]:::future
    NOGO["NO-GOAL SAFETY GATE<br/>send no goal; investigate and shut down"]:::stop

    START --> SIM --> INSTALLED --> SIMGATE
    SIMGATE -- No --> NOGO
    SIMGATE -- Yes --> SLAM --> MAPGATE
    MAPGATE -- No --> NOGO
    MAPGATE -- Yes --> NAV --> RVIZ --> NAVGATE
    NAVGATE -- No --> NOGO
    NAVGATE -- Yes --> WATCH --> READYGATE
    READYGATE -- No --> NOGO
    READYGATE -- Yes --> P1A
    P1A -. separate future authorized task .-> P1B

    NOTE["There is no single repository launch that<br/>orchestrates this entire sequence."]:::gate
    NOTE -. documents operator ownership .-> START
```

## 4. Navigation command and enforcement chain

### Purpose

This diagram identifies the sole intended autonomous actuator path for the first-motion profile and separates enforcement, source selection, monitoring, and telemetry. It also makes the isolated alternate sources visible rather than silently omitting them.

### Status

CURRENT configuration and stationary graph; end-to-end commanded motion is not yet runtime-validated.

### Source

- `ros2_ws/src/resource_aware_bringup/config/j100_nav2_first_motion.yaml`
- `ros2_ws/src/resource_aware_bringup/config/j100_first_motion_control.yaml`
- `ros2_ws/src/resource_aware_bringup/behavior_trees/j100_first_motion_no_recovery.xml`
- `ros2_ws/src/resource_aware_bringup/launch/j100_first_motion_simulation.launch.py`
- `ros2_ws/src/resource_aware_bringup/launch/j100_nav2_first_motion.launch.py`
- `docs/EXPERIMENT_LOG.md`

Standalone source: [`04_navigation_command_chain.mmd`](diagrams/04_navigation_command_chain.mmd)

```mermaid
flowchart TD
    classDef nav fill:#d8f3dc,stroke:#2d6a4f,color:#102a1d
    classDef limit fill:#fff3bf,stroke:#b08900,color:#3d3300
    classDef safety fill:#ffd6d6,stroke:#b02a37,color:#4a1016
    classDef isolated fill:#f1f1f1,stroke:#777,color:#333,stroke-dasharray: 5 5
    classDef topic fill:#e8f1ff,stroke:#315d9c,color:#10284a

    GOAL["NavigateToPose<br/>one future P1-B goal"]:::topic
    BT["bt_navigator<br/>no-recovery BT"]:::nav
    PLANNER["planner_server<br/>Navfn GridBased"]:::nav
    PLAN["/j100_0000/plan"]:::topic
    RVIZPLAN["RViz planned-path display"]:::topic
    DWB["controller_server / DWB<br/>vx <= 0.25 m/s; abs(wz) <= 0.40 rad/s<br/>ax/decel = +/-0.50 m/s²<br/>aw/decel = +/-0.50 rad/s²"]:::limit
    RAW["/j100_0000/cmd_vel_nav"]:::topic
    SMOOTHER["velocity_smoother<br/>20 Hz, OPEN_LOOP<br/>vx 0..0.25; wz -0.40..0.40<br/>linear/angular accel and decel +/-0.50"]:::limit
    SMOOTH["/j100_0000/cmd_vel"]:::topic
    MUX["twist_mux<br/>first-motion inputs isolated"]:::safety
    PLATFORMTOPIC["/j100_0000/platform/<br/>cmd_vel_unstamped"]:::topic
    PLATFORM["platform_velocity_controller<br/>velocity and acceleration enforcement<br/>same 0.25 / 0.40 / +/-0.50 envelope"]:::limit
    WHEELS["simulated wheels"]:::nav

    GOAL -- NavigateToPose action goal --> BT
    BT -- ComputePathToPose action --> PLANNER
    PLANNER -. computed path action result .-> BT
    PLANNER --> PLAN
    PLAN -. visualization only .-> RVIZPLAN
    BT -- FollowPath action --> DWB
    DWB --> RAW --> SMOOTHER --> SMOOTH --> MUX --> PLATFORMTOPIC --> PLATFORM
    PLATFORM -. joint command interfaces .-> WHEELS

    ISOLATED["Gazebo teleop, marker, joy, RC,<br/>direct-model and behavior cmd_vel"]:::isolated
    QUARANTINE["isolated topic namespaces<br/>or disabled mux inputs<br/>NO actuator connection"]:::isolated
    ISOLATED --> QUARANTINE

    ALT["/j100_0000/platform/cmd_vel<br/>dormant alternate path monitored"]:::isolated
    ALT --> QUARANTINE

    TELEMETRY["platform_velocity_controller/cmd_vel_out<br/>limited-command telemetry only"]:::topic
    PLATFORM -. publishes .-> TELEMETRY

    WATCH["Watchdog<br/>on abort: cancel both action families<br/>plus lifecycle-manager PAUSE;<br/>does not clamp velocity"]:::safety
    RAW -. observed .-> WATCH
    SMOOTH -. observed .-> WATCH
    PLATFORMTOPIC -. observed .-> WATCH
    TELEMETRY -. observed .-> WATCH
    ALT -. observed .-> WATCH
```

## 5. SLAM, TF, and costmap dataflow

### Purpose

This diagram follows live LaserScan and odometry-derived TF into SLAM, the exact validated frame chain, and both Nav2 costmaps. PointCloud2 is shown as published but deliberately disconnected from the current Phase 1 data path.

### Status

CURRENT for LaserScan-based mapping and costmaps; FUTURE for point-cloud terrain processing.

### Source

- `docs/EXPERIMENT_LOG.md`
- `docs/CURRENT_STATUS.md`
- `ros2_ws/src/resource_aware_bringup/config/j100_nav2_first_motion.yaml`
- `ros2_ws/src/resource_aware_bringup/launch/j100_nav2_first_motion.launch.py`
- `ros2_ws/src/resource_aware_bringup/src/j100_map_freshness_probe.cpp`

Standalone source: [`05_slam_tf_costmap_dataflow.mmd`](diagrams/05_slam_tf_costmap_dataflow.mmd)

```mermaid
flowchart TD
    classDef current fill:#d8f3dc,stroke:#2d6a4f,color:#102a1d
    classDef topic fill:#e8f1ff,stroke:#315d9c,color:#10284a
    classDef frame fill:#fff3bf,stroke:#b08900,color:#3d3300
    classDef future fill:#e7e7e7,stroke:#6c757d,color:#343a40,stroke-dasharray: 5 5

    LIDAR["VLP-16 Gazebo bridge"]:::current
    SCAN["LaserScan<br/>/j100_0000/sensors/lidar3d_0/scan"]:::topic
    POINTS["PointCloud2<br/>/j100_0000/sensors/lidar3d_0/points"]:::topic
    PLATFORM["/j100_0000/<br/>platform_velocity_controller"]:::current
    RAWODOM["/j100_0000/platform/odom"]:::topic
    EKF["/j100_0000/ekf_node"]:::current
    ODOMBR["/j100_0000/odom_base_tf_bridge"]:::current
    RSP["/j100_0000/robot_state_publisher"]:::current
    FILTODOM["/j100_0000/platform/odom/filtered"]:::topic
    SLAM["/slam_toolbox<br/>packaged async node, manual launch"]:::current
    MAP["/map and /map_metadata"]:::topic
    TF["/j100_0000/tf and tf_static"]:::topic

    subgraph FRAMES["Exact validated frame chain"]
        F1["map"]:::frame --> F2["odom"]:::frame --> F3["base_link"]:::frame --> F4["chassis_link"]:::frame --> F5["default_mount"]:::frame --> F6["lidar3d_0_link"]:::frame --> F7["lidar3d_0_laser"]:::frame
    end

    subgraph COSTMAPS["Nav2 costmaps"]
        GLOBAL["global_costmap<br/>frame map<br/>static + obstacle + inflation"]:::current
        LOCAL["local_costmap<br/>frame odom, rolling 5 x 5 m<br/>static + voxel + inflation"]:::current
    end

    PLANNER["planner_server / Navfn"]:::current
    CONTROLLER["controller_server / DWB"]:::current
    TERRAIN["Future point-cloud terrain<br/>and elevation processing"]:::future

    LIDAR --> SCAN
    LIDAR --> POINTS
    PLATFORM --> RAWODOM --> EKF --> FILTODOM
    EKF -- odom-to-base transform participant --> TF
    ODOMBR -- simulator transform bridge --> TF
    RSP -- fixed robot and sensor joints --> TF
    SCAN --> SLAM
    TF -. odom-to-base lookup .-> SLAM
    SLAM --> MAP
    SLAM -- map-to-odom transform --> TF
    TF -- carries validated frame tree --> F1
    MAP --> GLOBAL
    MAP --> LOCAL
    SCAN --> GLOBAL
    SCAN --> LOCAL
    TF --> GLOBAL
    TF --> LOCAL
    GLOBAL -- in-process costmap API --> PLANNER
    LOCAL -- in-process costmap API --> CONTROLLER
    POINTS -. not consumed in Phase 1 .-> TERRAIN
```

## 6. First-motion watchdog architecture

### Purpose

This diagram captures lifecycle discovery and retries, readiness qualification, continuous safety checks, and fail-safe abort actions. It explicitly distinguishes “never publishes motion or sends a goal” from the watchdog's intentional CancelGoal and lifecycle-pause service calls.

### Status

CURRENT — stationary readiness and clean shutdown passed at runtime; goal-time monitoring has not yet been exercised.

### Source

- `ros2_ws/src/resource_aware_bringup/scripts/j100_first_motion_watchdog.py`
- `ros2_ws/src/resource_aware_bringup/config/j100_first_motion_watchdog.yaml`
- `ros2_ws/src/resource_aware_bringup/launch/j100_first_motion_watchdog.launch.py`
- `ros2_ws/src/resource_aware_bringup/test/test_watchdog_lifecycle.py`
- `ros2_ws/src/resource_aware_bringup/test/test_watchdog_cleanup.py`
- `docs/EXPERIMENT_PROTOCOL.md`

Standalone source: [`06_watchdog_architecture.mmd`](diagrams/06_watchdog_architecture.mmd)

```mermaid
flowchart TD
    classDef input fill:#e8f1ff,stroke:#315d9c,color:#10284a
    classDef state fill:#fff3bf,stroke:#b08900,color:#3d3300
    classDef safe fill:#ffd6d6,stroke:#b02a37,color:#4a1016
    classDef current fill:#d8f3dc,stroke:#2d6a4f,color:#102a1d
    classDef limit fill:#f1f1f1,stroke:#777,color:#333,stroke-dasharray: 5 5

    subgraph INPUTS["Observed inputs and service discovery"]
        CLOCK["/clock"]:::input
        ODOM["raw and filtered odometry"]:::input
        CMDS["four Twist command topics<br/>plus controller telemetry"]:::input
        STATUS["NavigateToPose and<br/>NavigateThroughPoses status"]:::input
        GRAPH["required publishers,<br/>cancel services and pause service"]:::input
        GETSTATE["nine Lifecycle GetState services"]:::input
    end

    subgraph LIFE["Lifecycle readiness helper"]
        UNKNOWN["UNKNOWN"]:::state
        DISC["DISCOVERING<br/>service absent, request pending,<br/>or ACTIVE sample stale"]:::state
        INACTIVE["INACTIVE"]:::state
        ACTIVE["ACTIVE<br/>state id 3 and fresh"]:::current
        ERROR["ERROR<br/>expired, failed or malformed response"]:::safe
        RETRY["Detach/cancel expired future;<br/>retry on next 0.5 s poll"]:::state
        UNKNOWN --> DISC
        DISC --> ACTIVE
        DISC --> INACTIVE
        DISC -- expiry or response failure --> ERROR
        INACTIVE --> DISC
        ERROR --> RETRY --> DISC
        ACTIVE -- stale sample --> DISC
        ACTIVE -- fresh non-active reply --> INACTIVE
        ACTIVE -- expiry or response failure --> ERROR
        ACTIVE -- fresh ACTIVE reply --> ACTIVE
    end

    ALLACTIVE["All nine required nodes<br/>fresh and ACTIVE"]:::current
    INIT["Initialization<br/>20 s monotonic wall-clock deadline"]:::state
    QUALIFY["Require fresh advancing clock,<br/>both odometries, all nine ACTIVE,<br/>services and publishers, then 5 s<br/>within pre-goal stationarity limits"]:::current
    READY["READY"]:::current
    MONITOR["Monitor limits, pre-goal motion,<br/>reverse, rotation, freshness,<br/>lifecycle, endpoints, goal count,<br/>60 s goal timeout and stop settling"]:::current
    ABORT["ABORT event"]:::safe
    ACTIONS["Cancel both navigation action families<br/>and PAUSE Nav2 lifecycle manager;<br/>then verify the robot stops"]:::safe
    NORMALSTOP["Terminal goal plus<br/>confirmed post-goal stop"]:::current
    SIGINT["Idempotent normal Ctrl-C cleanup"]:::current
    ABORTSTOP["Abort-side stop verification<br/>confirmed or failed"]:::safe
    EXIT0["Normal shutdown<br/>exit code 0"]:::current
    EXIT42["Fail-safe abort shutdown<br/>exit code 42"]:::safe
    EVENTS["Transient-local JSON event publisher"]:::input
    NOMOTION["NO Twist publisher<br/>NO navigation-goal action client<br/>never commands robot motion"]:::limit
    EXTERNAL["Outside watchdog scope:<br/>TF, map, LiDAR, costmaps,<br/>clearance and progress"]:::limit
    OPGATE["Separate operator preflight<br/>and motion-authorization gate"]:::safe

    CLOCK --> INIT
    ODOM --> INIT
    CMDS --> INIT
    STATUS --> INIT
    GRAPH --> INIT
    GETSTATE --> UNKNOWN
    ACTIVE --> ALLACTIVE --> INIT
    INIT --> QUALIFY --> READY --> MONITOR
    INIT -- deadline or unsafe state --> ABORT
    MONITOR -- violation --> ABORT --> ACTIONS
    READY -- normal Ctrl-C --> SIGINT --> EXIT0
    MONITOR -- terminal status and stop settles --> NORMALSTOP --> EXIT0
    ACTIONS --> ABORTSTOP --> EXIT42
    ABORT --> EVENTS
    READY --> EVENTS
    MONITOR --> EVENTS
    ACTIONS --> EVENTS
    NORMALSTOP --> EVENTS
    ABORTSTOP --> EVENTS
    NOMOTION -. design invariant .-> MONITOR
    EXTERNAL -. passive probes and visible review .-> OPGATE
    READY -. required watchdog condition .-> OPGATE
```

## 7. Repository and package structure

### Purpose

This diagram distinguishes the one implemented ROS package and its owned assets from installed dependencies and empty future scaffolds. It prevents planned package names from being mistaken for current code.

### Status

CURRENT repository inventory with FUTURE scaffolds.

### Source

- `ros2_ws/src/resource_aware_bringup/CMakeLists.txt`
- `ros2_ws/src/resource_aware_bringup/package.xml`
- `AGENTS.md`
- repository tree inspected on 2026-08-31

Standalone source: [`07_package_structure.mmd`](diagrams/07_package_structure.mmd)

```mermaid
flowchart TD
    classDef current fill:#d8f3dc,stroke:#2d6a4f,color:#102a1d
    classDef docs fill:#e8f1ff,stroke:#315d9c,color:#10284a
    classDef scaffold fill:#f1f1f1,stroke:#777,color:#333,stroke-dasharray: 5 5
    classDef external fill:#fff3bf,stroke:#b08900,color:#3d3300

    ROOT["resource_aware_exploration/"]:::current
    DOCS["docs/<br/>plans, protocol, status,<br/>decisions and experiment records"]:::docs
    WS["ros2_ws/src/"]:::current
    PKG["resource_aware_bringup<br/>only implemented ROS package"]:::current
    LAUNCH["launch/<br/>simulation wrapper, Nav2,<br/>watchdog and RViz"]:::current
    CONFIG["config/<br/>normal Nav2, first-motion Nav2,<br/>controller and watchdog"]:::current
    BT["behavior_trees/<br/>two no-recovery BTs"]:::current
    RVIZ["rviz/<br/>Phase 1 display config"]:::current
    SCRIPTS["scripts/<br/>first-motion watchdog"]:::current
    CPP["src/<br/>passive map freshness probe"]:::current
    TESTS["test/<br/>watchdog lifecycle and cleanup"]:::current
    BUILD["CMakeLists.txt and package.xml"]:::current

    EXT["Installed dependencies<br/>Clearpath Gazebo, Nav2,<br/>SLAM Toolbox and ros_gz"]:::external
    ROOTCONFIG["config/jackal and config/husky<br/>empty robot-config scaffolds"]:::scaffold
    ROOTSCRIPTS["scripts/data, evaluation,<br/>visualization<br/>empty scaffolds"]:::scaffold
    ML["ml/aerial_features, traversability,<br/>energy and legacy empty paths<br/>future scaffolds"]:::scaffold
    SIM["simulation/clearpath and hercules<br/>empty scaffolds"]:::scaffold
    DATA["datasets, rosbags, features,<br/>experiments and results<br/>empty repository scaffolds"]:::scaffold
    FUTUREPKG["Planned ROS packages:<br/>resource_monitor, aerial_prior,<br/>traversability_mapper, energy_model,<br/>frontier_detector, resource_aware_planner,<br/>degraded_mode_manager"]:::scaffold

    ROOT --> DOCS
    ROOT --> WS --> PKG
    PKG --> LAUNCH
    PKG --> CONFIG
    PKG --> BT
    PKG --> RVIZ
    PKG --> SCRIPTS
    PKG --> CPP
    PKG --> TESTS
    PKG --> BUILD
    LAUNCH -. loads .-> CONFIG
    LAUNCH -. selects .-> BT
    LAUNCH -. starts .-> SCRIPTS
    LAUNCH -. opens .-> RVIZ
    CONFIG -. parameterizes .-> SCRIPTS
    TESTS -. validates .-> SCRIPTS
    BUILD -. builds and installs .-> CPP
    BUILD -. registers .-> TESTS
    LAUNCH --> EXT
    CONFIG --> EXT
    ROOT --> ROOTCONFIG
    ROOT --> ROOTSCRIPTS
    ROOT --> ML
    ROOT --> SIM
    ROOT --> DATA
    WS -. not created .-> FUTUREPKG
```

## 8. Phase 1 execution state

### Purpose

This state diagram records the completed stationary gate, the next controlled simulation test, the required real-robot stages, and the phase-freeze rule. It does not authorize P1-B or any physical motion.

### Status

CURRENT — P1-A passed; P1-B is READY/NEXT but unexecuted; later states are not started.

### Source

- `docs/PHASES.md`
- `docs/CURRENT_STATUS.md`
- `docs/EXPERIMENT_PROTOCOL.md`
- `docs/EXPERIMENT_LOG.md`
- `AGENTS.md`

Standalone source: [`08_phase1_execution_flow.mmd`](diagrams/08_phase1_execution_flow.mmd)

```mermaid
stateDiagram-v2
    [*] --> ENV
    state "Environment and clean Humble shell\nDONE" as ENV
    state "J100 Gazebo baseline\nDONE" as SIMBASE
    state "Stationary SLAM and TF\nDONE" as SLAMBASE
    state "Repository Nav2 compatibility\nDONE" as COMPAT
    state "Stationary Nav2 integration\nDONE" as NAVBASE
    state "Safety profile, source isolation and RViz\nDONE" as SAFETY
    state "Watchdog static and runtime readiness\nDONE" as WATCHDOG
    state "P1-A Stationary simulation preflight\nDONE / PASS" as P1A
    state "P1-B One controlled 1–2 m simulation goal\nCURRENT GATE / NEXT / not executed" as P1B
    state "P1-C Longer simulation navigation\nNOT STARTED" as P1C
    state "P1-D Map save/reload and repeatability\nNOT STARTED" as P1D
    state "P1-E Real Jackal stationary validation\nNOT STARTED; human-controlled" as P1E
    state "P1-F Real Jackal controlled 1–2 m test\nNOT STARTED; explicit approval required" as P1F
    state "P1-G Several short real navigation trials\nNOT STARTED" as P1G
    state "P1-H Simulation-vs-real comparison\nNOT STARTED" as P1H
    state "CPU-side resource monitor and reproducible mission data\nNOT STARTED / REQUIRED BEFORE FREEZE" as RESBASE
    state "Phase 1 PASS and freeze" as FREEZE
    state "Phase 2 Local terrain traversability\nBLOCKED until Phase 1 freeze" as P2

    ENV --> SIMBASE
    SIMBASE --> SLAMBASE
    SLAMBASE --> COMPAT
    COMPAT --> NAVBASE
    NAVBASE --> SAFETY
    SAFETY --> WATCHDOG
    WATCHDOG --> P1A
    P1A --> P1B: separate authorized task
    P1B --> P1C: controlled motion passes
    P1C --> P1D: longer navigation passes
    P1D --> P1E: simulation baseline repeatable
    P1E --> P1F: stationary real validation passes
    P1F --> P1G: controlled real motion passes
    P1G --> P1H: phase real experiments complete
    P1H --> RESBASE: comparison accepted
    RESBASE --> FREEZE: resource baseline accepted
    FREEZE --> P2

    note right of P1B
      Current project gate.
      No NavigateToPose has been sent
      under the controlled protocol.
    end note

    note right of FREEZE
      Every major phase must include
      simulation/offline validation,
      real stationary validation,
      controlled real short motion,
      phase experiment and comparison.
    end note
```

## 9. Future resource-aware research pipeline

### Purpose

This proposed pipeline connects local and aerial evidence, resource and energy estimates, frontier utility, degraded operation, and Nav2 execution. The current Nav2 baseline remains responsible for local planning, control, and immediate safety.

### Status

FUTURE — none of the research-model or resource-aware planning boxes are implemented in the current package.

### Source

- `docs/ARCHITECTURE.md`
- `docs/PROJECT_PLAN.md`
- `docs/PHASES.md`
- `docs/DECISIONS.md`
- `AGENTS.md`

Standalone source: [`09_future_research_architecture.mmd`](diagrams/09_future_research_architecture.mmd)

```mermaid
flowchart TD
    classDef future fill:#e7e7e7,stroke:#6c757d,color:#343a40,stroke-dasharray: 5 5
    classDef current fill:#d8f3dc,stroke:#2d6a4f,color:#102a1d
    classDef constraint fill:#fff3bf,stroke:#b08900,color:#3d3300

    LABEL["PROPOSED RESEARCH ARCHITECTURE<br/>NOT CURRENTLY IMPLEMENTED"]:::constraint

    subgraph AERIAL["Global aerial branch"]
        AERIALRGB["Satellite / UAV RGB"]:::future
        FEATURES["DINOv2<br/>DINOv2 plus JAFAR<br/>DINOv3"]:::future
        PRIOR["Global aerial<br/>traversability prior"]:::future
        AERIALRGB --> FEATURES --> PRIOR
    end

    subgraph GEOMETRY["Local geometry branch"]
        VLP["VLP-16 PointCloud2"]:::future
        GEOM["3D geometry and elevation"]:::future
        METRICS["Slope and roughness"]:::future
        GTRAV["Geometric traversability"]:::future
        VLP --> GEOM --> METRICS --> GTRAV
    end

    subgraph VISUAL["Local visual branch"]
        D435["RealSense D435 RGB<br/>proposed, not configured"]:::future
        VFEATURES["Visual features"]:::future
        VTRAV["Visual traversability"]:::future
        D435 --> VFEATURES --> VTRAV
    end

    ENERGY["Terrain-dependent energy model"]:::future
    RESOURCES["Resource monitor<br/>CPU, RAM, temperature, process timing"]:::future
    UNCERTAINTY["Prediction uncertainty<br/>and safety constraints"]:::constraint
    FUSION["Global prior plus local geometry<br/>plus local visual evidence"]:::future
    FRONTIERS["Frontier candidates<br/>and information gain"]:::future
    UTILITY["Visualization-brief utility<br/>U(f) = InformationGain - DistanceCost<br/>- TraversabilityCost - EnergyCost<br/>- ComputeCost - RiskCost"]:::future
    POLICY["Durable docs currently use I-D-T-E-C<br/>with risk and uncertainty as constraints;<br/>formula policy remains unresolved"]:::constraint
    PLANNER["Resource-aware frontier planner"]:::future
    DEGRADED["Degraded-mode policy<br/>adapt sensing, inference and planning"]:::future
    NAV2["Current Nav2 local planning,<br/>control and immediate safety"]:::current
    UGV["Future Jackal / Husky execution"]:::future
    OUTCOME["Coverage, mission time, path,<br/>energy, compute, risk and success metrics"]:::future
    COMPARE["HERCULES / Clearpath simulation<br/>versus real-robot comparison"]:::future

    LABEL --> AERIALRGB
    LABEL --> VLP
    LABEL --> D435
    PRIOR --> FUSION
    GTRAV --> FUSION
    VTRAV --> FUSION
    GTRAV --> ENERGY
    FUSION --> FRONTIERS --> UTILITY
    ENERGY --> UTILITY
    RESOURCES --> UTILITY
    RESOURCES --> DEGRADED
    UNCERTAINTY --> UTILITY
    POLICY -. discrepancy to resolve .-> UTILITY
    UTILITY --> PLANNER --> NAV2 --> UGV
    DEGRADED -. resource and mode policy .-> PLANNER
    UGV --> OUTCOME --> COMPARE
```

## Documented implementation discrepancies

- `docs/ARCHITECTURE.md` is a target architecture, not an implementation inventory. It does not yet describe the implemented `resource_aware_bringup` safety profiles, map probe, watchdog, RViz configuration, or manual multi-launch procedure.
- The current J100 has no configured camera. D435 input is user-proposed future work, and no camera interface is shown as current.
- SLAM uses the installed `slam_toolbox` executable with operator-supplied arguments and remaps; there is no repository-owned SLAM launch or configuration file.
- Logging is currently a protocol and experiment-recording responsibility, not a repository runtime logger node. The successful P1-A run did not collect a rosbag.
- The watchdog is not a preventive velocity interlock and does not inspect TF, map, LiDAR, costmaps, clearance, or progress directly. It observes command and odometry limits and can cancel navigation plus pause Nav2 after detecting an abort condition.
- `/j100_0000/plan` is the planner's visualization topic, not the controller's command input. The behavior tree passes the computed path from `ComputePathToPose` to `FollowPath` through Nav2 actions and blackboard data.
- `lifecycle_manager_navigation` directly manages seven top-level Nav2 lifecycle nodes. The watchdog checks nine because it also queries the two costmap lifecycle nodes owned by `controller_server` and `planner_server`.
- `smoother_server` and `velocity_smoother` are different nodes. The former is active but unused by the current no-recovery behavior tree; the latter is in the command chain.
- Recovery BT plugin libraries being available does not mean recovery motion is enabled. The first-motion behavior trees contain planning and following only, and `behavior_server` loads `Wait` only.
- Phase naming varies between “System Setup and Baselines” and “Baseline Navigation.” The detailed Phase 1 execution state in `docs/PHASES.md` is treated as authoritative here.
- Older prose in `docs/CURRENT_STATUS.md` describes a static-only hardening state, but the later P1-A runtime record supersedes it: P1-A is PASS and P1-B is READY/NEXT, not executed.
- P1-A completion does not make Phase 1 freeze-eligible. The controlled simulation and real-robot sequence, simulation-versus-real comparison, and reproducible CPU-side `resource_monitor` baseline remain incomplete.
- The visualization brief requests an explicit `RiskCost` subtraction, while the durable project formula is `I-D-T-E-C` and treats risk and uncertainty as feasibility constraints. The future diagram labels both formulations and leaves this policy discrepancy unresolved rather than silently changing the research definition.
- Empty `ml/`, `simulation/`, data, experiment, result, and planned-package paths are scaffolds, not implemented modules. The repository currently has one ROS package: `resource_aware_bringup`.
- The diagrams describe the inspected working tree, which already contained uncommitted Phase 1 documentation and `resource_aware_bringup` changes before this task. They should not be interpreted as an inventory of Git `HEAD` alone.
- The persistent per-phase real-validation rule supersedes older architecture wording that presents real robot validation only as a final project stage.

## Active paper/DINO workstream

The following is planned architecture, not completed implementation.

```mermaid
flowchart LR
  A[UAV images + calibration] --> P[Aligned terrain patches]
  I[Robot pose + IMU] --> P
  I --> L[Mz / Momega labels]
  P --> D[Grouped real / synthetic datasets]
  L --> D
  D --> B[ResNet18 baseline]
  D --> F[DINOv2 feature regression]
  B --> E[Held-out error and resource evaluation]
  F --> E
  E --> M[Terrain maps and offline routes]
  M --> V[Separately approved field validation]
```
