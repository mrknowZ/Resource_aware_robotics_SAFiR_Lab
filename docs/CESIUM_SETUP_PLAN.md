# Cesium for Unreal — Linux Setup Plan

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
| `docs/unreal_engine_hercules_guide.md` | project-authored GUI walkthrough: Cesium panel → Connect to ion → *Blank 3D Tileset* / *Google Photorealistic 3D Tiles* → `CesiumGeoreference0` → *Place Georeference Origin Here* → `F` to focus. No scripts, no Linux notes. |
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

- HERCULES core requires **UE 5.2.1 exactly** (`docs/HERCULES_READINESS.md`).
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

### Step 3 — SMALL-SCALE SMOKE TEST (one tiny area)
- Use the GUI flow from `docs/unreal_engine_hercules_guide.md`.
- Add a `CesiumGeoreference` and set its origin to a **Sherbrooke** lat/long —
  candidate: the **3IT / Université de Sherbrooke campus** (approx
  **45.378 N, −71.926 W** — *verify against an authoritative source in-step*).
- Stream **one small area only** — whichever is cheapest to stand up first:
  either a **default Cesium ion sample tileset** (e.g. Cesium OSM Buildings /
  the ion "Melbourne" sample) for a pure plumbing check, **or** Google
  Photorealistic 3D Tiles clipped to a ~**300 m** radius around the georef
  origin. Not the geofence.
- Checks:
  1. tiles load and render at ground level;
  2. **geo-registration**: a known landmark (a specific campus building / road
     intersection) sits at its real-world coordinates (compare the georef origin
     readout and a probe pin against a map service);
  3. **frame rate** usable at ground level and at ~100 m altitude (record fps);
  4. **cache growth**: `stat` `cesium-request-cache.sqlite` before/after; derive
     MB streamed for that ~300 m area → extrapolate to 5 km and 10 km.
- Cap the cache: Project Settings → Cesium → *Maximum Cached Items* /
  *Maximum Cached Bytes* (set an explicit ceiling well under NVMe headroom).
- Commit.

### Step 4 — VALIDATE COEXISTENCE (the real risk)
- With the small tileset + georeference active, `Play`.
- Confirm the **HERCULES Husky + drone spawn** and the **Husky drives** and the
  **drone flies** on/over the Cesium tiles (tileset collision enabled; georef
  origin at the spawn point).
- Explicitly watch for the known failure signatures
  (`memory/active-task-uav-terrain-awareness.md`): sim running below real-time,
  CPHusky wheels spinning with ~0 translation ("trapped on the tileset"), editor
  SIGSEGV in `SkidVehiclePawnSimApi::updateRenderedState`, Vulkan
  `VK_ERROR_DEVICE_LOST`.
- If the Husky will not drive on tiles, or the editor crashes → **STOP, write it
  up, do not attempt a workaround** (guardrail).
- Commit (pass or documented-fail).

### Step 5 — REPORT + DECISION POINT
- Update `docs/CURRENT_STATUS.md` and this doc: what works, open issues.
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

1. **Geofence size — the user's call, not decided here:** ~10 km-diameter Parc du
   Mont-Bellevue (mountain / off-road terrain) vs ~5 km-diameter centered on 3IT
   (closer, easier). Step 5 will bring the tile-streaming + disk numbers to
   inform this.
2. **Cesium ion token:** a token is already configured (Google tiles load). Is it
   a personal Cesium ion account or the shared/default token? Google
   Photorealistic 3D Tiles have quota + Google's terms of use — confirm the
   Sherbrooke area is within quota before any geofence import.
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
