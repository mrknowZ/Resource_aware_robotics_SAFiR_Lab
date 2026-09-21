# HERCULES Investigation Report — Part 2: Risks, Comparison, Decision, Roadmap

> Scope update (2026-09-14): [../plans/RESEARCH_SCOPE.md](../plans/RESEARCH_SCOPE.md) governs the active paper/DINO workstream; [../status/CURRENT_STATUS.md](../status/CURRENT_STATUS.md) distinguishes current evidence from historical notes. Earlier phase restrictions and proposed architecture below are retained as historical context, not active scope.


## 10. Risks and Blockers

### Critical Blockers

| # | Blocker | Severity | Mitigation |
|---|---------|----------|------------|
| B1 | **Photorealistic environments not in repo** — desert/forest/city are UE Fab marketplace assets | HIGH | Must identify and acquire specific assets; cost/license unknown |
| B2 | **Epic Games account required** for UE5 download | MEDIUM | Free account, but adds authentication dependency |
| B3 | **GPU Vulkan support unverified** on this workstation | MEDIUM | Verify with read-only `vulkaninfo` before proceeding |
| B4 | **~100-200 GB disk** needed for UE5 + HERCULES | MEDIUM | Verify available space before install |
| B5 | **setup.sh runs `sudo apt-get install`** — modifies system | MEDIUM | Must audit and approve each package |

### Significant Risks

| # | Risk | Impact | Likelihood |
|---|------|--------|------------|
| R1 | Roadmap items are placeholders (Blueprints, experiment code) | Cannot reproduce paper's full experiments | HIGH |
| R2 | Skid-steer physics uses Chaos engine, "can behave unrealistic at times" (docs) | UGV dynamics may not match real Jackal/Husky | MEDIUM |
| R3 | RPC interface maxes at 50 Hz (docs) | May limit real-time closed-loop control rate | MEDIUM |
| R4 | Very new project (paper June 2026) — no independent reproduction evidence | Community support limited (20 stars, 0 issues) | HIGH |
| R5 | UE5 build complexity — long compile times, large binaries | Development iteration slower than Gazebo | MEDIUM |
| R6 | No Nav2 integration — HERCULES has its own navigation stack | Cannot directly reuse existing Nav2 work | HIGH |
| R7 | ROS 2 docs mention "tested on Iron" but README says Humble — potential inconsistency | Minor API differences possible | LOW |

### Non-Blockers (Favorable)

- MIT License — no restrictions
- No CUDA required for core simulator
- Ubuntu 22.04 + ROS 2 Humble — matches our environment exactly
- Husky included natively — no custom robot modeling needed
- Python 3.10 — matches our environment
- Datasets available separately if simulator build fails

## 11. Comparison with Alternatives

| Criterion | HERCULES | Gazebo Fortress | Isaac Sim | CARLA | Webots |
|-----------|----------|----------------|-----------|-------|--------|
| **Outdoor visual realism** | Excellent (UE5 Lumen/Nanite) | Moderate | Excellent (RTX) | Good (UE4) | Basic |
| **Terrain physics** | Chaos engine (limited for skid-steer) | Good (multiple engines) | Excellent (PhysX 5) | Road-focused | Good |
| **UAV–UGV support** | **Native, concurrent** | Separate, manual | Possible but complex | Cars + limited | Possible |
| **Aerial/ground alignment** | **Native, synchronized** | Manual | Manual | Not designed for | Not designed for |
| **ROS 2 Humble** | Native | **Best-in-class** | Via bridge | Via bridge | Native |
| **Jackal/skid-steer** | **Husky native** | **Jackal native** | Via URDF import | No | Via import |
| **LiDAR/camera** | Full suite + LWIR/NVG | Full suite | Full suite | Full suite | Basic |
| **Reproducibility** | Deterministic stepping | Sim time control | Deterministic | Limited | Good |
| **Install difficulty** | HIGH (UE5 + plugin) | **LOW** (apt/binary) | HIGH (Omniverse) | MEDIUM | LOW |
| **GPU dependence** | Vulkan (any modern GPU) | Optional | **NVIDIA required** | Moderate | Minimal |
| **Research relevance** | **Highest** for aerial priors | Good for nav baseline | High for perception | Low for off-road | Low |
| **Time to first result** | 2-4 weeks | **Already done** | 2-4 weeks | 2-3 weeks | 1-2 weeks |
| **Nav2 integration** | None | **Native** | Via bridge | None | None |
| **Long-term maintenance** | Unknown (new project) | **Excellent** (OSRF) | Excellent (NVIDIA) | Good | Good |

### Key Insight

HERCULES is the **only** simulator that natively provides synchronized aerial–ground data collection with a Husky UGV in photorealistic outdoor environments. This is the project's central requirement. No other simulator offers this out of the box.

However, Gazebo Fortress remains superior for Nav2 integration, Jackal-specific testing, and rapid iteration.

## 12. Recommended Decision

**Use HERCULES as a SECONDARY simulator for aerial–ground dataset generation. Preserve Gazebo Fortress as the primary Nav2/navigation baseline.**

### Rationale

1. HERCULES uniquely provides what this project needs: aligned aerial + ground data in photorealistic off-road environments with a Husky
2. Gazebo Fortress is already working and irreplaceable for Nav2 development
3. The two simulators serve complementary roles — not competing ones
4. HERCULES datasets can be generated offline and consumed by algorithms developed in Gazebo
5. Risk is managed by keeping Gazebo as fallback

### What NOT to do

- Do NOT abandon Gazebo Fortress
- Do NOT try to run Nav2 inside HERCULES
- Do NOT attempt to modify GPU drivers
- Do NOT install HERCULES on the production system without isolated testing

## 13. Gate-by-Gate Implementation Roadmap

### H0 — Authoritative-Source and Compatibility Audit

- **Objective:** Confirm all dependencies can be met without system modification
- **Inputs:** This report, workstation access
- **Work:** Run `vulkaninfo`, check disk space (`df -h`), verify clang-12 availability, check Vulkan support — all read-only
- **Output:** Compatibility checklist (pass/fail per dependency)
- **Pass:** Vulkan works, ≥200 GB free disk, clang-12 available or installable
- **Fail:** No Vulkan support, insufficient disk, incompatible driver
- **Time:** 30 minutes
- **Risk:** GPU driver may not support Vulkan
- **Approval:** None needed (read-only)

### H1 — Preserve Current Baseline

- **Objective:** Snapshot Gazebo Fortress work before any changes
- **Inputs:** Current ros2_ws, simulation directory
- **Work:** Git tag, document current state, verify Fortress still launches
- **Output:** Tagged commit, documented baseline state
- **Pass:** Fortress simulation runs, tag created
- **Fail:** Baseline broken (fix before proceeding)
- **Time:** 1 hour
- **Risk:** Low
- **Approval:** Required before proceeding

### H2 — Isolated Installation Design

- **Objective:** Design HERCULES installation that cannot affect Fortress
- **Inputs:** H0 compatibility results
- **Work:** Choose isolated directory (e.g., `/home/holetown/hercules_ws/`), plan venv isolation, document package additions needed
- **Output:** Installation plan document
- **Pass:** Plan reviewed and approved
- **Fail:** Cannot isolate without system changes
- **Time:** 1 hour
- **Risk:** Low
- **Approval:** Required

### H3 — Acquire Pinned Dependencies

- **Objective:** Install clang-12, Vulkan tools, download UE5 5.2.1
- **Inputs:** H2 plan, Epic Games account
- **Work:** `sudo apt-get install clang-12 libvulkan1 vulkan-tools`, download UE5 zip, extract to isolated directory
- **Output:** UE5 extracted, clang-12 available
- **Pass:** `UnrealEditor` binary exists, clang-12 --version works
- **Fail:** Download fails, disk full, package conflicts
- **Time:** 2-4 hours (UE5 download is ~25-40 GB)
- **Risk:** Epic download may be slow; disk space
- **Approval:** Required (sudo commands)

### H4 — Build Authors' Original Demonstration

- **Objective:** Clone HERCULES, run setup.sh + build.sh, open Blocks environment
- **Inputs:** H3 dependencies
- **Work:** Clone repo, run setup.sh (audit sudo commands first), run build.sh, launch UE5 with Blocks project
- **Output:** HERCULES plugin compiled, Blocks environment loads in UE5
- **Pass:** UE5 opens Blocks project, simulation starts with Play button
- **Fail:** Build errors, UE5 crash, missing dependencies
- **Time:** 2-4 hours
- **Risk:** Build failures, UE5 compatibility issues
- **Approval:** Required (setup.sh uses sudo)

### H5 — Validate ROS 2 Interface

- **Objective:** Confirm ROS 2 Humble wrappers build and publish topics
- **Inputs:** H4 running HERCULES
- **Work:** Build ros2/ workspace with colcon, launch airsim_node, verify topics with `ros2 topic list` and `ros2 topic echo`
- **Output:** List of published topics, sample data from each sensor
- **Pass:** IMU, odometry, camera, LiDAR topics publishing with valid data
- **Fail:** Build errors, no topics, wrong message types
- **Time:** 2-3 hours
- **Risk:** ROS 2 version mismatch, missing dependencies
- **Approval:** None (read-only verification)

### H6 — Validate Included Ground Vehicle

- **Objective:** Configure and run CPHusky in SkidVehicle SimMode
- **Inputs:** H5 working ROS 2 interface
- **Work:** Create settings.json with `"SimMode": "SkidVehicle"` and `"VehicleType": "CPHusky"`, test drive via Python API
- **Output:** Husky spawns, moves, publishes sensor data
- **Pass:** Husky responds to commands, LiDAR/camera data valid
- **Fail:** Husky doesn't spawn, physics broken, sensors missing
- **Time:** 2 hours
- **Risk:** SkidVehicle + heterogeneous mode interaction
- **Approval:** None

### H7 — Decide Proxy vs Custom Jackal

- **Objective:** Determine if Husky is sufficient or custom Jackal needed
- **Inputs:** H6 Husky test results
- **Work:** Compare Husky dynamics to Jackal specs, assess sensor mounting, evaluate research impact of differences
- **Output:** Decision document with rationale
- **Pass:** Decision made with evidence
- **Fail:** N/A
- **Time:** 1-2 hours
- **Risk:** None
- **Approval:** Required

### H8 — Configure Sensors

- **Objective:** Match sensor configuration to real Jackal payload
- **Inputs:** H7 decision, real robot sensor specs
- **Work:** Configure VLP-16 equivalent (16 channels, 100m range, 360° FOV), D435 equivalent (640×480 RGB+depth, 87° FOV), IMU at 200 Hz
- **Output:** Validated settings.json with sensor parameters
- **Pass:** Sensor data matches expected format, resolution, rate
- **Fail:** Cannot match specs, data quality issues
- **Time:** 2-3 hours
- **Risk:** Some parameters may not be independently configurable
- **Approval:** None

### H9 — Validate Aerial–Ground Alignment

- **Objective:** Confirm UAV and UGV data share a coordinate frame
- **Inputs:** H8 configured sensors
- **Work:** Run UAV + UGV together, record synchronized data, verify alignment by projecting UAV image to ground map, check timestamps
- **Output:** Alignment validation report with visualization
- **Pass:** UAV pixels project correctly to ground coordinates within 1m accuracy
- **Fail:** Coordinate frame mismatch, timestamp drift
- **Time:** 3-4 hours
- **Risk:** Heterogeneous mode may have alignment bugs
- **Approval:** None

### H10 — Implement Reproducible Recording

- **Objective:** Set up deterministic dataset collection pipeline
- **Inputs:** H9 validated alignment
- **Work:** Configure recording settings, design simple trajectory, export as ROS 2 bag, verify replay
- **Output:** Recorded ROS 2 bag with aligned aerial+ground data
- **Pass:** Bag replays with correct timestamps, all sensor streams present
- **Fail:** Missing streams, timing issues, export errors
- **Time:** 2-3 hours
- **Risk:** Dataset pipeline may have bugs
- **Approval:** None

### H11 — Execute Minimal Baseline Experiment

- **Objective:** Produce first aerial-ground aligned dataset for traversability research
- **Inputs:** H10 recording pipeline
- **Work:** Design exploration trajectory in Blocks or available environment, collect synchronized aerial RGB + ground LiDAR + ground RGB, export, visualize alignment
- **Output:** First usable aerial-ground dataset
- **Pass:** Dataset contains aligned aerial and ground observations suitable for traversability analysis
- **Fail:** Data quality insufficient for research use
- **Time:** 4-6 hours
- **Risk:** Environment may be too simple (Blocks is minimal)
- **Approval:** Required before using for research

### Total Estimated Time: 3-5 working days (H0-H11)

## 14. Exact First Safe Action

**Run these read-only diagnostic commands to complete Gate H0:**

```bash
# Check Vulkan support (read-only)
vulkaninfo --summary 2>&1 | head -20

# Check available disk space
df -h /home/holetown

# Check if clang-12 is available
dpkg -l clang-12 2>/dev/null || echo "clang-12 not installed"

# Check current NVIDIA driver (read-only)
nvidia-smi --query-gpu=driver_version,name,memory.total --format=csv,noheader 2>/dev/null

# Check Vulkan ICD files
ls /usr/share/vulkan/icd.d/ 2>/dev/null

# Check existing UE5 installations
find /opt /home -name "UnrealEditor" -type f 2>/dev/null | head -5
```

**Do NOT run these until reviewed. Do NOT use sudo. These are all read-only.**

## 15. Sources

| Source | URL | Type | Accessed |
|--------|-----|------|----------|
| HERCULES paper | https://arxiv.org/abs/2606.22756 | Primary | 2026-09-03 |
| HERCULES GitHub | https://github.com/lunarlab-gatech/HERCULES | Primary | 2026-09-03 |
| HERCULES website | https://lunarlab-gatech.github.io/HERCULES-website/ | Primary | 2026-09-03 |
| HERCULES dataset | https://huggingface.co/datasets/GeorgiaTech/HERCULES | Primary | 2026-09-03 |
| Install docs (Linux) | docs/install_linux.md in repo | Primary | 2026-09-03 |
| ROS 2 C++ docs | docs/ros_cplusplus.md in repo | Primary | 2026-09-03 |
| Settings reference | docs/settings.md in repo | Primary | 2026-09-03 |
| Skid-steer docs | docs/skid_steer_vehicle.md in repo | Primary | 2026-09-03 |
| setup.sh | Root of repo | Primary | 2026-09-03 |
| build.sh | Root of repo | Primary | 2026-09-03 |
| Python requirements | PythonClient/requirements-herculesvenv.txt | Primary | 2026-09-03 |
| Cosys-AirSim | https://github.com/Cosys-Lab/Cosys-AirSim | Primary | 2026-09-03 |
| AirSim (archived) | https://github.com/microsoft/AirSim | Primary | 2026-09-03 |
