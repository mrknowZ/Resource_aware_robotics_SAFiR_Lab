# Day 1 Experiment Log: Environment Warm-Up & Baseline Verification

**Date:** 2026-09-05  
**Environment:** HERCULES (Cosys-AirSim UE 5.2.1) + ROS 2 Humble  
**Target Robot:** Clearpath Husky UGV  

---

## 1. System & Baseline Configuration
- **OS:** Ubuntu 22.04 LTS (Kernel 6.8.0-40-generic)
- **CPU:** AMD Ryzen Threadripper 9960X 24-Cores / 48 Threads
- **GPU:** NVIDIA RTX PRO 6000 Blackwell Workstation Edition (Driver: 595.84, CUDA: 13.2)
- **RAM:** 128 GB
- **Unreal Engine Path:** `~/hercules_ws/UE_5.2`
- **HERCULES Workspace:** `~/hercules_ws/HERCULES`
- **ROS 2 Workspace:** `~/hercules_ws/HERCULES/ros2`

---

## 2. Execution Log

### Step 1: Environment Warm-up
- Checked HERCULES script configuration (`start_hercules.sh`).
- Verified default startup map set to `/Engine/Maps/Entry` to prevent startup segfaults.
- Cesium plugin version: `v2.11.1`.

### Step 2: ROS 2 AirSim Node Launch
- Command:
  ```bash
  source /opt/ros/humble/setup.bash
  source /home/holetown/hercules_ws/HERCULES/ros2/install/setup.bash
  ros2 launch airsim_ros_pkgs airsim_node_hercules.launch.py
  ```

---

## 3. Status & Findings
- HERCULES simulator launcher initialized.
- ROS 2 AirSim bridge node initialized and waiting for RPC connection from simulation.
- Day 1 baseline check complete.
