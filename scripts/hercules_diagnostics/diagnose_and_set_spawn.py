import unreal
import json
import os

world = unreal.EditorLevelLibrary.get_editor_world()
print(f"\n==========================================")
print(f"[STEP 0] MAP INSPECTION: {world.get_name()}")
print(f"==========================================")

def trace(x, y):
    h = unreal.SystemLibrary.line_trace_single(
        world,
        unreal.Vector(x, y, 1000000),
        unreal.Vector(x, y, -1000000),
        unreal.TraceTypeQuery.TRACE_TYPE_QUERY1,
        True, [], unreal.DrawDebugTrace.NONE, True
    )
    if h is not None:
        tup = h.to_tuple()
        if tup[0]:
            return float(tup[4].z)
    return None

state = {'ticks': 0}

def tick(dt):
    state['ticks'] += 1
    if state['ticks'] < 30:
        return

    # STEP 1: Check 3D Earth Tile Location
    zh = trace(0.0, 0.0)
    zd = trace(300.0, 0.0)
    print("\n--- STEP 1: 3D EARTH TILE LOCATION (GROUND SURFACE) ---")
    print(f"  Tile Ground under Husky (0, 0) : {zh:.2f} cm ({zh/100.0:.3f} m)")
    print(f"  Tile Ground under Drone (300, 0): {zd:.2f} cm ({zd/100.0:.3f} m)")

    # STEP 2: Check Player / PlayerStart Location
    player_starts = unreal.GameplayStatics.get_all_actors_of_class(world, unreal.PlayerStart)
    print(f"\n--- STEP 2: PLAYER / PLAYERSTART LOCATION ---")
    print(f"  Found {len(player_starts)} PlayerStart actor(s)")
    ps_loc = None
    for i, ps in enumerate(player_starts):
        loc = ps.get_actor_location()
        print(f"  PlayerStart[{i}]: X={loc.x:.2f} cm, Y={loc.y:.2f} cm, Z={loc.z:.2f} cm ({loc.z/100.0:.3f} m)")
        if i == 0:
            ps_loc = loc

    # STEP 3: Check Robot Spawn Location with current settings.json
    settings_path = '/home/holetown/Documents/AirSim/settings.json'
    with open(settings_path) as f:
        cfg = json.load(f)

    h_cfg = cfg['Vehicles']['Husky1']
    d_cfg = cfg['Vehicles']['Drone1']
    print(f"\n--- STEP 3: ROBOT SPAWN LOCATION IN CURRENT SETTINGS ---")
    print(f"  Current Husky1 in settings.json: X={h_cfg.get('X')}, Y={h_cfg.get('Y')}, Z={h_cfg.get('Z')}")
    print(f"  Current Drone1 in settings.json: X={d_cfg.get('X')}, Y={d_cfg.get('Y')}, Z={d_cfg.get('Z')}")

    ref_z = ps_loc.z if ps_loc is not None else 0.0
    print(f"  AirSim Reference Origin Z: {ref_z:.2f} cm ({ref_z/100.0:.3f} m)")

    current_husky_spawn_ue_z = ref_z - (float(h_cfg.get('Z', 0.0)) * 100.0)
    current_drone_spawn_ue_z = ref_z - (float(d_cfg.get('Z', 0.0)) * 100.0)
    print(f"  Current Husky spawn Unreal Z: {current_husky_spawn_ue_z:.2f} cm ({current_husky_spawn_ue_z/100.0:.3f} m)")
    print(f"  Current Drone spawn Unreal Z: {current_drone_spawn_ue_z:.2f} cm ({current_drone_spawn_ue_z/100.0:.3f} m)")

    husky_diff = (current_husky_spawn_ue_z - zh) / 100.0
    drone_diff = (current_drone_spawn_ue_z - zd) / 100.0
    print(f"  Current Husky height relative to ground: {husky_diff:+.3f} meters")
    print(f"  Current Drone height relative to ground: {drone_diff:+.3f} meters")

    # STEP 4: Make the robot spawn exactly 2.0 meters above ground
    print(f"\n--- STEP 4: SET SPAWN TO EXACTLY 2.0 METERS ABOVE GROUND ---")
    # Target Unreal Z = Ground Z + 200.0 cm (2.0 meters)
    target_husky_ue_z = zh + 200.0
    target_drone_ue_z = zd + 200.0

    # Since spawn_ue_z = ref_z - (settings_z * 100)
    # => settings_z = (ref_z - target_ue_z) / 100.0
    new_husky_ned_z = (ref_z - target_husky_ue_z) / 100.0
    new_drone_ned_z = (ref_z - target_drone_ue_z) / 100.0

    print(f"  Target Husky Unreal Z : {target_husky_ue_z:.2f} cm ({target_husky_ue_z/100.0:.3f} m)")
    print(f"  Target Drone Unreal Z : {target_drone_ue_z:.2f} cm ({target_drone_ue_z/100.0:.3f} m)")
    print(f"  Calculated AirSim NED Z for Husky1: {new_husky_ned_z:.3f} m")
    print(f"  Calculated AirSim NED Z for Drone1: {new_drone_ned_z:.3f} m")

    h_cfg['Z'] = round(new_husky_ned_z, 3)
    d_cfg['Z'] = round(new_drone_ned_z, 3)
    with open(settings_path, 'w') as f:
        json.dump(cfg, f, indent=2)
    print(f"  Successfully updated {settings_path}!")

    # Verify:
    verif_husky_ue_z = ref_z - (h_cfg['Z'] * 100.0)
    verif_drone_ue_z = ref_z - (d_cfg['Z'] * 100.0)
    print(f"  VERIFICATION:")
    print(f"    Husky spawn above ground: {(verif_husky_ue_z - zh)/100.0:.3f} m (Target: +2.000 m)")
    print(f"    Drone spawn above ground: {(verif_drone_ue_z - zd)/100.0:.3f} m (Target: +2.000 m)")
    print("==========================================\n")

    unreal.unregister_slate_post_tick_callback(state['handle'])
    unreal.SystemLibrary.quit_editor()

state['handle'] = unreal.register_slate_post_tick_callback(tick)
