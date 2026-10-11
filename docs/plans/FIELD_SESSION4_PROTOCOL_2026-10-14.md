# Field session 4 — protocol (planned 14 or 15 Oct 2026; one day, a second day as spare)

**Purpose:** collect exactly the data the project needs to close by 23 Oct:
- **C1:** does drone imagery predict robot vibration on **independent sites**?
- **C5:** a supervised real comparison of the shortest route vs the drone-prior route.
- Plus data for **C3** (LiDAR → Mz) and **C4** (energy audit).

**Safety:** a human drives the Jackal with the joystick at all times, with the E-stop in reach. Claude never sends
motion commands. Stop if the ground is unsafe. A stalled pass is data: keep it and note it.

## Priority order (if the day is cut short, finish the higher tier first)
| Tier | Block | Needed for | Time |
|---|---|---|---|
| **MUST** | 0 setup + checks, 1 idle, 2 independent-site lanes | C1, C3, C4 | ~2 h |
| **SHOULD** | 3 route test P0 vs P2 | C5 | ~1 h |
| COULD | 4 speed pair, 5 tall grass, 6 geometry | context, paper's vegetation case | ~45 min |

## Kit
- 20 cones, a 30 m tape, a 1 m reference bar (laid on the ground in the drone view), printed site sheet (below).
- Drone + 4 batteries. Gimbal **straight down (−90°), fixed altitude 10 m**, 4K at ≥ 30 fps. Keep the robot near the
  image centre.
- Phone with a clock app (UTC seconds) for the sync shot.
- PS4 controller (charged), field laptop, backup drive.
- D435: **do not move the mount after the 13 Oct measurement**. If it must be adjusted, measure again
  (`docs/field/D435_MOUNT_MEASUREMENT_PROTOCOL.md`).

## Block 0 — setup (base checklist from session 3)
1. Robot clock from the NTP laptop; note the offset.
2. Start the recorder: session-3 `record_s3.sh` (same 34 topics, `/tf` best-effort, **including
   `velodyne_packets`**). Rename the output to `_s4`.
3. 30 s test bag: `/tf` present, IMU 50 Hz, power/BMS 1 Hz, camera 30 Hz, VLP-16 10 Hz.
4. **Drone sync shot:** at the start of each drone flight, film the phone clock (UTC seconds) for 3 s, then film the
   robot doing one stop–go in view.

## Block 1 — idle (C4)
- Robot parked, motors enabled, **2 min at the start and 2 min at the end** of the session. Note the times.

## Block 2 — independent-site lanes (C1, C3) — MUST
- **Sites:** 3 surfaces × **2 independent sites each**, with sites of the same surface **at least 50 m apart**, and
  ideally different patches of the campus:

| Site ID | Surface | Location note (fill in) | Lane length |
|---|---|---|---|
| A1 | asphalt | | 20 m |
| A2 | asphalt | | 20 m |
| G1 | gravel | | 20 m |
| G2 | gravel | | 20 m |
| R1 | grass (short) | | 20 m |
| R2 | grass (short) | | 20 m |

- **Lane:** straight, 20 m, a cone at each end and one every 5 m on one side. Lay the 1 m bar beside the lane at the
  start.
- **Per site:** **3 passes out + 3 passes back at the joystick's normal speed (≈ 0.5 m/s)**, robot stopped 3 s at each
  end. The drone films every pass (one flight can cover a site).
- **Order:** interleave the surfaces: A1, G1, R1, A2, G2, R2. Do not do one surface all at once, so day and battery
  effects do not line up with surface.
- **Log per pass:** site ID, direction, start and stop time (phone UTC), drone file name, notes.

## Block 3 — route test P0 vs P2 (C5) — SHOULD
- **Area:** the session-3 road → gravel corridor (where the drone maps exist). Claude provides a printed **route sheet**
  (by 13 Oct) with:
  - start and goal markers at visible landmarks;
  - cone positions for **P0 (shortest)** and **P2 (lowest predicted vibration after the safety gate)**, given as
    distances from curbs and paint lines;
  - the predicted time, energy and vibration of each route.
- **Runs:** **P0, P2, P0, P2, P0, P2** (alternating), same speed, the drone filming, a 3 s stop at the start and goal.
- If any part of P2 looks unsafe on site (obstacle, soft ground), **do not drive it**. Note why: that is a safety-gate
  finding.

## Block 4–6 — COULD (if time and battery allow)
- **4 Speed pair:** at A1 and G1, 2 passes each way at ≈ 1.0 m/s (speed context for the trajectory model).
- **5 Tall grass:** if any tall or long grass is safely drivable, one lane with 3 + 3 passes. This is the paper's
  strongest effect.
- **6 Geometry:** robot track width, wheelbase, deck height, mass (spec sheet is fine).

## Before leaving the site
- Topic counts and rates (`ros2 bag info`); IMU gaps < 0.1 s; battery V and I present; `/tf` present.
- The drone videos cover every pass, with the sync shot visible. Two copies of the bags and videos.
- Session notes: the site table filled in, pass log, anything unusual.

## After the session (Claude, desktop, GPU)
Process with the existing session-3 scripts: telemetry, robot tracking, clock, labels, patches, verification, paired
front camera. Then run the **preregistered** tests: C1 (PROTOCOL.md Addendum G), C3, C4 and C5.
