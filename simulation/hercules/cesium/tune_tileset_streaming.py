"""
tune_tileset_streaming.py — make Cesium put COLLISION under the spawn point
before AirSim drops Husky1/Drone1, on /Game/CityMap.

THE SYMPTOM
  "When I start the simulation the tiling takes too much time to build,
   that's why the robot goes underground from the earth surface."

THE MECHANISM (established by prior sessions, restated here)
  Cesium3DTileset streams tiles -- and their Chaos physics meshes -- lazily,
  driven by camera proximity. AirSim spawns both vehicles on frame 1 of PIE.
  If no tile under (0,0) has produced a physics mesh yet, the vehicles free
  fall (~194 m measured on CityMap) and SimpleFlight can latch into its
  "ground lock" state permanently.

  So the fix is not "make tiles prettier sooner", it is:
    (a) guarantee SOMETHING solid exists under spawn as early as possible, and
    (b) stop Cesium from culling away the ground that is under/behind the
        robot but outside its forward-facing view frustum.

WHY (b) MATTERS MORE THAN IT LOOKS
  A ground robot's camera sits ~1 m above the surface looking forward. The
  ground DIRECTLY BENEATH AND BEHIND it is outside the view frustum. With
  Cesium's default EnableFrustumCulling=true, those tiles are "effectively
  ignored" -- so the one patch of terrain the wheels actually need is the
  patch Cesium is least motivated to load. Cesium's own source says so:

    "This will cause more tiles to be loaded, but helps to avoid holes and
     provides a more consistent mesh, which may be helpful for physics."
    -- Cesium3DTileset.h:458-459 (doc comment on EnableFrustumCulling)

EVIDENCE FOR EVERY PROPERTY BELOW
  Plugin: CesiumForUnreal v2.11.1 (CesiumForUnreal.uplugin: "VersionName": "2.11.1")
  Root:   Blocks/Plugins/CesiumForUnreal/CesiumForUnreal/
  Header: Source/CesiumRuntime/Public/Cesium3DTileset.h
  Impl:   Source/CesiumRuntime/Private/Cesium3DTileset.cpp

  C++ member (header:line)                 Python name (see MANGLING note)
  ---------------------------------------  --------------------------------
  MaximumScreenSpaceError         :360      maximum_screen_space_error
  PreloadAncestors                :380      preload_ancestors
  PreloadSiblings                 :390      preload_siblings
  ForbidHoles                     :402      forbid_holes
  MaximumSimultaneousTileLoads    :418      maximum_simultaneous_tile_loads
  MaximumCachedBytes              :430      maximum_cached_bytes
  LoadingDescendantLimit          :448      loading_descendant_limit
  EnableFrustumCulling            :468      enable_frustum_culling
  EnableFogCulling                :485      enable_fog_culling
  EnforceCulledScreenSpaceError   :508      enforce_culled_screen_space_error
  CulledScreenSpaceError          :534      culled_screen_space_error
  CreatePhysicsMeshes             :784      create_physics_meshes

  All twelve are UPROPERTY(EditAnywhere, ...) so set_editor_property reaches
  them, and all twelve are copied into the native TilesetOptions inside
  ACesium3DTileset::updateTilesetOptionsFromProperties()
  (Cesium3DTileset.cpp:1948-1972), which is called every frame from
  ACesium3DTileset::Tick (Cesium3DTileset.cpp:2133 -> :2178). That means the
  LOD/culling/loading knobs take effect LIVE -- no tileset rebuild needed.
  CreatePhysicsMeshes is the exception: it is in the rebuild list in
  PostEditChangeProperty (Cesium3DTileset.cpp:2312), so changing it destroys
  and re-creates the tileset. This script calls refresh_tileset() once at the
  end of the apply phase to cover that case uniformly.

  MANGLING note -- the snake_case names above are not guesses. Unreal derives
  them mechanically in PyGenUtil::PythonizePropertyName -> PythonizeName
  (UE_5.2/Engine/Plugins/Experimental/PythonScriptPlugin/Source/
   PythonScriptPlugin/Private/PyGenUtil.cpp:1827 and :1735): split the
  CamelCase identifier on word breaks, join with '_', lowercase. The property
  variant additionally strips a leading 'b' before an uppercase letter and a
  leading 'In' before an uppercase letter -- neither applies to any name here.
  The script still READS BACK every property after writing it and logs a loud
  FAIL if a name was rejected, so a bad name can never pass silently.

WHAT EACH SETTING DOES, AND WHAT IT COSTS
  maximum_screen_space_error (default 16.0 -> 32.0)
      Pixels of allowed error. Higher = coarser tiles chosen = far fewer
      bytes to fetch and far fewer physics meshes to cook = collision exists
      sooner. This is the single biggest speed lever.
      COST: the collision surface is a coarser approximation of the ground.
      See the "COLLISION ACCURACY" section below.

  forbid_holes (default False -> True)
      Cesium3DTileset.h:392-401: "the tileset will guarantee that the tileset
      will never be rendered with holes in place of tiles that are not yet
      loaded, even though the tile that is rendered instead may have low
      resolution. When false, overall loading will be faster, but
      newly-visible parts of the tileset may initially be blank."
      "Blank" == no triangles == no physics mesh == the robot falls. Trading
      a bit of refinement latency for a guaranteed low-res floor is exactly
      the trade this bug calls for.
      COST: refinement to full detail is delayed slightly.

  enable_frustum_culling (default True -> False)
  enable_fog_culling    (default True -> False)
      Stop discarding the terrain that is out of view -- i.e. the terrain
      under and behind the robot. Source explicitly frames frustum culling as
      the thing to disable for physics (Cesium3DTileset.h:458-459); fog
      culling is the same family (Cesium3DTileset.h:471-478).
      COST: more tiles loaded => more bandwidth, RAM and mesh cooking. This
      is why maximum_cached_bytes is raised in tandem.

  enforce_culled_screen_space_error (default False -> True)
  culled_screen_space_error         (default 64.0 -> 64.0, kept)
      Only meaningful once the two culling flags above are False. Source
      (Cesium3DTileset.h:487-506): with enforcement off, "refinement
      terminates at these tiles, no matter what their current screen-space
      error. The tiles are available for physics, shadows, etc., but their
      level-of-detail may be very low." Very low LOD collision under the
      wheels is how a robot ends up sunk into or hovering above the ground.
      Enforcing at 64.0 keeps out-of-frustum ground at a real, if cheap,
      resolution.
      COST: more refinement work on tiles you cannot see. Raise
      CULLED_SCREEN_SPACE_ERROR toward 128 if the load is too heavy.

  loading_descendant_limit (default 20 -> 0)
      Cesium3DTileset.h:438-447: "Setting this to 0 will cause each level of
      detail to be loaded successively. This will increase the overall
      loading time, but cause additional detail to appear more gradually."
      Gradual is what we want: a coarse floor that exists at t=0 beats a
      perfect floor that exists at t=20 s.
      COST: longer time to reach FINAL detail, and (my inference, not stated
      in the source) more create/destroy churn of physics meshes as each
      level replaces the last. Set to 20 to restore stock behaviour.

  maximum_simultaneous_tile_loads (default 20 -> 32)
      Cesium3DTileset.h:410-417: how many load tasks run at once. Google
      Photorealistic 3D Tiles are network-bound here, so more concurrency
      converts latency into throughput.
      COST: "a higher network- and processing load". Drop back toward 20 if
      the machine or the link saturates.

  maximum_cached_bytes (default 256 MiB -> 1 GiB)
      Cesium3DTileset.h:421-429: tiles beyond this budget are unloaded (never
      ones currently required). With frustum culling off we deliberately hold
      more tiles, so raise the ceiling or Cesium will churn -- unloading the
      ground behind the robot and re-fetching it on the next turn.
      COST: RAM.

  preload_ancestors / preload_siblings (both default True -> kept True)
      Siblings matter here: they are the tiles the robot drives ONTO next.
      Listed explicitly so a future reader knows they were considered and
      deliberately left on, not overlooked.

  create_physics_meshes (default True -> enforced True)
      Cesium3DTileset.h:771-784. Without it there is no collision at all.
      Asserted rather than assumed.

DELIBERATELY NOT TOUCHED
  enable_occlusion_culling -- inert in this project. ACesium3DTileset::
      GetEnableOcclusionCulling (Cesium3DTileset.cpp:423-427) ANDs it with
      UCesiumRuntimeSettings::EnableExperimentalOcclusionCullingFeature,
      which defaults false (CesiumRuntimeSettings.h:45-46) and is NOT set in
      Blocks/Config/DefaultEngine.ini. Changing it would also force a full
      tileset rebuild (Cesium3DTileset.cpp:2328).
  create_nav_collision -- source warns navmesh "calculations become very
      slow" (Cesium3DTileset.h:787-795). AirSim vehicles do not use it.
  CesiumGeoreference -- inspected; in v2.11.1 it exposes ONLY OriginLatitude
      /OriginLongitude/OriginHeight/Scale/ShowLoadRadii (CesiumGeoreference.h
      :162,:181,:198,:213,:252). It has NO streaming or LOD properties at
      all. Georeference height is a separate concern, already handled by
      calibrate_citymap_spawn.py -- do not conflate the two bugs.

COLLISION ACCURACY: WHY 32.0 AND NOT 64.0
  MaximumScreenSpaceError is a SCREEN-space budget, so the world-space error
  it permits scales with camera-to-tile distance: tiles near the camera are
  still forced to high detail, distant ones are allowed to be coarse. For a
  ground robot whose own camera is ~1-2 m from the ground it is standing on,
  the terrain under the wheels is near-field and therefore stays comparatively
  detailed even at an elevated MSSE -- which is precisely why raising MSSE
  buys a lot of load time while costing relatively little where the wheels
  are. 32.0 (2x stock) is the recommended working point: roughly a 4x
  reduction in tiles selected per unit of screen area, while curbs, ramps and
  steps near the robot survive.

  Going to 64.0+ is where ground-robot fidelity starts to break: near-field
  geometry visibly flattens, so small obstacles stop existing in collision
  and the drivable surface no longer matches what the camera renders --
  which corrupts any traversability experiment built on it.

  HONESTY NOTE: the exact screen-space-error formula lives in
  ViewState::computeScreenSpaceError, which is DECLARED in
  Source/ThirdParty/include/Cesium3DTilesSelection/ViewState.h:142 but
  IMPLEMENTED in the precompiled cesium-native static library. I could not
  read the implementation in this install, so the "4x fewer tiles" figure is
  the standard quadratic screen-area argument, not a number verified against
  this build. Treat 32.0 as a starting point to be confirmed empirically --
  which is exactly what this script's baseline-vs-tuned ground trace does.

  This script therefore MEASURES rather than asserts: it traces the ground at
  both spawn points BEFORE applying the settings and AGAIN after, and prints
  the delta. If |delta| stays within a couple of decimetres, the coarser LOD
  is geometrically adequate for a ground robot. If it jumps by metres, lower
  MAXIMUM_SCREEN_SPACE_ERROR back toward 16.0 and re-run.

DISK CACHE (repeat runs)
  Cesium keeps a process-global SQLite request cache. On Linux the path is
  FPaths::EngineUserDir() + "cesium-request-cache.sqlite"
  (CesiumRuntime.cpp:70-97), i.e.
      ~/.config/Epic/UnrealEngine/5.2/cesium-request-cache.sqlite
  Confirmed live in Blocks/Saved/Logs/*.log:
      "LogCesium: Display: Caching Cesium requests in
       /home/holetown/.config/Epic/UnrealEngine/5.2/cesium-request-cache.sqlite"

  It is tuned by two Config properties on UCesiumRuntimeSettings --
  MaxCacheItems (CesiumRuntimeSettings.h:68, stock 4096) and
  RequestsPerCachePrune (CesiumRuntimeSettings.h:57, stock 10000) -- both
  meta=(ConfigRestartRequired=true), read once into function-local statics
  (CesiumRuntime.cpp:104 and :117). They are NOT tileset properties and this
  script cannot set them; they live in Blocks/Config/DefaultEngine.ini under
  [/Script/CesiumRuntime.CesiumRuntimeSettings] and need an editor restart.

  FINDING: this project currently caps them at MaxCacheItems=1500 /
  RequestsPerCachePrune=1500 (DefaultEngine.ini:140-145, commented as a disk
  guardrail for the Sherbrooke smoke test). The cache file is already 313 MB
  with a 237 MB WAL alongside -- i.e. saturated at that cap. 1500 cached
  responses is very little for Google Photorealistic 3D Tiles, so every run
  re-downloads ground that was already fetched, which is a direct contributor
  to the slow cold start. Raising MaxCacheItems to 4096 (or higher, at the
  cost of a few GB of disk) is the cheapest available win for REPEAT runs,
  and is complementary to everything this script does. That edit is left to
  the operator because it is a disk-budget decision, not a physics one.

  Related, and why the existing pre-warm works: the cache is a function-local
  static shared by the whole process (CesiumRuntime.cpp:101-126), so tiles
  fetched while streaming in the EDITOR world are served from cache when the
  PIE world re-creates its tileset. reposition_viewport_over_spawn.py
  exploits exactly this. Run it (or leave REPOSITION_VIEWPORT below True)
  before Play for the fastest possible start.

COMPLEMENTARY RUNTIME LEVER (not applied by this script)
  ACesium3DTileset::GetCameras (Cesium3DTileset.cpp:1456-1485) selects tiles
  from the union of player cameras, scene captures, editor viewports AND any
  cameras registered with ACesiumCameraManager. So a virtual camera parked
  over the spawn point via ACesiumCameraManager::AddCamera
  (CesiumCameraManager.h:39-40) would force streaming there independently of
  where the robot is looking. That is a Blueprint/runtime change, out of
  scope for a level-property script, but it is the correct next step if
  these static settings are not sufficient on their own.

Run:
  UnrealEditor Blocks.uproject /Game/CityMap \
    -ExecCmds="py <this file>" -RenderOffScreen -stdout -FullStdOutLogOutput \
    -log=TuneTilesetStreaming.log

  NOTE: this opens the project, so no other UnrealEditor instance may be
  running against Blocks.uproject at the same time -- it will fight over the
  project lock. Close the live sim first.
"""

import unreal

# --- tuned values -----------------------------------------------------------
MAXIMUM_SCREEN_SPACE_ERROR = 32.0          # stock 16.0; see COLLISION ACCURACY
FORBID_HOLES = True                        # stock False; never a blank (=no collision) patch
PRELOAD_ANCESTORS = True                   # stock True; kept deliberately
PRELOAD_SIBLINGS = True                    # stock True; tiles the robot drives onto next
MAXIMUM_SIMULTANEOUS_TILE_LOADS = 32       # stock 20; network-bound, buy throughput
MAXIMUM_CACHED_BYTES = 1024 * 1024 * 1024  # stock 256 MiB; 1 GiB, needed with culling off
LOADING_DESCENDANT_LIMIT = 0               # stock 20; coarse floor appears immediately
ENABLE_FRUSTUM_CULLING = False             # stock True; keep ground under/behind the robot
ENABLE_FOG_CULLING = False                 # stock True; same family
ENFORCE_CULLED_SCREEN_SPACE_ERROR = True   # stock False; give culled tiles a real LOD floor
CULLED_SCREEN_SPACE_ERROR = 64.0           # stock 64.0; raise toward 128 if load too heavy
CREATE_PHYSICS_MESHES = True               # stock True; asserted, not assumed

# Ordered so the log reads like the Details panel. (python_name, value, stock)
TUNING = [
    ("maximum_screen_space_error",        MAXIMUM_SCREEN_SPACE_ERROR,        16.0),
    ("preload_ancestors",                 PRELOAD_ANCESTORS,                 True),
    ("preload_siblings",                  PRELOAD_SIBLINGS,                  True),
    ("forbid_holes",                      FORBID_HOLES,                      False),
    ("maximum_simultaneous_tile_loads",   MAXIMUM_SIMULTANEOUS_TILE_LOADS,   20),
    ("maximum_cached_bytes",              MAXIMUM_CACHED_BYTES,              256 * 1024 * 1024),
    ("loading_descendant_limit",          LOADING_DESCENDANT_LIMIT,          20),
    ("enable_frustum_culling",            ENABLE_FRUSTUM_CULLING,            True),
    ("enable_fog_culling",                ENABLE_FOG_CULLING,                True),
    ("enforce_culled_screen_space_error", ENFORCE_CULLED_SCREEN_SPACE_ERROR, False),
    ("culled_screen_space_error",         CULLED_SCREEN_SPACE_ERROR,         64.0),
    ("create_physics_meshes",             CREATE_PHYSICS_MESHES,             True),
]

# --- measurement / run control ---------------------------------------------
HUSKY_XY_CM = (0.0, 0.0)        # settings.json Husky1 X=0,Y=0
DRONE_XY_CM = (300.0, 0.0)      # settings.json Drone1 X=3 m,Y=0 -> 300,0 cm
TRACE_START_Z_CM = 10_000_000.0
BASELINE_WAIT_SECONDS = 45.0    # stream at CURRENT settings, then measure
TUNED_WAIT_SECONDS = 45.0       # stream at TUNED settings, then measure again
SETTLE_SECONDS = 8.0            # minimum dwell before trusting load_progress==100
REPOSITION_VIEWPORT = True      # park editor camera over spawn so streaming lands there
VIEWPORT_STANDOFF_CM = 8000.0   # 80 m above measured ground (matches reposition script)
SAVE_LEVEL = True


def log(msg):
    unreal.log(f"[TUNE-STREAM] {msg}")


def get_progress(ts):
    for fn in (lambda: float(ts.get_load_progress()),
               lambda: float(ts.get_editor_property("load_progress"))):
        try:
            return fn()
        except Exception:
            pass
    return -1.0


def ground_trace_z(world, x_cm, y_cm):
    """ECC_Visibility (TraceTypeQuery1) downward trace -- same method as
    calibrate_citymap_spawn.py / check_and_fix_tileset_collision.py, so the
    numbers here are directly comparable with those scripts' logs."""
    hit = unreal.SystemLibrary.line_trace_single(
        world, unreal.Vector(x_cm, y_cm, TRACE_START_Z_CM),
        unreal.Vector(x_cm, y_cm, -TRACE_START_Z_CM),
        unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [],
        unreal.DrawDebugTrace.NONE, True)
    if hit is None:
        return None
    tup = hit.to_tuple()
    if not bool(tup[0]):
        return None
    return float(tup[4].z)


def measure(world, tag):
    h = ground_trace_z(world, *HUSKY_XY_CM)
    d = ground_trace_z(world, *DRONE_XY_CM)
    log(f"[{tag}] ground trace Husky1 (0,0): "
        f"{f'HIT z={h:.2f} cm' if h is not None else 'NO HIT -- nothing solid to stand on'}")
    log(f"[{tag}] ground trace Drone1 (300,0): "
        f"{f'HIT z={d:.2f} cm' if d is not None else 'NO HIT -- nothing solid to stand on'}")
    return h, d


def report_delta(name, before, after):
    if before is None and after is None:
        log(f"  {name}: NO HIT both before and after -- settings did not fix this "
            f"spawn point; streaming budget or network is the limit, not LOD config")
    elif before is None:
        log(f"  {name}: NO HIT -> HIT z={after:.2f} cm  (collision APPEARED; this is the win)")
    elif after is None:
        log(f"  {name}: HIT z={before:.2f} cm -> NO HIT  (REGRESSION -- revert these settings)")
    else:
        dz = after - before
        verdict = ("within 25 cm, coarser LOD is adequate for a ground robot"
                   if abs(dz) <= 25.0 else
                   "MORE THAN 25 cm -- lower MAXIMUM_SCREEN_SPACE_ERROR toward 16.0 and re-run")
        log(f"  {name}: z {before:.2f} -> {after:.2f} cm, delta={dz:+.2f} cm  ({verdict})")


log("=== tune Cesium3DTileset streaming for spawn-time collision: START ===")
world = unreal.EditorLevelLibrary.get_editor_world()
log(f"level: {world.get_name() if world else 'NONE'}")

tilesets = unreal.GameplayStatics.get_all_actors_of_class(world, unreal.Cesium3DTileset)
if not tilesets:
    log("FATAL: no Cesium3DTileset actor found -- aborting without saving")
    unreal.SystemLibrary.quit_editor()
else:
    log(f"found {len(tilesets)} Cesium3DTileset actor(s); all will be tuned")
    primary = tilesets[0]

    if REPOSITION_VIEWPORT:
        unreal.EditorLevelLibrary.set_level_viewport_camera_info(
            unreal.Vector(0.0, 0.0, VIEWPORT_STANDOFF_CM),
            unreal.Rotator(-90.0, 0.0, 0.0))
        log(f"editor viewport parked over spawn at z={VIEWPORT_STANDOFF_CM:.0f} cm, "
            f"looking straight down -- Cesium streams around cameras "
            f"(Cesium3DTileset.cpp:1456 GetCameras)")

    state = {"t": 0.0, "phase": "baseline", "handle": None, "done": False,
             "baseline": (None, None)}

    def stop():
        state["done"] = True
        if state["handle"] is not None:
            unreal.unregister_slate_post_tick_callback(state["handle"])
        log("=== tune Cesium3DTileset streaming: END ===")
        unreal.SystemLibrary.quit_editor()

    def apply_tuning():
        log("--- applying tuned streaming properties ---")
        failures = []
        for name, value, stock in TUNING:
            try:
                had = primary.get_editor_property(name)
            except Exception as e:  # noqa: BLE001
                failures.append(name)
                log(f"  FAIL {name}: property not found on Cesium3DTileset ({e}) "
                    f"-- NOT applied; verify the name against Cesium3DTileset.h")
                continue
            for ts in tilesets:
                try:
                    ts.set_editor_property(name, value)
                except Exception as e:  # noqa: BLE001
                    failures.append(name)
                    log(f"  FAIL {name} on {ts.get_actor_label()}: {e}")
            # read back from the primary so nothing passes silently
            now = primary.get_editor_property(name)
            ok = (now == value)
            log(f"  {'OK  ' if ok else 'FAIL'} {name}: was={had} stock={stock} "
                f"-> requested={value} readback={now}")
            if not ok:
                failures.append(name)

        if failures:
            log(f"WARNING: {len(set(failures))} property/properties did not take: "
                f"{sorted(set(failures))}")
        else:
            log("all tuned properties verified by read-back")

        # CreatePhysicsMeshes is in the rebuild list (Cesium3DTileset.cpp:2312);
        # the rest are live per Tick. One refresh covers both cases.
        primary_label = primary.get_actor_label()
        for ts in tilesets:
            try:
                ts.refresh_tileset()
            except Exception as e:  # noqa: BLE001
                log(f"  refresh_tileset failed on {ts.get_actor_label()}: {e}")
        log(f"refresh_tileset() issued (primary={primary_label}); re-streaming")

    def on_tick(dt):
        if state["done"]:
            return
        state["t"] += float(dt)
        prog = get_progress(primary)

        if state["phase"] == "baseline":
            ready = (prog >= 99.0 and state["t"] > SETTLE_SECONDS)
            expired = state["t"] >= BASELINE_WAIT_SECONDS
            if state["t"] % 5 < dt:
                log(f"baseline streaming... t={state['t']:.1f}s progress={prog:.0f}")
            if ready or expired:
                log(f"baseline phase ended at t={state['t']:.1f}s progress={prog:.0f} "
                    f"({'settled' if ready else 'budget expired'})")
                state["baseline"] = measure(world, "BEFORE")
                apply_tuning()
                state["phase"] = "tuned"
                state["t"] = 0.0
            return

        # phase == "tuned"
        ready = (prog >= 99.0 and state["t"] > SETTLE_SECONDS)
        expired = state["t"] >= TUNED_WAIT_SECONDS
        if state["t"] % 5 < dt:
            log(f"tuned streaming... t={state['t']:.1f}s progress={prog:.0f}")
        if not (ready or expired):
            return

        log(f"tuned phase ended at t={state['t']:.1f}s progress={prog:.0f} "
            f"({'settled' if ready else 'budget expired'})")
        after = measure(world, "AFTER")

        log("--- collision-accuracy check (baseline LOD vs tuned LOD) ---")
        report_delta("Husky1 (0,0)  ", state["baseline"][0], after[0])
        report_delta("Drone1 (300,0)", state["baseline"][1], after[1])

        if SAVE_LEVEL:
            try:
                unreal.EditorLoadingAndSavingUtils.save_current_level()
                log("level saved with tuned tileset settings")
            except Exception as e:  # noqa: BLE001
                log(f"level_save_failed: {e}")
        else:
            log("SAVE_LEVEL is False -- settings applied in memory only, NOT persisted")

        log("REMINDER: MaxCacheItems / RequestsPerCachePrune are NOT tileset "
            "properties. They live in Blocks/Config/DefaultEngine.ini under "
            "[/Script/CesiumRuntime.CesiumRuntimeSettings], are currently capped "
            "at 1500, and need an editor restart. Raising MaxCacheItems is the "
            "main lever for making REPEAT runs fast.")
        stop()

    state["handle"] = unreal.register_slate_post_tick_callback(on_tick)
    log(f"tick callback registered; baseline budget {BASELINE_WAIT_SECONDS:.0f}s, "
        f"tuned budget {TUNED_WAIT_SECONDS:.0f}s")
