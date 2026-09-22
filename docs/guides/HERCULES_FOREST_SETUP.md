# Setting Up the Photorealistic Forest Environment in HERCULES

This guide describes how to install and configure the official photorealistic **Forest Environment** for HERCULES in Unreal Engine 5.2.1.

---

## 1. Overview & Upstream Specification

As documented in [`/home/holetown/hercules_ws/HERCULES/docs/downloading_hercules_environments.md`](file:///home/holetown/hercules_ws/HERCULES/docs/downloading_hercules_environments.md), HERCULES uses three primary photorealistic benchmark environments (Desert, City, Forest) built from Epic Fab marketplace packs.

The official Forest environment is:
* **Listing**: [Chestnuts Pack (Aesculus hippocastanum)](https://www.fab.com/listings/d35f1b79-cc72-485c-947c-fbe524273254)
* **Price**: Free (requires an Epic Games account)
* **Target Directory in HERCULES**:
  ```text
  /home/holetown/hercules_ws/HERCULES/Unreal/Environments/Blocks/Content/Chestnuts_Pack/
  ```

---

## 2. Step-by-Step Acquisition Workflow

Because Epic Games Marketplace / Fab downloads are gated on individual user account entitlements and Epic does not provide a native Linux launcher:

### Step 2.1: Claim the Asset on Fab
1. Open a browser and sign in to [fab.com](https://www.fab.com).
2. Visit the listing: [Chestnuts Pack (Aesculus hippocastanum)](https://www.fab.com/listings/d35f1b79-cc72-485c-947c-fbe524273254).
3. Click **Add to My Library**.

### Step 2.2: Download via Epic Games Launcher
1. On a machine running Windows or macOS (or using a Windows VM), open the **Epic Games Launcher**.
2. Log in with the same Epic account.
3. Go to **Unreal Engine** &rarr; **Library** &rarr; **Fab Library**.
4. Locate **Chestnuts Pack (Aesculus hippocastanum)**.
5. Click **Add to Project** (select UE version 5.2 or the closest supported version, e.g. 5.1/5.3).
   * *Tip*: If UE 5.2 is not in the dropdown, add it to a temporary project on any supported version. Asset files (`.uasset`, `.umap`) transfer across nearby 5.x versions seamlessly.

### Step 2.3: Transfer the Content to the Linux Workstation
1. Copy the resulting `Chestnuts_Pack` directory from the project's `Content/` folder to this Linux system via `scp`, `rsync`, or an external drive.
2. Place it exactly at:
   ```bash
   /home/holetown/hercules_ws/HERCULES/Unreal/Environments/Blocks/Content/Chestnuts_Pack/
   ```

---

## 3. Verification & Setup

Run the project verification script to confirm proper placement:

```bash
cd /home/holetown/resource_aware_exploration
python3 scripts/setup_forest_environment.py --check
```

The script will report:
* Confirmation that the folder exists.
* All `.umap` levels discovered inside the pack (e.g., demo/showcase maps).

---

## 4. Configuring HERCULES and Spawning

Once the assets are in place:

1. **AirSim Game Mode**:
   Ensure the forest level uses `AirSimGameMode`. In Unreal Editor:
   * Open the forest `.umap` level.
   * In **World Settings**, set **GameMode Override** to `AirSimGameMode` (from the AirSim plugin).
   * Save the level (e.g. as `/Game/Maps/HerculesForest`).

2. **Spawn Point Calibration**:
   Ensure the robots (`Husky1` and `Drone1`) spawn on clear ground above the landscape collision mesh:
   * Set `PlayerStart` in the level at a clear clearing.
   * Adjust spawn coordinates in [`simulation/hercules/uav_husky/config/pilot_leader_follower.json`](file:///home/holetown/resource_aware_exploration/simulation/hercules/uav_husky/config/pilot_leader_follower.json).

3. **Simulation Launch**:
   Launch the turnkey multi-robot simulation stack:
   ```bash
   cd /home/holetown/resource_aware_exploration
   ./run_uav_husky_simulation.sh all
   ```

---

## 5. Alternative Forest Environments Available Today

If you need to run off-road terrain or forest simulations immediately before acquiring the Fab pack:

1. **Cesium Parc du Mont-Bellevue Forest (`/Game/CityMapCalibrated`)**:
   * The calibrated Sherbrooke Cesium map already streams real 3D photorealistic tiles for the dense forest of Parc du Mont-Bellevue located adjacent to the campus.
   * Launched via: `bash start_hercules.sh`.

2. **HERCULES Procedural Hilly/Rough Terrain (`/Game/Maps/HerculesHillyTerrainDemoV2`)**:
   * Pre-configured off-road terrain with variable hill grades and boulders, already built and integrated into [`Blocks.uproject`](file:///home/holetown/hercules_ws/HERCULES/Unreal/Environments/Blocks/Blocks.uproject).
