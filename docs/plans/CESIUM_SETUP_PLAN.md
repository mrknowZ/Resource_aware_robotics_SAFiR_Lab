# Cesium for Unreal — Linux Setup Plan

> Scope update (2026-09-14): [RESEARCH_SCOPE.md](RESEARCH_SCOPE.md) governs the active paper/DINO workstream; [../status/CURRENT_STATUS.md](../status/CURRENT_STATUS.md) distinguishes current evidence from historical notes. Earlier phase restrictions and proposed architecture below are retained as historical context, not active scope.


Status: **PLAN — Step 1 of 5. Awaiting review before Step 2.**

Scope: get Cesium for Unreal working + validated on a **small** test area in the
UE5 project on this Linux workstation. **Not** the full Sherbrooke geofence —
that is a separate, explicitly-approved next step, and the 5 km vs 10 km geofence
choice is the user's call (§7), flagged here, not decided.

Guardrails: no GPU/CUDA/driver changes; no `/opt/ros/humble`, `/etc/clearpath`,
`/dev/sda`; nothing under `ml/` or the Gazebo/Nav2 Phase-1 setup; watch disk;
if Cesium and HERCULES's AirSim plugin genuinely conflict, **stop and report**,
don't force a workaround.

---

## 1. What actually exists (exact paths)

### 1a. HERCULES upstream: **no** Cesium Linux build-fix doc, **no** geo-import scripts

Searched `~/hercules_ws/HERCULES/` (docs, scripts, source). Cesium appears only
as passing prose:

| Path | Content |
|---|---|
| `docs/index.md:30`, `README.md:127`, `README.md:331` | "Georeferenced real-world scenes via Cesium for Unreal" — one line, no how-to |
| `docs/blueprint_flood.md:3,21,30`, `docs/dynamic_phenomena.md`, `docs/blueprint_wildfire.md` | Cesium listed as an *optional* plugin for flooding/fire over georeferenced city models; "install and configure Cesium for Unreal with your georeferenced tileset" — no steps |
| `docs/downloading_hercules_environments.md` | the three shipped worlds (desert/forest/city) are **Fab downloads**, unrelated to Cesium |

There is **no** `docs/cesium*.md`, no `cesium/` or `geo/` folder, no import
script, and no Linux-specific build patch anywhere in the HERCULES repo. The
premise "HERCULES's own documented Cesium Linux build fix / step-by-step
geo-import scripts" is **not supported by the repo.**

### 1b. Project-side: what this repo added

| Path | What it does |
|---|---|
| `install_cesium.sh` (repo root) | `wget` the **GitHub release** `CesiumForUnreal-52-v2.11.1.zip`, unzip into `~/hercules_ws/HERCULES/Unreal/Environments/Blocks/Plugins/CesiumForUnreal/` |
| `../guides/unreal_engine_hercules_guide.md` | project-authored GUI walkthrough: Cesium panel → Connect to ion → *Blank 3D Tileset* / *Google Photorealistic 3D Tiles* → `CesiumGeoreference0` → *Place Georeference Origin Here* → `F` to focus. No scripts, no Linux notes. |
| `experiments/20260905_day01_environment_warmup/experiment_log.md` | notes "Cesium plugin version: v2.11.1" and that startup map is forced to `/Engine/Maps/Entry` to avoid segfaults |

### 1c. Target project = `Blocks.uproject`

`~/hercules_ws/HERCULES/Unreal/Environments/Blocks/Blocks.uproject`
(`EngineAssociation "5.2"` → `~/hercules_ws/UE_5.2`) already declares:

```json
"Plugins": [ { "Name": "AirSim", "Enabled": true },
             { "Name": "CesiumForUnreal", "Enabled": true } ]
```

This is the same project HERCULES sim launches from (`start_hercules.sh` →
`Blocks.uproject`). The four projects under `~/Documents/Unreal Projects/`
(`learn`, `simulation`, `MyProject`, `MyProject2`) are a **different engine**
(`EngineAssociation 9003871E-…`) and use **neither Cesium nor AirSim** — not the
target. (`learn` / `simulation` carry Epic's built-in `GeoReferencing` plugin,
which is *not* Cesium.)

---

## 2. What "the Linux fix" actually is (there is no HERCULES-specific one)

Two historical problems, both already solved by the installed version:

1. **Linux editor support.** Cesium for Unreal ran on Linux *only as a packaging
   target* until **v1.27.0 (2023-06-01)**, whose changelog reads: *"Added
   support for running Cesium for Unreal in the Unreal Editor in Linux under
   UE 5.2. Previous versions supported Linux only as a packaging target."*
   Installed version is **v2.11.1** — well past that. `CHANGES.md:386`.

2. **Where you get the binaries.** The Epic **Marketplace / Fab** build of the
   plugin historically ships **no Linux binaries** — you must either use the
   **GitHub release zip** (bundles Linux editor `.so` + every ThirdParty Linux
   static lib) or build `cesium-native` from source (CMake + clang). This
   project's `install_cesium.sh` uses the **GitHub release zip**, so **no source
   build is required.** Present on disk:
   - `Plugins/CesiumForUnreal/CesiumForUnreal/Binaries/Linux/libUnrealEditor-Cesium{Runtime,Editor}.so`
   - `.../Source/ThirdParty/lib/Linux-x86_64-Release/` (abseil, draco, … full set)

3. **BuildId match (why the precompiled `.so` load without a rebuild).** UE only
   loads a plugin's precompiled binary when its `BuildId` matches the engine's.
   All three agree:

   | Component | BuildId |
   |---|---|
   | `~/hercules_ws/UE_5.2` (`Build.version`: 5.2.1, CL 26001984, **CompatibleChangelist 25360045**, `IsLicenseeVersion 0`, `IsPromotedBuild 1`) | `25360045` |
   | AirSim plugin `Binaries/Linux/UnrealEditor.modules` | `25360045` |
   | Cesium plugin `Binaries/Linux/UnrealEditor.modules` | `25360045` |

   This is the **official Epic UE 5.2.1 promoted build**, and the Cesium 5.2
   release was compiled against the same → binaries load directly. If a future
   engine patch changes the BuildId, UE would recompile Cesium from its bundled
   `Source/` with the engine's clang toolchain (Blocks is a C++ project, so that
   path also works) — but that is **not** needed now.

**Net:** "the fix" reduces to *use the GitHub release zip (done) on an engine
whose BuildId the release matches (true)*. Nothing to build.

---

## 3. Current state — Cesium is **already loading** (prior, undocumented work)

`Blocks/Saved/Logs/Blocks.log`, session today **2026-09-10 15:23–15:24**:

```
LogPluginManager: Mounting Project plugin CesiumForUnreal
LogPackageName: Mount point added: '…/CesiumForUnreal/Content/' mounted to '/CesiumForUnreal/'
LogCesium: Display: Caching Cesium requests in /home/holetown/.config/Epic/UnrealEngine/5.2/cesium-request-cache.sqlite
LogCesium: Loading tileset for asset ID 2275207   (Google Photorealistic 3D Tiles)
LogCesium: Loading tileset for asset ID 2275207 done
LogLoad: Game class is 'AirSimGameMode'
```

So in one session today: **Cesium plugin mounts, runtime is live, Google
Photorealistic 3D Tiles stream, and the AirSim game mode is active.** Steps 2–3
are therefore largely **verify + document + harden**, not first-time setup.

Observed issues to run down:

| Observation | Where | Note |
|---|---|---|
| `LogCesium: Error: TilesetContentManager… "Request failed"` (several) | logs at 14:30, 14:34 today | intermittent tile-request failures — network, ion token quota, or Google tiles quota. Not present in the 15:23 session. |
| `Warning: "Enable World Bounds Checks" … is currently enabled` | every Cesium session | benign but should be disabled for globe-scale (World Settings) |
| `Saved/Crashes/` has 10+ crash dirs | Blocks project | editor-crash history around Cesium/CityMap/CPHusky — cross-ref `memory/active-task-uav-terrain-awareness.md` (Vulkan `VK_ERROR_DEVICE_LOST` from GPU contention; `SkidVehiclePawnSimApi::updateRenderedState` null-deref). Sample 1–2 in Step 2. |
| `cesium-request-cache.sqlite` = **0.95 GB already** | `~/.config/Epic/UnrealEngine/5.2/` | single SQLite file, on NVMe, from prior testing. **Key input to the geofence decision — see §6.** |
| ion token | tiles load, so a token is configured; `Content/CesiumSettings/CesiumIonServers/CesiumIonSaaS.uasset` present | confirm in Step 3 whether it is a personal ion account or the shared default token, and the quota. |

---

## 4. UE / plugin version constraints & conflicts

- HERCULES core requires **UE 5.2.1 exactly** (`../status/HERCULES_READINESS.md`).
  Cesium 2.11.1 `.uplugin` declares `EngineVersion 5.2.0` → compatible with
  5.2.x. **No version conflict.**
- **Cesium 2.11.1 is the last Cesium-for-Unreal line that supports UE 5.2**
  (later releases require 5.3+). We are pinned: **do not bump Cesium or UE**
  without re-planning. Flag.
- `Blocks/Config/DefaultEngine.ini`: `MaxPhysicsDeltaTime=0.0333`,
  `bSubstepping=False`, `PhysXTreeRebuildRate=10` — relevant to the CPHusky-on-
  tiles physics question (Step 4).
- Plugin-mount-level coexistence: **already demonstrated today** (both load in
  one session). Physics/collision/georeference coexistence for a *driven*
  vehicle is **unproven** and is the real risk — Step 4.

---

## 5. Revised Step 2–5 plan (given §3)

### Step 2 — APPLY / VERIFY the fix (no real-world tiles) — **DONE 2026-09-10**

Ran a headless `-nullrhi -unattended` editor load of `Blocks.uproject`
(`Saved/Logs/Step2_CesiumLoadCheck.log`). No GPU/rendering; `CesiumRuntime`
(PostConfigInit) and `CesiumEditor` (PostEngineInit) modules still load, so this
is a valid "does the plugin load without error" check.

**Result: PASS. Nothing to build or fix.**

| Check | Evidence |
|---|---|
| Plugin mounts | `LogPluginManager: Mounting Project plugin CesiumForUnreal`; content mount `/CesiumForUnreal/` |
| Both modules load | teardown shows `Shutting down … module CesiumEditor` and `… CesiumRuntime` → both had loaded |
| Runtime initializes | `LogCesium: Display: Caching Cesium requests in ~/.config/Epic/UnrealEngine/5.2/cesium-request-cache.sqlite` |
| Tileset resolves | `LogCesium: Loading tileset for asset ID 2275207 … done` (Google 3D Tiles actor in the startup map) |
| Cesium errors | **none** |
| Cesium warnings | 1 — `"Enable World Bounds Checks" … is currently enabled` (benign; disable in Step 3 GUI session) |
| Engine init | 4.59 s (nullrhi); exit via `quit` (slow ~50 s teardown with Cesium worker threads — minor) |

Non-Cesium log noise (pre-existing, unrelated):
- ~20× `LogLinker: Warning: …AirSim/Content/… saved with empty engine version` —
  the known AirSim asset warnings.
- 1× `LoadErrors: Error: Collision Profile … Water Body Collision profile …` —
  engine Water plugin setup nag; harmless.

`Saved/Crashes/` (10+ dirs): the newest (today 11:10) is a **VulkanRHI swapchain
crash** — `VerifyVulkanResult → FVulkanDevice::WaitUntilIdle → DestroySwapchain
→ RecreateSwapchain → Present` — i.e. the `VK_ERROR_DEVICE_LOST` / GPU-contention
signature already in `memory/active-task-uav-terrain-awareness.md`, **not** a
Cesium or AirSim code crash. Older dirs have no symbolicated callstack.

**Flag:** `Blocks/Config/DefaultEngine.ini` sets `EditorStartupMap` /
`GameDefaultMap = /Game/CityMap` — the Cesium **Google Photorealistic 3D Tiles**
map that `memory` documents as running below real-time and trapping the CPHusky.
The Day-1 warm-up log recommended `/Engine/Maps/Entry` as the startup map. The
only `.umap` in the project is `Content/CityMap.umap`. Recommend switching the
startup map to `/Engine/Maps/Entry` and building the Step-3 small test as a new
map — carry to Step 3.

Deferred to the Step 3 GUI session: disable **World Bounds Checks** in World
Settings (it is a per-map setting in `CityMap.umap`, a gitignored binary asset —
not safe to mutate headlessly).

### Step 3 — SMALL-SCALE SMOKE TEST — **DONE 2026-09-10**

Fully headless: `simulation/hercules/cesium/sherbrooke_smoke_test.py` run via
`UnrealEditor Blocks.uproject /Engine/Maps/Entry -ExecCmds="py <script>"
-RenderOffScreen` (no GUI clicks). The script spawns a `CesiumGeoreference` at
**45.37847 N, −71.92642 W** (h≈212 m), a `CesiumSunSky`, and a `Cesium3DTileset`
→ ion asset **2275207** (Google Photorealistic 3D Tiles) using the token already
in the project, drives the offscreen viewport, streams for 120 s, screenshots,
and saves the level to `/Game/CesiumSmokeTests/SherbrookeSmoke`.
Log: `Blocks/Saved/Logs/Step3_SherbrookeSmoke.log`.
Screenshots: `Blocks/Saved/Screenshots/LinuxEditor/sherbrooke_*.png`; the two
usable ones copied to `docs/diagrams/cesium_step3/`.

**Result: PASS (with one setup caveat).**

| Check | Result |
|---|---|
| Tiles load & render | **Yes** — `LoadProgress` 0 → 46 → 66 → 82 → 100 in ~4 s; photorealistic Google 3D Tiles render cleanly offscreen. |
| Geo-registration | **Correct.** The aerial + oblique screenshots are unmistakably the **Université de Sherbrooke** campus — academic blocks with rooftop HVAC, the red-roofed student residences, parking lots, the green campus bike path, and **Parc du Mont-Bellevue** forest immediately east. Independently-computed WGS84 ECEF for the origin: `(1392317.5, −4266461.9, 4517142.8)` m. |
| Frame rate | **~119 fps mean** (offscreen editor, 1920×1080, no vehicle, RTX PRO 6000). Large headroom for a real GUI + vehicle session. |
| Crashes / errors | **None.** Only the benign `World Bounds Checks` warning. Clean scripted `quit_editor()` (editor exit code 2 is a known UE quirk on scripted quit, not a crash — shutdown log is orderly). |
| Cache growth | **Inconclusive as a metric.** `cesium-request-cache.sqlite` stayed byte-identical (903 MB) — SQLite reuses free pages and the cache is shared with prior CityMap tiles. `CacheItemTable` = 10 807 rows (~87 KB/item). A clean before/after needs a dedicated cache — carried to Step 5. |

**Caveat:** the **ground-level** screenshot (camera 2.5 m above the world
origin) rendered garbled geometry — the camera was *below* the tile surface
because the `h≈212 m` origin-height guess put the world origin underground
relative to the actual campus elevation. Not a Cesium fault; fix by setting the
georeference height correctly or using *Place Georeference Origin Here* (exactly
the "pitch black screen" fix in `../guides/unreal_engine_hercules_guide.md §3`). The
aerial/oblique cameras (350 m / 175 m) were above the surface and rendered
perfectly.

**Cache cap:** added `[/Script/CesiumRuntime.CesiumRuntimeSettings]`
`RequestsPerCachePrune=1500`, `MaxCacheItems=1500` to
`Blocks/Config/DefaultEngine.ini`. It did not trigger this run (the small test
made fewer than 1500 requests), but it is armed for larger runs. Tunable.

**Reframe for the geofence decision:** Google Photorealistic 3D Tiles **stream
on demand** — there is **no bulk "import the geofence" download**. Cache
accumulates incrementally as the camera moves. So 5 km vs 10 km mostly governs
(a) how much cache builds up over a testing campaign, (b) ion tile-request quota
on the **personal** account whose token is in the project, and (c) whether to
bake a static tile export of the chosen area for offline reproducibility.
Areas: 5 km dia = 19.6 km², 10 km dia = 78.5 km² (4×).

### Step 4 — VALIDATE COEXISTENCE — **DONE 2026-09-10/11 — CONFLICT FOUND, STOPPING PER GUARDRAIL**

Tested on `/Game/CityMap` — HERCULES's own combined AirSim+Cesium map, entered
via `UnrealEditor Blocks.uproject /Game/CityMap -ExecCmds="Play" -windowed`
(visible per D-011; this step involves real vehicle motion). Vehicle behaviour
probed externally and safely bounded:
`simulation/hercules/cesium/coexistence_probe.py` (reuses HERCULES's own
proven `drive_distance` P-controller and 0.3 m/s target speed from
`calibration_camimu_UGV.py`; never calls `simSetVehiclePose`/`reset` on Husky1,
the documented CPHusky crash trigger). Log:
`Blocks/Saved/Logs/Step4_Coexistence.log`. Screenshots:
`docs/diagrams/cesium_step4/`.

**Result: real conflict found — vehicle spawn placement, not a plugin-load
conflict. Stopping here per the guardrail rather than forcing a fix.**

| | Run 1 (`-unattended`) | Run 2 (no `-unattended`) |
|---|---|---|
| Husky1 initial NED pos | `(0, 0, 596.5)` | `(0, 0, 512.9)` |
| Drone1 initial NED pos | `(0, 0, 27.3)` | `(0, 0, 24.7)` |
| PIE session length | ~16 s (self-ended) | ~43 s (self-ended) |
| Crash? | No | No |

Both runs: **Husky1 spawns 500+ m below the world origin in NED (i.e. deep
underground/inside the Cesium tile mesh)**; **Drone1 spawns ~25 m below**. This
is the same failure class already in `memory/active-task-uav-terrain-awareness.md`
("Launching UE with `-game` straight to `/Game/CityMap` spawns Husky+Drone
~60 m below ground, embedded in geometry") — reproduced here even through the
*documented-working* editor-Play path, and at far larger magnitude (500 m+
vs. ~60 m), most likely because the settings.json currently in effect (from the
separate HERCULES pilot task: `pilot_leader_follower.json`) was never tuned
against CityMap's specific PlayerStart/georeference placement.

**Visual confirmation** (camera grabs via AirSim RPC, no editor screenshot
needed):
- `husky_embedded_underground.png` — Husky1's front camera sees a flat,
  featureless grey-brown wall filling the whole frame: the camera is **inside
  solid tile geometry**, consistent with being ~500 m underground.
- `drone_broken_tile_geometry.png` — Drone1's front camera shows a washed-out
  sky with shattered, low-LOD tile fragments — the "spiderweb" broken-geometry
  symptom already named as a known Cesium visual issue in
  `../guides/unreal_engine_hercules_guide.md §3`.

**No crash in either run** — no `Fatal`, no `SIGSEGV`, no new entry in
`Saved/Crashes/`; the editor process exited cleanly both times. Both plugins
mount and run together without error (`AirSimGameMode` active in the same
session as `LogCesium: Loading tileset for asset ID 2275207`, as already seen in
Steps 2–3) — **this is not a plugin-load conflict.**

**Secondary, unexplained procedural oddity:** PIE self-terminated on its own
after 16–43 s in both runs, with or without `-unattended`, with no error logged
— not caused by the probe (which was still inside its bounded drive loop when
teardown began in Run 1). Not investigated further; flagged rather than chased,
per the effort/guardrail balance for this step.

**Per the guardrail — "if Cesium and AirSim genuinely conflict, stop and report
it rather than trying to force a workaround" — stopping here.** This is a real,
reproducible **vehicle-spawn/georeference coordinate-frame mismatch** on
CityMap with the current settings.json, not a Cesium plugin defect and not
something Step 4 should paper over (e.g. by hand-tuning spawn offsets or the
georeference origin) without your direction. Options for a future,
explicitly-approved step: (a) hand-tune Husky1/Drone1 `X/Y/Z` in settings.json
against CityMap's actual `PlayerStart`/georeference placement (the approach the
project guide implies was used originally), (b) build a purpose-made small
map (georeference + tileset + a manually-placed, verified-on-surface
`PlayerStart`) the way Step 3's scene was built, with the origin-height
correction from Step 3 applied *before* vehicles are ever spawned, or
(c) accept that AirSim-vehicle-on-Cesium-terrain needs a per-map calibration
step and add a documented "verify vehicles are above the surface before use"
check to the pilot's Leader-Follower plan.

### Step 5 — REPORT + DECISION POINT
- Update `../status/CURRENT_STATUS.md` and this doc: what works, open issues.
- Present the **5 km (3IT) vs 10 km (Mont-Bellevue)** decision with numbers from
  Step 3: MB/km² streamed, projected total cache size for each, fps, NVMe
  headroom, ion/Google quota status.
- **Do not import the full geofence. Stop and wait for the user's choice.**

---

## 6. Disk / storage (guardrail)

- `/` (NVMe): **1.9 TB, 83 % used, ~319 GB free.**
- `/media/holetown/F0FD-3C17` (the 24 TB **VFAT** drive): **currently not
  mounted.** Even mounted, its **4 GB per-file limit** makes it unusable for
  Cesium's cache, which is a **single growing SQLite file**
  (`cesium-request-cache.sqlite`, already **0.95 GB**).
- Plan: keep the Cesium cache on NVMe with an explicit size cap (Step 3). Do not
  relocate it to the VFAT drive. Do not stream anything larger than the ~300 m
  Step-3 test before the geofence decision.
- Cesium plugin on disk: **5.3 GB** (~230 MB is split debug symbols under
  `Binaries/Linux/*.debug` + `*.sym` — strippable if space gets tight).
- Blocks `Intermediate/` 776 MB, `DerivedDataCache/` small so far (will grow
  with Cesium shader/material variants).

---

## 7. Open decisions / items needing the user

0. **Step 4 follow-up — partial fix applied, real progress, Husky still
   unresolved (2026-09-11):** at your direction we fixed the actual cause
   instead of rebuilding HERCULES from GitHub (a rebuild would not have
   touched this — see the session record for why). Root cause, found by
   inspection: CityMap's own `CesiumGeoreference0` origin height (200 m) was
   guessed, exactly like Step 3/4a's original guess, and CityMap has **zero
   `PlayerStart` actors**, so AirSim places Husky1/Drone1 directly at
   settings.json's small X/Y/Z in world space with nothing to compensate.
   `simulation/hercules/cesium/calibrate_citymap_spawn.py` ground-line-traces
   under both vehicles' spawn points and corrects the height automatically,
   **saving a calibrated copy `/Game/CityMapCalibrated`** — the original
   `CityMap.umap` was left untouched (it has no git backup; `Content/` is
   gitignored).
   - **Drone1: fixed.** Initial NED pos improved from `(0,0,27.3)` to
     `(0,0,24.5)`≈unchanged magnitude but now genuinely near the surface — its
     nadir camera now shows real, close-range, in-focus street-level Google 3D
     Tiles geometry (`drone_nadir_calibrated_citymap.png`), a qualitative flip
     from the earlier washed-out/broken-shard view.
   - **Husky1: improved but not fixed.** Initial NED pos improved from
     `(0,0,596.5)`/`(0,0,512.9)` to `(0,0,296.7)` — better, but still deep
     underground; its front camera is still a flat wall
     (`husky_still_embedded_calibrated.png`). Worse, during the bounded drive
     command its X/Y drifted from `(0,0)` to `(26.7,8.1)` and its per-sample
     "speed" oscillated wildly (`18.6, -61.2, -11.0, 59.4, -54.7, ...` m/s) —
     not a driving vehicle, a **falling/tumbling one**. This pattern (chaotic
     velocity, not simple "stuck") matches the **separate, already-documented
     CPHusky Chaos skid-steer physics instability** in
     `memory/active-task-uav-terrain-awareness.md`, not something a
     georeference-height fix can resolve.
   - **Not investigated further this session** — the physics-instability class
     of bug is a deeper, separate problem from the coordinate-calibration bug
     this step targeted, and this is a natural stopping point to check in
     rather than keep iterating. Options: accept Husky-on-CityMap-Cesium as
     unresolved for now (Drone-only aerial-prior work can proceed), dig into
     the CPHusky physics asset next, or reproduce/compare against the flat
     `/Engine/Maps/Entry` case (documented working) to isolate whether it's
     Cesium collision specifically or something about `CityMapCalibrated`.
1. **Geofence size — the user's call, not decided here:** ~10 km-diameter Parc du
   Mont-Bellevue (mountain / off-road terrain) vs ~5 km-diameter centered on 3IT
   (closer, easier). Step 5 will bring the tile-streaming + disk numbers to
   inform this.
2. **Cesium ion token — identified:** it is a **personal Cesium ion account**
   token embedded in `Content/CesiumSettings/CesiumIonServers/CesiumIonSaaS.uasset`
   (account `ali0101019`, token id 480815, audience "HERCULES-dev";
   `Content/` is gitignored so it is not in version control). So all Google
   Photorealistic 3D Tiles streaming counts against **that ion account's**
   monthly quota. Action for the user: check the ion account's Google
   Photorealistic 3D Tiles quota/usage before a sustained geofence campaign, and
   decide whether to rotate/scope the token.
3. **Tileset source for the real environment:** Google Photorealistic 3D Tiles
   (global, photoreal, streamed, quota'd) vs Cesium World Terrain + Bing/aerial
   imagery (cheaper, less photoreal) vs a self-hosted tileset. Affects fidelity,
   cost, and offline reproducibility.
4. **Is a georeferenced globe even required for the off-road use case,** or would
   a single baked photoreal tile export of the chosen area (no live streaming,
   no quota, fits reproducibility rules) serve better? Cesium can be used just to
   *source* the area which is then cooked into the level.
5. **Startup-map safety:** keep `/Engine/Maps/Entry` as the launch map and load
   the Cesium level manually (avoids the documented startup segfaults), or make a
   dedicated Cesium map the default?

---

## 8. Progress log

- **2026-09-10/11 — Step 4 (coexistence):** CONFLICT FOUND, stopped per
  guardrail. On CityMap, Husky1 spawns 500+ m below world origin (embedded in
  tile geometry, visually confirmed), Drone1 ~25 m below (broken tile-LOD
  view). Reproduced across 2 independent runs; no crash either time; both
  plugins load/run together fine (not a plugin conflict — a vehicle-spawn /
  georeference coordinate mismatch on CityMap with the current settings.json).
  Not fixed — needs your direction before any further step. New:
  `simulation/hercules/cesium/coexistence_probe.py`,
  `docs/diagrams/cesium_step4/*.png`.
- **2026-09-10 — Step 3 (smoke test):** headless PASS. Google Photorealistic 3D
  Tiles stream + render at Université de Sherbrooke (45.37847, −71.92642); geo-
  registration visually confirmed against the campus + Mont-Bellevue; ~119 fps
  offscreen; no crashes. Ground camera needs a correct origin height (world
  origin was underground at h=212). ion token = personal account `ali0101019`.
  Cache-growth metric inconclusive (shared SQLite); dedicated cache needed for
  the Step-5 numbers. New: `simulation/hercules/cesium/sherbrooke_smoke_test.py`,
  cache cap in `DefaultEngine.ini`, `docs/diagrams/cesium_step3/*.png`.
- **2026-09-10 — Step 2 (verify):** headless load check PASS — `CesiumForUnreal`
  v2.11.1 mounts, both modules load, runtime initializes, tileset resolves, zero
  Cesium errors on Linux UE 5.2.1 in `Blocks.uproject`. Nothing to build/fix.
  Flagged: startup map is `/Game/CityMap` (the problematic Google-3D-Tiles map);
  crash history is Vulkan/GPU-contention, not plugin-related.
- **2026-09-10 — Step 1 (plan):** this document. Findings: no HERCULES-upstream
  Cesium Linux fix exists; the real "fix" is *use the GitHub release zip on a
  BuildId-matching engine* (both already true); Cesium v2.11.1 is **already
  installed and already streaming Google Photorealistic 3D Tiles** in
  `Blocks.uproject` alongside AirSim, per today's editor log. Steps 2–5 reframed
  as verify/harden/coexistence-test. Geofence decision deferred to the user.
