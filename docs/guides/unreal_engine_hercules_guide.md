# HERCULES Unreal Engine 5 & Cesium Complete Beginner's Guide

> Scope update (2026-09-14): [../plans/RESEARCH_SCOPE.md](../plans/RESEARCH_SCOPE.md) governs the active paper/DINO workstream; [../status/CURRENT_STATUS.md](../status/CURRENT_STATUS.md) distinguishes current evidence from historical notes. Earlier phase restrictions and proposed architecture below are retained as historical context, not active scope.


This guide covers everything you need to navigate, control, and run simulations in Unreal Engine 5 for the HERCULES platform.

---

## 1. How to Launch Unreal Engine

Open a terminal and run:
```bash
cd ~/resource_aware_exploration
bash start_hercules.sh
```
Wait 10–20 seconds for the editor window titled **Blocks** to open.

---

## 2. Navigating the Viewport (Camera Controls)

When the editor opens, you are looking at the 3D world through the Viewport camera.

### Basic Flying Controls
- **Look Around**: Hold **Right Mouse Button (RMB)** and move your mouse.
- **Fly Forward / Backward / Left / Right**:
  - Hold **RMB** + press **W** (Forward), **S** (Backward), **A** (Left), **D** (Right).
- **Move Up / Down**:
  - Hold **RMB** + press **E** (Up) or **Q** (Down).
- **Turbo Speed**: Hold **Shift** while flying with WASD to fly twice as fast.

### Fast Zooming in Big Maps (Cesium Earth Maps)
1. **Mouse Wheel Speed Boost**: While holding **RMB**, scroll your **Mouse Wheel UP** to increase flight speed exponentially, or scroll **DOWN** to slow down.
2. **Viewport Speed Slider**: At the top-right corner of the Viewport, click the little **Camera Icon** (number `4` by default) and drag the slider up to `8` or set scalar to `100`.
3. **Focus on Object (`F` Key)**: Click any item in the top-right **Outliner** list (e.g., `Google Photorealistic 3D Tiles`) and press **`F`** on your keyboard. The camera will instantly teleport to it!

---

## 3. Fixing Viewport Lighting & Colors

| Visual Issue | Cause | Quick 1-Second Fix |
|---|---|---|
| **Blinding White Screen** | Viewport set to `Lighting Only` | Top-left of Viewport → Click `Lighting Only` → Change to **`Lit`** (or press `Alt + 4`). |
| **Pitch Black Screen** | Camera floating in empty space | Click `CesiumGeoreference0` in Outliner → Click **`Place Georeference Origin Here`** in Details → Click `Google Photorealistic 3D Tiles` → Press **`F`**. |
| **Spiderweb White Wireframe** | 3D Tiles mesh selected | Press **`Esc`** key to deselect. |

---

## 4. How to Use Cesium (Loading Real Cities)

1. On the left sidebar, locate the **Cesium** panel.
2. Click **Connect to Cesium ion** → Sign in or use default token.
3. Under **Quick Add Basic Assets**:
   - Click **Blank 3D Tileset** or **Google Photorealistic 3D Tiles**.
4. In top-right **Outliner**:
   - Click **`CesiumGeoreference0`** → In bottom-right **Details**, click **`Place Georeference Origin Here`**.
   - Click **`Google Photorealistic 3D Tiles`** → Move mouse over Viewport → Press **`F`**.

---

## 5. Running the Husky Simulation

1. Click the green **Play (►)** button in the top toolbar (or press `Alt + P`).
2. Press **Shift + F1** to capture/release mouse focus if needed.
3. Drive Husky manually with WASD or let ROS 2 autonomous navigation control it!

---

## 6. Official Video & Documentation Links
- **Unreal Engine 5 Interface Overview**: [Official UE5 Beginner Video](https://dev.epicgames.com/community/learning/courses/KJ/unreal-engine-5-fundamentals)
- **Cesium for Unreal Tutorial**: [Cesium Quickstart Guide](https://cesium.com/learn/unreal/unreal-quickstart/)
