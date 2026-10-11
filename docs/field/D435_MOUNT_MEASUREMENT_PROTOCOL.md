# D435 camera mount — physical measurement protocol (Jackal j100_0751)

**Why:** every front-camera (UGV) result so far uses an *estimated* mount (0.50 m high, 3.5° up, forward 0.20 m,
lateral 0, yaw 0). That estimate comes from `config/field/camera/j100_0751_d435_mount_ESTIMATED_20261010.json`. A
physical measurement replaces it. **Never fill in values that were not measured; leave them null.**

**Time:** about 15 minutes. **Robot:** powered OFF or E-stop engaged. The robot must not move.

**Tools:**
- tape measure (mm marks);
- a phone with a level/inclinometer app, or a digital angle gauge;
- a straight edge or ruler about 30 cm long;
- masking tape and a marker;
- a phone camera.

## 0. Setup
1. Park the robot on the **flattest hard floor available** (a garage or lab floor), with normal tyre pressure, the
   battery in, and the usual payload (laptop, GPS mast) mounted exactly as in session 3.
2. Calibrate the level app on the floor itself: lay the phone on the floor and zero it. Write down the floor reading.
3. Photograph the robot from the side and from the front, with the camera visible.

## 1. Reference point on the robot
- **Robot centre** = the midpoint between the front and rear wheel axles, on the robot's centre line.
- Mark the centre-line point on the floor with tape: halfway between the four wheel hubs in both directions.
- All distances below are measured from that mark, **horizontally along the floor**.

## 2. Lens position (the COLOUR lens)
The D435 front glass has four openings. Seen from the front: left IR camera, IR projector, right IR camera, and the
**colour (RGB) camera at the far end**. Measure to the **centre of the colour lens**.

| Reading | How | Field in the template |
|---|---|---|
| Height | Floor → centre of the colour lens, vertical tape. Measure on both sides of the lens and average them. | `lens_centre_height_left_m`, `..._right_m` → `height_m` |
| Forward offset | Drop a plumb line or tape from the lens centre to the floor and mark it. Measure along the centre line from the robot-centre mark to that mark. | `forward_offset_m` (+ = in front of the centre) |
| Lateral offset | Sideways distance from the centre line to the lens mark | `lateral_offset_m` (+ = LEFT of the centre line, seen from behind the robot) |
| Cross-check | Lens mark → front axle and → rear axle; lens → left and right sides of the chassis | `lens_to_*` raw fields |

## 3. Angles
| Reading | How | Field |
|---|---|---|
| Camera pitch | Lay the phone (or angle gauge) flat on the **top face** of the D435 body, along the viewing direction. Read the tilt. | `camera_top_pitch_deg` |
| Deck pitch | Same, on the flat top deck of the Jackal, front–back | `deck_pitch_deg` |
| Camera roll | Phone against the **front face** of the D435, left–right | `camera_face_roll_deg` |
| Deck roll | Same, on the deck, left–right | `deck_roll_deg` |
| Yaw | Put a straight edge against the D435 front face and compare with the robot's front bumper edge. Note whether it is parallel; if not, estimate the angle and which way it turns. | `yaw_note` → `mount_yaw_deg` |

**Signs:**
- `mount_pitch_deg` = camera pitch − deck pitch; **positive = the camera looks DOWN** relative to the deck.
- `mount_roll_deg`: positive = the right side lower.
- `mount_yaw_deg`: positive = the camera points to the LEFT.

Write down which way the phone was facing, so the sign can be checked.

## 4. Record
1. Copy `config/field/camera/j100_0751_d435_mount_MEASURED_TEMPLATE.json` to
   `config/field/camera/j100_0751_d435_mount_MEASURED_<YYYYMMDD>.json`.
2. Set `"status": "measured"`, fill in `values` (metres, degrees), give a realistic `uncertainty` (for example
   0.005 m and 0.5°), and fill in `provenance` (date, name, raw readings, photo file names).
3. Or simply send the raw readings and photos to Claude, who fills in the file. It is then labelled measured, with
   your name.

## 5. What Claude does next (no robot motion)
1. `scripts/field/check_front_camera_calibration.py` with the measured file: grid overlay on real frames, BEV vs drone
   patches, and the frame-to-frame ground-motion check. Compare against the estimated calibration.
2. Rebuild the same 885-patch paired dataset with the measured mount: same patch identities and blocks, with any
   identity changes reported.
3. Rerun constant + ResNet18 + DINOv2 + DINOv3 and the paired block bootstrap, then report whether the drone-vs-front
   conclusion changed.
