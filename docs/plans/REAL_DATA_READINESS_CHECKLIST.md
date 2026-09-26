# Real Data Readiness Checklist

This checklist tells you what the pipeline needs from real terrain data before training ResNet18, DINOv2 and DINOv3 to predict terrain roughness from aerial images. The research question (2.8 km of Jackal/Husky field data, IMU+aerial alignment) cannot be answered by simulation; Cesium terrain roughness is not tied to visible surface type (see `docs/status/PROJECT_STATUS_2026-09-24.md`).

## 1. What the Pipeline Needs from Any Dataset

| Item | Why | Minimum | Ideal |
|---|---|---|---|
| **IMU sample rate** | vertical acceleration must capture 1–30 Hz terrain vibration | ≥ 60 Hz for the paper's 1–30 Hz band; 50 Hz (Jackal) → Nyquist 25 Hz, usable band ≈ 1–20 Hz (state it as a deviation) | ≥ 100 Hz; ≤ 10 Hz drift/bias |
| **Vertical acceleration** | labels are log band-power of ax, ay, az in 1–30 Hz | all three axes, clear at rest | calibrated, gravity-subtracted, offset documented |
| **Robot pose (x, y, heading)** | patches are 1.5 m × 1.5 m → ±0.5 m error misaligns ground/aerial | RTK (cm-level) or ArUco markers on robot | RTK + local refinement via visual odometry |
| **Aerial image time stamp** | must align to IMU window for the same ground patch | ±0.1 s precision; no wall-clock drift | sub-frame (< 33 ms for 30 fps video) |
| **Ground and aerial clock sync** | same clock source or proven linear correction (t_aerial = a×t_ground + b) | sync verified by visible event (clap, bump, marker flash) | < 100 ms total offset; < 5 ms drift over 10 min |
| **Aerial GSD / altitude** | ground patch is 1.5 m; GSD must resolve seams/texture | < 2 cm GSD (alt ~50 m for typical camera) | < 1 cm GSD; known altitude (RTK or barometer) |
| **Surface variety** | paper used high-vegetation, gravel, paved; labels must vary with terrain | ≥ 3 distinct surface types | ≥ 5 types; repeats on each so within-type variance known |
| **Data amount** | paper validated on 2.8 km; minimum for a first test | 500 m (one long pass or 5 × 100 m passes) | ≥ 2 km; multiple runs per surface for cross-validation |
| **Metadata** | provenance, dates, operator, settings, failure modes | date, operator, robot model, IMU model, drone model, GPS type | same plus speed m/s, camera focal length, weather, tire pressure |

## 2. Checklist A — Paper Dataset (if shared by Fortin et al.)

When the dataset arrives:

- [ ] Confirm coordinate frames: NED (x=north, y=east, z=down) or ENU?
- [ ] Unpack and verify file counts: aerial images, IMU samples, pose samples (expect 3 files per run).
- [ ] Check IMU rate: count unique sample times in first 10 seconds; expect ≥ 60 Hz.
- [ ] Check pose rate: RTK logs typically 10–50 Hz; odometry is 20–100 Hz.
- [ ] Verify time overlap: min(IMU_t) ≤ min(image_t) ≤ max(IMU_t).
- [ ] Spot-check coordinate values: poses in meters (not mm or cm), accelerations ≈ ±15 m/s² max.
- [ ] Read their metadata: which IMU model? which camera? were robot and drone synchronized?
- [ ] Test the data shape: `python3 -m ml.data_readiness.audit <dataset-folder>` (or manually verify top/bottom of text files).
- [ ] If cross-project labels (ResNet18 already trained): measure their RMSE on a held-out area, plan your own splits for DINOv2/v3.

## 3. Checklist B — Colleague's Drone Footage + Husky IMU Data

Ask them (before any field work):

- **IMU:** Model, sample rate, calibration date? (expect Xsens MTi, Vectornav, or ImuPro; rates 50–200 Hz)
- **Position:** GPS only? RTK (base station)? Wheel odometry? Other?
- **Sync:** How were Husky IMU and drone camera time-stamped? Same NTP clock, or estimated offset after?
- **Drone:** Model, altitude achieved, frame rate, GSD estimate?
- **Footage:** Raw MP4 or segmented clips? Date/location? Overlap fraction? How many passes per surface?
- **Format:** Text files (.csv, .txt) or rosbag? Folder structure?
- **Execution:** Were the Husky and drone recorded simultaneously, or on separate dates?

First-look procedure (before training):

- [ ] Count IMU samples in first 30 seconds; verify rate ≥ 60 Hz.
- [ ] Check IMU time stamps: are they monotonic? Any gaps > 50 ms?
- [ ] Check GPS/pose time stamps: monotonic, rate consistent?
- [ ] Overlay estimated time sync: pick a visible event in the video (Husky entering frame) and cross-check against pose and IMU spikes.
- [ ] Measure label variation: compute Mz per ~2 m window and compare the spread WITHIN each surface with the difference BETWEEN surfaces (no fixed threshold — simulated Mz values were ~10⁻³; the question is whether surfaces separate). Constant or near-constant labels = diagnostic failure.
- [ ] If label is nearly constant: data may not distinguish surfaces; flag for diagnostic.

## 4. Checklist C — Jackal Field Session (human-driven)

**Before any outing (fix this first):**

The 2026-09-21 field bag (see `rosbags/20260921T063839Z_j100_outdoor_field_trial/README.md`) captured only 2 TF messages — a recorder failure. 

- [ ] Record a 2-minute stationary smoke test in the lab: `python3 scripts/field/record_outdoor.py preflight --output /tmp/preflight.json`, then `bash scripts/record_jackal_outdoor.sh stationary_smoke "$PWD/rosbags" --duration 120`. Verify ≥ 120 IMU samples, > 10 TF frames, battery voltage present.
- [ ] Check config: `config/field/j100_0751_recording.json` must match current topic names (run `ros2 topic list -t` on the field laptop).

**On the day of capture (human operator, e-stop active):**

- [ ] **Route design:** 5–10 straight passes, ≥ 100 m each, over clearly different surfaces (grass/gravel/paved). Mark or GPS each surface type in field notes.
- [ ] **Pre-capture checks:** Jackal immobilized; e-stop armed. Verify field laptop sees all topics (IMU, VLP-16, D435, battery, odometry). Mini 5 Pro batteries full, SD card formatted.
- [ ] **Marker or RTK:** Paper uses a 1.4 m ArUco marker on the robot (visible from drone). Alternatively, obtain RTK base station coordinates and verify rover fix quality.
- [ ] **Time sync:** at session start and end, do a visible event (e.g., human claps near the marker, or Jackal bumps a small obstacle). Record the frame time and IMU spike time; estimate linear drift as (t_end_offset - t_start_offset) / session_duration_s.
- [ ] **Drone lead:** Paper uses ~4 m ahead. For Mini 5 Pro at legal altitude: start at 10–15 m AGL, hover 4 m ahead of Jackal, then move forward in 50 m steps as it advances.
- [ ] **Capture:** Run `bash scripts/record_jackal_outdoor.sh lane01 "$PWD/rosbags" --duration 120`. Jackal driver maintains steady ~0.3 m/s; pilot maintains steady hover.
- [ ] **After each pass:** Write surface type, speed, marker visibility, and sync event times into `field_notes.json`. Copy Mini 5 Pro MP4 and DJI logs to a separate folder, list file hashes.
- [ ] **Data preservation:** Keep raw MP4, raw ROS bag, and a verified copy on a second drive before leaving the site.

**After session (offline):**

- [ ] Audit the rosbag: `python3 scripts/field/record_outdoor.py audit --session <path> --output /tmp/postflight.json`. Verify no failures in the report.
- [ ] Spot-check IMU: plot az over time for one pass; it should show repeatable spikes/dips on the same ground type across runs.
- [ ] Register poses to the Mini 5 Pro video: extract keyframes and use visual landmarks or the ArUco marker to measure registration error.
- [ ] Verify label variety: compute log band-power (1–30 Hz or 1–15 Hz if 50 Hz IMU) for each surface type; confirm surfaces are distinct (Mz range > 0.5).

## 5. Decision Table: Which Source First?

| Source | Pros | Cons | Time to first labels | Use if |
|---|---|---|---|---|
| **Paper dataset** | proven 2.8 km, exact method, ResNet18 baseline available | may not arrive, licensing unclear, different robot/IMU | unknown (depends on the authors) | authors share within 2 months |
| **Colleague's data** | existing, real robot, real terrain | IMU rate ≥ 60 Hz unconfirmed; may not be synchronized | unknown until a sample is inspected | they have RTK or markers, IMU at ≥ 60 Hz, footage overlap > 80% |
| **Jackal field session** | full control, real Jackal, known IMU (50 Hz → 1–15 Hz limit) | weather, logistics, 3–5 person-hours on site, pilot and driver needed | unknown (weather, people, recording fix) | colleague data unavailable or colleague data fails validation |

**Recommendation:** Start with **paper dataset request** (lowest effort: one email to Fortin et al.); in parallel, **ask colleague questions** in Checklist B. If colleague data exists and has RTK/markers, **start validation in parallel**. Field session is the **fallback if both fail**, and it will advance the Jackal localization and IMU characterization that future work needs anyway. Do not attempt field session until stationary smoke test passes.

---

**Related:** `docs/outreach/2026-09-24_email_fortin_dataset_request.md`, `docs/guides/JACKAL_OUTDOOR_CAPTURE.md`, `rosbags/README.md`, `ml/data_readiness/README.md`, `experiments/README.md`.


*Reviewed 2026-09-26 by the main session: invented time estimates and a fixed label-variance threshold removed; IMU band corrected (50 Hz → ≤ ~20 Hz).*
