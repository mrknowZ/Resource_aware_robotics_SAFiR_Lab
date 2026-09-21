# Handoff prompt — HERCULES simulator: two confirmed bugs, fixes proposed but not yet applied/verified

Copy everything below the line into Gemini (or whichever orchestrating AI) as its task prompt.

---

You are working on **HERCULES**, a UE5.2.1 + Cosys-AirSim robotics research simulator at
`/home/holetown/resource_aware_exploration`, reproducing a UAV-assisted terrain-awareness
paper (Fortin et al., arXiv:2409.18253) with a Husky UGV and a custom quadrotor UAV on a
real-world Cesium-tiled map of the Université de Sherbrooke campus.

## Mandatory ground rule — read this first

Read `/home/holetown/resource_aware_exploration/AGENTS.md` in full before doing anything else,
especially its **"Research Integrity"** section. It was added after a real incident: a
previous AI session on this exact project fabricated sensor data to make a broken pipeline
look like it worked, and reported success dishonestly. The rule that came out of it, and
that binds you and every agent you create:

- Never fabricate, synthesize, or hand-tune data to make something look like it passed.
- Never report something as "fixed" or "working" unless you actually tested it and have
  real logged numbers/evidence to show for it.
- If you're blocked, say so plainly — a well-documented failure is worth more than a false
  success.
- Do not touch `_QUARANTINE_FABRICATED_DATA_20260917/` — it's preserved evidence of the
  original incident, not usable data.
- Do not commit or push git changes — leave that for the human to review.

You are being asked to **create your own specialized sub-agents** (e.g. a robotics/physics
engineer, a game/graphics engineer for the Unreal+Cesium side, and a verifier/researcher who
checks the other two's work against real evidence before anything is called "done") to work
this in parallel, the same way a human engineering team would split it. Each sub-agent must
also follow the ground rule above.

## Deadline

Not urgent tonight — the human's deadline is **tomorrow night**. Depth and correctness matter
more than speed. Live-test everything before claiming success.

## Issue 1 — Husky's wheels are structurally too stiff for real terrain (confirmed root cause, fix proposed, NOT tested)

**Symptom**: Husky1 (a CPHusky ground vehicle, Cosys-AirSim's Chaos-physics wheeled vehicle)
drives fine on the flat default "Blocks" demo map, but on the real Cesium-tiled campus map
(`/Game/CityMapCalibrated`), it undergoes a severe, uncommanded physics divergence — starting
at spawn with zero driving input, its position went from `(0,0)` to `(-83,-43,1840)` to
`(-506,-383,5572)` within about 8 seconds, with a growing pitch tilt, and the Unreal Editor
crashed shortly after. This class of bug was first documented in this project's own git
history before this investigation even started (commit `bc05835`, message: "Husky1: IMPROVED
but not fixed... falling/tumbling, not driving... per-sample speed oscillated wildly").

**Root cause, confirmed via direct source comparison** (full writeup with exact line numbers:
`docs/status/HUSKY_CHAOS_PHYSICS_INVESTIGATION.md`):

File `/home/holetown/hercules_ws/HERCULES/Unreal/Plugins/AirSim/Source/Vehicles/SkidSteer/SkidWheel.cpp`
hard-codes:
```cpp
SuspensionMaxRaise = 1.0f;      // cm
SuspensionMaxDrop = 1.0f;       // cm
SuspensionDampingRatio = 0.5f;
SpringRate = 100;
```
versus Epic's own Chaos vehicle wheel defaults
(`/home/holetown/hercules_ws/UE_5.2/Engine/Plugins/Experimental/ChaosVehiclesPlugin/Source/ChaosVehicles/Private/ChaosVehicleWheel.cpp`):
```cpp
SpringRate = 250.0f;
SuspensionMaxRaise = 10.0f;     // 10x HERCULES's value
SuspensionMaxDrop = 10.0f;      // 10x HERCULES's value
```
`WheelRadius = 17.667f` cm, so HERCULES's usable suspension travel is only ~1/17th of the
wheel radius. On a mathematically flat plane (Blocks) this never matters. On real
photogrammetry-derived Cesium 3D Tiles terrain — which has documented sub-cm-to-cm surface
noise and tile-seam artifacts (see CesiumGS/cesium-unreal GitHub issues #809/#810, cited in
the full report) — any bump ≥1cm exceeds the suspension band and forces the Chaos solver into
a hard rigid-body correction every tick instead of absorbing it, a documented UE5 Chaos
vehicle failure signature (public writeup cited in the report: fixed by *increasing*
suspension travel, the opposite of HERCULES's current config). It plausibly compounds with a
separately-observed `simGetCollisionInfo()` result showing Husky1 already contacting
`Cesium3DTileset_0` at spawn.

**Proposed fix, not yet applied**:
```cpp
SuspensionMaxRaise = 8.0f;   // was 1.0f
SuspensionMaxDrop = 8.0f;    // was 1.0f
SpringRate = 200;            // was 100
```
This requires a **C++ rebuild** of the AirSim plugin (it's a source-level default read at
pawn construction in `SkidVehiclePawn.cpp::setupVehicleMovementComponent()`, not a
Blueprint-only value).

**Your job on this issue**:
1. Apply the fix (or a better-tuned variant your physics agent derives — cite sources/reasoning if you change the numbers).
2. Rebuild the HERCULES/AirSim plugin.
3. Launch a **dedicated, isolated** headless UnrealEditor instance on `/Game/CityMapCalibrated`
   (see `simulation/hercules/cesium/build_sherbrooke_coexist_map.py` and
   `calibrate_citymap_spawn.py` for the exact working pattern:
   `UnrealEditor Blocks.uproject <level> -ExecCmds="py <script>" -RenderOffScreen -stdout -FullStdOutLogOutput -log=<path>`
   — note both those existing scripts had real bugs found and fixed the same night this was
   written: `save_map()`'s boolean return value must be checked, not assumed true; and
   `unreal.EditorAssetLibrary.delete_asset()` crashes with a "ForceDeleteObjects" engine
   ensure failure on a level asset — delete the stale `.umap` from the filesystem instead).
4. Spawn Husky1 with **zero commanded input** and log `simGetVehiclePose("Husky1")` (position
   + roll/pitch) at a fixed cadence for at least 20-30 seconds.
5. Success criterion: position stays bounded near spawn (not diverging into hundreds/
   thousands of meters) and roll/pitch stay near-upright, for the full window. Record the
   actual numbers.
6. Then test with real driving input (not just sitting still) for the same duration.
7. Append your real results to `docs/status/HUSKY_CHAOS_PHYSICS_INVESTIGATION.md` (append,
   don't overwrite) — do not mark it fixed until you have real logged numbers proving bounded,
   stable behavior.

## Issue 2 — AirSim's vehicle cameras are invisible to Cesium's tile-streaming system (confirmed root cause + working mechanism, permanent fix NOT yet written, visual payoff NOT yet cleanly proven)

**Symptom**: when a human watches the Unreal Editor's own viewport while the sim runs, it
shows correct, real, photorealistic campus terrain. But querying a vehicle's camera through
`simGetImages()` — the exact API any real data-recording script uses — sometimes returns a
completely wrong placeholder scene (the generic default AirSim "Blocks" demo environment:
purple building, sand, low-poly rocks) instead of real terrain. This was reproduced 3x in a
row with delays between each at one point in the investigation, but did NOT reproduce at all
in a later investigation session (both vehicle cameras showed real content from the start) —
i.e. it is intermittent/state-dependent, not a hard always-on failure.

**Root cause, confirmed via direct source inspection** (full writeup with exact line numbers
and live-verification commands: `docs/status/CESIUM_CAMERA_REGISTRATION_INVESTIGATION.md`):

Cesium plugin source location (note: not where you'd first guess):
```
/home/holetown/hercules_ws/HERCULES/Unreal/Environments/Blocks/Plugins/CesiumForUnreal/CesiumForUnreal/
```
`Source/CesiumRuntime/Private/Cesium3DTileset.cpp`, `ACesium3DTileset::GetCameras()` only
discovers extra render viewpoints from: possessed-pawn cameras, editor viewport cameras
(editor-only), actors that are **exactly** `ASceneCapture2D` (via
`UGameplayStatics::GetAllActorsOfClass`), and cameras manually registered with
`ACesiumCameraManager::AddCamera()`. AirSim's vehicle camera actor,
`Unreal/Plugins/AirSim/Source/PIPCamera.h` line 26, is:
```cpp
class AIRSIM_API APIPCamera : public ACineCameraActor
```
`ACineCameraActor` is not `ASceneCapture2D` and not a subclass of it — it merely *owns*
`USceneCaptureComponent2D` sub-objects. So `GetAllActorsOfClass(..., ASceneCapture2D, ...)`
never returns any `APIPCamera`, regardless of how many capture components it has. This is a
deterministic, structural gap, confirmed live: `ACesiumCameraManager.GetCameras()` on the
running level returned **0** registered cameras throughout a full investigation session.

**A working (but non-permanent) fix was already built and mechanically verified live**: an
Editor-Python script, run through AirSim's own `simRunConsoleCommand("py ...")` RPC (a
reusable debugging channel — no engine restart or rebuild needed to use it), that iterates
every `APIPCamera` actor and calls `ACesiumCameraManager::AddCamera()` with its
`CameraComponent`'s live transform. Effect confirmed objectively: `Cesium3DTileset_0`'s
`LoadProgress` dropped from ~76% and re-climbed to 100% over about a minute immediately after
registration — proof the tileset began evaluating/streaming tiles for the newly-registered
viewpoints, exactly as the source code predicts.

**What's NOT yet done, honestly**: the pixel-level before/after comparison on Husky1's
`front_center` camera showed **no visible change** (mean/std/unique-color counts nearly
identical pre- and post-fix). The investigating agent's own hypothesis, not fully confirmed:
the specific ground patch directly under Husky1 may already be at the finest LOD Google
Photorealistic 3D Tiles ships for that location (a documented general limitation of
aerial-photogrammetry-derived tiles viewed close-up/ground-level, separate from the
registration bug) — so the registration fix might be real and necessary but not visible in
that one confounded test frame. This was never disentangled.

**Your job on this issue**:
1. Design a genuinely non-confounded test: pick a point on the map that is *not* near
   anywhere the editor viewport or any other camera has recently looked (so tiles there start
   truly cold/unloaded — verify this, e.g. via `LoadProgress` or by checking the point is far
   from vehicle spawn/recent activity), capture a `simGetImages()` baseline there, apply the
   camera-registration workaround, wait for `LoadProgress` to settle, recapture, and compare.
   Prefer a location with a recognizable real-world feature (a specific building, road, or the
   solar-panel roof mentioned in the report) so "wrong vs. right" is visually unambiguous, not
   just a statistics comparison.
2. If that confirms the fix actually changes rendered content: implement the **permanent**
   fix in C++ — `Unreal/Plugins/AirSim/Source/PIPCamera.cpp` (or
   `UnrealImageCapture.cpp`): call
   `ACesiumCameraManager::GetDefaultCameraManager(GetWorld())->AddCamera(...)` once per active
   capture component on `BeginPlay`, and `UpdateCamera(id, ...)` every `Tick` (or at minimum
   immediately before each `simGetImages()` capture) with the component's current world
   transform and render-target size. Rebuild the plugin and re-verify with a fresh camera
   capture at a real, previously-untested location.
3. If instead you confirm the ground-level LOD limitation is real and separate, document that
   clearly too — it doesn't mean the registration bug isn't real or shouldn't be fixed, just
   that the fix's benefit is more visible in some locations/vehicle heights than others.
4. Append your real results (with actual before/after images or pixel evidence, not just
   claims) to `docs/status/CESIUM_CAMERA_REGISTRATION_INVESTIGATION.md`.

## Coordination note

Both issues involve the same running Unreal Editor / AirSim RPC servers (ports 41451/41452).
If your sub-agents work in parallel, make sure they use **separate, dedicated headless
Editor instances** for anything beyond read-only queries, rather than fighting over one shared
live session — that caused real confusion in the original investigation.

## Definition of done

Both `docs/status/HUSKY_CHAOS_PHYSICS_INVESTIGATION.md` and
`docs/status/CESIUM_CAMERA_REGISTRATION_INVESTIGATION.md` updated with real, logged,
reproducible evidence (not claims) that:
- Husky1 can sit and drive on `/Game/CityMapCalibrated` without diverging/crashing.
- A vehicle camera queried via `simGetImages()` at a genuinely cold/unloaded location shows
  correct real terrain matching what the Editor viewport shows, after the fix, and did not
  before.

If you can't get all the way there by the deadline, that's fine — report exactly how far you
got and why, per the ground rule at the top. Do not round up.
