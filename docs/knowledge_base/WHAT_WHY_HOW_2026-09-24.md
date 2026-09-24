# What happened, why, how we found it, how we fixed it — 2026-09-24

Researcher's record of the Cesium test rounds. Short form of each entry lives in
the topic files of this knowledge base.

## A. The scientific result

**What:** In two test rounds (57 and 120 samples) no model — ResNet18, DINOv2,
DINOv3, colour ridge — predicted vibration better than a constant. DINOv2/DINOv3
were significantly *worse*.

**Why:** In this simulator the vibration label does not depend on what the
ground looks like. 85% of label variance lies *within* a run (one surface, one
line). The Husky feels bumps and seams of the Cesium photogrammetry collision
mesh, which are not visible in the aerial image.

**How we found it:** An oracle given each patch's *true* surface type also failed
to beat the constant (RMSE − constant +0.0015, 95% CI [−0.017, +0.040]). If
knowing the surface cannot predict the label, no image model can.

**Why DINO is worse than a constant, not just equal:** ~100 samples and a
384-dimensional feature let the regression head fit noise. When the label carries
no learnable signal, fitting noise raises error above the constant. This says
nothing about DINO on data where the signal exists.

**What it means:** More Cesium runs will not change the answer. Needed: data where
roughness comes from real surfaces (field data), or a simulated terrain whose
physical roughness is tied to its appearance (a positive control).

## B. Simulator problems

| What happened | Why | How we found it | Fix | Evidence |
|---|---|---|---|---|
| Robot's logged speed 0.33 m/s while it reported 0.9 | Editor throttled itself to 3.5 fps when unfocused; the setting was in the wrong config section, so it was ignored | 19,000 RPC polls/s saw only 3.5 distinct positions/s | Correct config section; run standalone | 56 fps, physics 1.01× real time |
| Timestamps 20% slow | `SteppableClock` advances a fixed 3 ms per tick, not real time | Sim clock ÷ wall clock = 0.797 | `ScalableClock` 1.0 | 0.999 |
| Robot fell through the world at launch | Spawned before Cesium collision existed; pausing does not help because Cesium does not stream while paused | 240 s paused: camera saw only sky, depth 65504 | Launch in slow motion (`slomo 0.02`) until ground renders | Lands every time |
| Robot drove "underground" | The imported landscape sat 33 m below the Cesium surface | Front camera showed Cesium from below | Removed landscape; PlayerStart restored | Views normal |
| Robot fell through when placed at a new spot | Teleported where tiles had not streamed; or below local ground (per-area height where ground was 1.6 m higher) | z jumped to 190 m / 3,374 m | Drone first confirms ground there; place under 5% time; height measured, not assumed; landing verified | 9 clean placements after the fix |
| Husky "resting" in mid-air | Chaos physics body asleep at spawn | z = 0.000, no contact; throttle made it drop | Wake with a small throttle input | Dropped to ground, z 4.80 |

## C. Capture problems

| What happened | Why | How we found it | Fix | Evidence |
|---|---|---|---|---|
| Drone orbited at 35–45° tilt | 20 Hz stream of velocity commands destabilised the flight controller; once, two followers ran at once | Plain hover settled to 0°; a single smooth move peaked at 4.8° | Glide: one smooth move every 2 s | Tilt p95 3–8° |
| Husky circled between runs | Throttle arcs on a 6 m radius; pivot "stuck" check counted distance only; pivoting while rolling | User observed; heading 54–62° off after transfers | Place robot at each start (simulation); no transfers | Heading exact at every start |
| IMU logger quit before the run | Its self-check compared two readings on a moving robot; its ready message was buffered | Capture folders with 0 IMU rows | Wait for the logger before moving; unbuffered output | IMU in every later run |
| Drone on the ground at capture start passed checks (SW2, SW4) | "In frame" checked horizontal distance only | Height over ground dropped to ~0 m in 16–22% of frames | Height gate 7–13 m at capture; importer skips such frames | SW4 excluded (46 m/s² jolt = drone hit Husky) |
| Routes clipped obstacles; lawns marked as obstacles | Hand-picked lines; single flat ground model on slopes | Route checker; planning map mostly red | Automatic route search; morphological ground model | 12 clear routes, 25–44 m |

## D. Data problems

| What happened | Why | How we found it | Fix | Evidence |
|---|---|---|---|---|
| Label band 1–30 Hz impossible | Husky IMU updates once per rendered frame (~40–55/s); 85–90% of samples repeat | Counted value changes, not timestamps | Rebuild IMU from genuine updates; band 1–15 Hz | Documented deviation from the paper |
| Robot visible in 5 m patches | Clearance 3.5 m was measured for 2 m patches | Contact sheet showed the Husky in 4 of 24 | Clearance = patch/2 + 2.5 m = 5 m | 0 of 120 patches |
| Import failed for 1 Hz runs | Drone poses 1.21–1.25 s apart, limit was 1.2 s | "no frames found" | Limit 1.3 s, backed by a held-out error test | p95 14.6 cm |
| Too few samples in round 1 | Routes 13–23 m; 5 m label windows; speed changes | 3–8 samples/run | Routes 25–44 m, run-up, integral speed control | 9–19 samples/run |

## E. My own process mistakes

| What | Why | Fix |
|---|---|---|
| Killed my own shell (`pkill -f`) | The pattern matched my own command line | Stop by exact PID only (`tooling.md`) |
| Closed the editor with unsaved tilesets | Did not check for unsaved work | Ask before stopping the user's editor |
| Datasets saved under `results/` | Did not follow the repo structure | Datasets now go to `datasets/` |
| Dashboard button teleported the drone and overwrote a map file | Probed an action endpoint | File restored from git; button documented |
