# Plan — verify, optimise and train on session-3 data, then prepare deployment (2026-10-09)

**User decision (2026-10-09):** no new data session. Use only the session-3 data:
- recording R1 with video 0016;
- recording R2 with video 0022.

Verify every frame, robot position, patch and reading before any training. Then optimise the dataset, train, and
prepare deployment. Disk cleanup and the GitHub push are on hold.

**Safety (AGENTS.md):** Claude prepares the deployment, meaning the maps, routes and commands. Only a human starts
any motion of the real Jackal.

**Integrity:** nothing is invented or hand-edited. Flagged data is excluded with a written reason, never "corrected"
by guessing. Every step is logged in `experiments/20261007_jackal_outdoor_s3/drone/WORKLOG.md`.

## Phase A — verify everything (gate before any training)
1. **Robot track on EVERY frame.**
   - Re-run the tracker with step 1 (all 49 246 + 13 748 frames).
   - Per frame, check that the robot detected in the video is where the odometry says it is. Fit a local
     leave-one-out mapping over ±2 s and report the residual in metres.
   - Also per frame: heading (robot axis vs odometry yaw) and speed (pixel motion vs wheel speed).
   - Flag frames with residual > 0.15 m, heading error > 10°, or a speed mismatch > 30 %. Flagged frames are never
     used as anchors.
2. **Every reading (each 1.5 m label).** For each label, check the raw signals inside its time window:
   - IMU sample count and largest gap; odometry gaps;
   - stops, or speed outside 0.3–0.8 m/s;
   - large acceleration or turning;
   - power samples present.
   - Check whether the robot was really over the patch at that time: in the video the robot must be at the patch
     centre within 0.15 m.
   - Spikes: Mz far from its neighbours on the same surface. Inspect each spike before deciding.
3. **Every patch, by eye.**
   - Contact sheets of ALL canonical patches, with surface and Mz printed on them. Check that the surface label
     matches the image, and that there is no robot, person, shadow, blur or wrong place.
   - Automatic screens on every view: blur (Laplacian variance), dark or overexposed pixels, robot or person
     pixels.
4. **Reading vs patch.**
   - Mz and Mω per surface: the distribution, and outliers with their image.
   - Correlation with speed and pitch inside each surface (confounds).
   - Each mismatch (rough reading on smooth-looking ground, or the reverse) is checked against the video frame at
     that time.
   - Output: `results/20261009_s3_verification/VERIFICATION.md`, with a per-patch verdict table
     (keep / exclude + reason).

## Phase B — optimise the dataset (no new data)
- **Recover lost patches** (about 1 100 labels inside the video were dropped):
  - frames without a detection: use the step-1 track;
  - views: allow views after the robot has passed, if the ground is undisturbed;
  - spatial-block edge buffer: drop only training patches within 3 m of the test fold, instead of every patch near a
    block edge.
- **Variants decided BEFORE training** (preregistered, at most 3):
  - (a) the verified baseline set;
  - (b) a fixed 2 s label window, as in the simulation and paper;
  - (c) context patches of 3 m.
- Every variant is built with the same scripts and the same verification report.

## Phase C — train and evaluate
- Same protocol (`paper_protocol_cv.py`) and the same gates:
  - G1: beat the constant;
  - G2: beat the surface oracle;
  - plus the new-field test R1 → R2.
- The final model is chosen by the preregistered rule, never by looking at test results.

## Phase D — prepare deployment (no robot motion by Claude)
1. A map of the driven area from the drone video, stitched from the frames into robot odometry coordinates.
2. Predicted Mz/Mω cost map over that map.
3. An offline route test: compare the cost of planned routes vs straight routes, using the readings actually
   recorded where routes overlap the driven path.
4. A deployment package:
   - the cost map;
   - the waypoints in the robot's odometry and GPS frames;
   - a Nav2 / waypoint-follower config;
   - a checklist and exact commands **for the human operator**: e-stop tested, low speed, supervised.
5. **Honest status:** if the model does not beat the surface oracle, the cost map is effectively a surface map, and
   the deployment demonstrates the pipeline rather than a learned advantage. This is stated in the package.

## Order tonight
A1 (tracker on every frame runs in the background) → A2/A3/A4 → VERIFICATION.md → B → C → D.
