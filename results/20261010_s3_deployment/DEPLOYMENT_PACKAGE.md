# Deployment package — session-3 drone map, cost map and routes (prepared 2026-10-10, NOT executed)

**Safety:** nothing here moves a robot. Claude prepared the maps, routes and files. Any drive is started and
supervised by a human operator, with a tested e-stop and at low speed (AGENTS.md).

## What is ready
| Item | Files |
|---|---|
| Drone maps of the driven corridors (odometry frame, 2.5 cm/px, about 8 m wide) | `mosaic_r1.{npz,jpg}`, `mosaic_r2.{npz,jpg}` |
| Predicted vibration (Mz) cost map, 0.25 m cells | `r1_Mz/costmap.npz`, `r2_Mz/costmap.npz` |
| Shortest and least-vibration routes, with waypoints every 1 m (odometry and WGS84) | `r{1,2}_Mz/route_{shortest,least_cost}.json` |
| Figure: cost map, white = shortest route, black = least-cost route | `r{1,2}_Mz/costmap_routes.jpg` |
| Model: ResNet18 trained on all 952 verified patches (chosen by the preregistered rule) | `models/20261010_s3_v3_final/resnet18_{Mz,Momega}/` |
| Tools | `scripts/field/build_odom_mosaic.py`, `scripts/field/real_costmap_routes.py` |

## Planned routes (predicted values, not measured)
| Corridor | Shortest | Least predicted vibration |
|---|---|---|
| R1 (road → gravel lot) | 173.9 m, mean Mz 0.54 | 176.8 m (+1.7 %), mean Mz 0.46 (**−14 % predicted**) |
| R2 (grass field) | 55.5 m, mean Mz 0.60 | 55.5 m, mean Mz 0.59 (−1.7 %) |

## How far to trust it (read before any field use)
1. **The model only knows surface type.** In cross-validation it beats a constant guess but not a "surface-type
   average" (`results/20261008_jackal_s3_drone_patches/RESULTS.md`, Addendum B). On an unseen grass field it could
   not rank patches (Mz Spearman ≈ −0.08). So:
   - the colours *between* surfaces (gravel red, road blue) are supported;
   - detail *within* a surface is not.
   - The R2 map also partly follows a colour/lighting change in the video.
2. **No global positioning.** Odometry, the robot's GNSS and the drone's GNSS disagree by 6–26 m (knowledge base
   2026-10-10). The WGS84 waypoints are therefore NOT usable for navigation in an 8 m corridor.
   - The odometry waypoints are valid only relative to this recording's start pose; odometry resets when the robot
     reboots.
3. **Coverage.** The R1 map has a gap (21:30:53–21:31:13, robot tracking lost), so the road part and the gravel part
   are not connected. Planned routes stay where the drone saw the ground.

## If you want a supervised field test with this data (operator steps)
The goal is to test the one thing the model can do: whether the route it prefers really shakes the robot less.
1. **Pick start and goal points** that are visible landmarks on `mosaic_r1.jpg` (a manhole, a sidewalk corner, a paint
   mark). Place cones there.
2. **Drive by joystick** at the recorded speed (about 0.5 m/s) along (a) the shortest line and (b) the least-cost
   line from `costmap_routes.jpg`, using cones placed every 5–10 m along each line as a guide.
3. **Record** the IMU, odometry and power exactly as in session 3 (`robot_scripts/record_s3.sh`).
4. **Offline,** compare the measured Mz and energy per route with `scripts/field/build_trajectory_labels.py`. The
   prediction says (b) is about 14 % smoother on R1. If the measurement does not show that, the map is not useful.

Autonomous following (Nav2) needs the robot localised in this map frame, for example with RTK GNSS or by matching the
drone map. That is not available yet and is not prepared here.
