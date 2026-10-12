# Deployment plan — drone-planned route on the Jackal (field day, by 15–17 Oct 2026)

**Goal:** show on the real robot that the route planned from the drone image is smoother (less vibration / bumpiness)
than the shortest route, at a place the model never saw. This is the paper's Fig. 5 test (Fortin et al., §IV-C):
they also flew first, built the map, then drove — no live link.

**Equipment:** DJI Mini 5 Pro + its RC (DJI Fly app), Jackal j100_0751 + field laptop, 8–10 cones, tape measure
(30 m) or measuring wheel, one A3 printed checkerboard (camera calibration), notebook.
**Safety:** a human drives the Jackal with the joystick the whole time; nothing drives automatically. Drone flown by
the licensed operator within local rules and with site permission; people stay out of the routes.

## 1. Why not live, and what live would need (for later)
- Live is not needed to verify paths: map → plan → drive takes ≈ 30–45 min offline and gives the same test.
- A live link would need: (a) a DJI Mobile SDK app on an Android phone with an RC that accepts a phone (RC with a
  built-in screen cannot run custom apps) — check on DJI's developer site that the Mini 5 Pro is supported; or
  (b) an RTMP live stream from DJI Fly (if offered for this model) to a server on the laptop, then a ROS node. Both
  give 1–3 s delay and no camera pose, so the map still needs markers. Not for this deadline.

## 2. Site
- New place ≥ 200 m from the sessions 1–3 area, flat or gently sloped, about 40 × 30 m.
- Start and goal 25–40 m apart with a **real choice**: e.g. a straight line across rough grass vs a slightly longer
  way along a path / road edge. Tall grass or rough patches make the test stronger.
- Nothing the robot cannot cross safely on any route (curbs, ditches, water).

## 3. Markers (how the drone map is tied to the ground)
- Cone **S** (start) and cone **G** (goal), and two reference cones **R1**, **R2** about 10 m from S, forming an L.
- Measure S–R1, S–R2, S–G with the tape and write them down: they give the map's scale (m per pixel) and direction.
- The robot later starts exactly at S, facing R1 → its odometry frame = the map frame (x towards R1).

## 4. Day protocol
| Step | Who | What | Time |
|---|---|---|---|
| 1 | Robot | Battery % and voltage noted; start recording (`record_s3.sh`, with LiDAR packets); 2 min idle at S | 5 min |
| 2 | Both | Clock sync: film the robot's screen / a phone clock with the drone and the front camera | 1 min |
| 3 | Drone | **Survey photo:** hover over the middle of the area at 30–40 m, gimbal straight down (−90°), take 3 still photos (48–50 MP) and 20 s of 4K video. Turn on video captions (flight data) in DJI Fly. | 5 min |
| 4 | Drone | Land. Copy the SD card to the laptop (card reader). | 5 min |
| 5 | Laptop | Run the planning script (section 5): cost map, unknown areas, shortest and least-cost route, waypoint list in metres from S. | 10 min |
| 6 | Both | Place a cone every 5 m along each route using the waypoint list and the tape (or guide the walker from the RC live view). Shortest = orange cones, planned = green cones. | 15 min |
| 7 | Drone | Second photo from the same height: check the cones lie on the planned lines (overlay). | 5 min |
| 8 | Robot | Drive by joystick at a steady 0.5 m/s: shortest, planned, shortest, planned, shortest, planned (3 each, alternating). Start and stop 2 m outside the routes. Drone hovers at 15–20 m filming every drive. | 30 min |
| 9 | Robot | 2 min idle at S; battery % and voltage noted; stop recording. Chessboard image for the front camera. | 5 min |

## 5. Planning on the laptop (offline, GPU if the desktop is brought; laptop CPU works for one image)
1. Rectify the survey photo to straight-down, resample to 1.25 cm/px using the S–R1–R2 tape distances.
2. DINOv2 on the whole image → cost per 35 cm square with the head trained on all session-3 data
   (`scripts/field/raw_image_dataset.py` features); bumpiness Mω is the main cost (it transferred to a new field),
   vibration Mz second. Squares unlike anything driven = unknown = not allowed.
3. Dijkstra: shortest (distance only) and least-cost between S and G on known squares (`ml/costmap`, feasibility gate).
4. Output: a figure with both routes, predicted mean cost of each, and a waypoint list (x, y in metres from S, x
   towards R1) every 5 m for cone placement.
*To build before the field day: a script `scripts/field/plan_from_survey_photo.py` (Claude, ≈ half a day).*

## 6. What is measured and the pass rule (to be written into PROTOCOL.md before the day)
- Per drive: mean Mω and Mz from the IMU (steady windows), battery energy (J/m), time, distance; the robot's track
  from the drone video.
- **PASS** = planned route has lower measured mean Mω than the shortest route in all 3 pairs, and the
  prediction ranks the two routes correctly. Also reported: Mz, energy, time, and how far the robot strayed from the cones.
- A FAIL is a valid result and goes in the report as it is.

## 7. Fallbacks
- No site with a real choice → do the test on campus edge (grass vs path), report as "same campus".
- Drone not allowed → use the session-3 map and a route on that ground (weaker: not unseen).
- Rain / wet grass → postpone; wet ground changes vibration.
