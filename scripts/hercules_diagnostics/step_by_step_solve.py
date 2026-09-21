import unreal
import json

world = unreal.EditorLevelLibrary.get_editor_world()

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

    print("\n" + "="*60)
    print("STEP-BY-STEP DIAGNOSIS & 2M SPAWN ALIGNMENT")
    print("="*60)

    # 1. Player location (PlayerStart placed by user)
    player_starts = unreal.GameplayStatics.get_all_actors_of_class(world, unreal.PlayerStart)
    if not player_starts:
        print("ERROR: No PlayerStart found!")
        unreal.SystemLibrary.quit_editor()
        return

    ps = player_starts[0]
    ps_loc = ps.get_actor_location()
    print("\n>>> STEP 2: PLAYER LOCATION (PlayerStart)")
    print(f"    PlayerStart Actor Location: X={ps_loc.x:.2f} cm ({ps_loc.x/100:.3f} m), "
          f"Y={ps_loc.y:.2f} cm ({ps_loc.y/100:.3f} m), Z={ps_loc.z:.2f} cm ({ps_loc.z/100:.3f} m)")

    # 1. 3D Earth tile location at the player's position
    gz_player = trace(ps_loc.x, ps_loc.y)
    gz_husky = trace(ps_loc.x, ps_loc.y)
    gz_drone = trace(ps_loc.x + 300.0, ps_loc.y) # Drone is offset by X=3m (300cm) in settings.json

    print("\n>>> STEP 1: 3D EARTH TILE LOCATION (GROUND SURFACE)")
    print(f"    Ground Z under PlayerStart ({ps_loc.x:.1f}, {ps_loc.y:.1f}) : {gz_player:.2f} cm ({gz_player/100:.3f} m)")
    print(f"    Ground Z under Drone ({ps_loc.x+300.0:.1f}, {ps_loc.y:.1f})    : {gz_drone:.2f} cm ({gz_drone/100:.3f} m)")
    print(f"    PlayerStart height above 3D tile ground: {(ps_loc.z - gz_player)/100:.3f} meters")

    # 3. See the robot spawn location
    settings_path = '/home/holetown/Documents/AirSim/settings.json'
    with open(settings_path) as f:
        cfg = json.load(f)

    h_cfg = cfg['Vehicles']['Husky1']
    d_cfg = cfg['Vehicles']['Drone1']

    current_h_ned_z = float(h_cfg.get('Z', 0.0))
    current_d_ned_z = float(d_cfg.get('Z', 0.0))

    # AirSim formula: Spawn_UE_Z = PlayerStart_Z - (Settings_NED_Z * 100)
    current_h_ue_z = ps_loc.z - (current_h_ned_z * 100.0)
    current_d_ue_z = ps_loc.z - (current_d_ned_z * 100.0)

    print("\n>>> STEP 3: ROBOT SPAWN LOCATION")
    print(f"    Current Husky settings.json Z = {current_h_ned_z} m")
    print(f"    Current Husky Spawn Unreal Z   = {current_h_ue_z:.2f} cm ({current_h_ue_z/100:.3f} m)")
    print(f"    Husky Current Height Above Ground = {(current_h_ue_z - gz_husky)/100:.3f} meters")

    print(f"    Current Drone settings.json Z = {current_d_ned_z} m")
    print(f"    Current Drone Spawn Unreal Z   = {current_d_ue_z:.2f} cm ({current_d_ue_z/100:.3f} m)")
    print(f"    Drone Current Height Above Ground = {(current_d_ue_z - gz_drone)/100:.3f} meters")

    # 4. Make the robot spawn exactly 2.0 meters above only
    target_height_m = 2.0
    print(f"\n>>> STEP 4: MAKE ROBOT SPAWN EXACTLY {target_height_m} METERS ABOVE GROUND ONLY")
    
    # Target Unreal Z = Ground Z + 200.0 cm
    target_h_ue_z = gz_husky + (target_height_m * 100.0)
    target_d_ue_z = gz_drone + (target_height_m * 100.0)

    # Required settings Z = (PlayerStart_Z - Target_UE_Z) / 100.0
    new_h_ned_z = (ps_loc.z - target_h_ue_z) / 100.0
    new_d_ned_z = (ps_loc.z - target_d_ue_z) / 100.0

    print(f"    Target Husky Unreal Z : {target_h_ue_z:.2f} cm ({target_h_ue_z/100:.3f} m)")
    print(f"    Target Drone Unreal Z : {target_d_ue_z:.2f} cm ({target_d_ue_z/100:.3f} m)")
    print(f"    New Husky settings.json NED Z = {new_h_ned_z:.3f} m")
    print(f"    New Drone settings.json NED Z = {new_d_ned_z:.3f} m")

    h_cfg['Z'] = round(new_h_ned_z, 3)
    d_cfg['Z'] = round(new_d_ned_z, 3)
    with open(settings_path, 'w') as f:
        json.dump(cfg, f, indent=2)

    # Re-verify
    final_h_ue_z = ps_loc.z - (h_cfg['Z'] * 100.0)
    final_d_ue_z = ps_loc.z - (d_cfg['Z'] * 100.0)
    print("\n>>> FINAL VERIFICATION:")
    print(f"    Husky spawn height above ground: {(final_h_ue_z - gz_husky)/100:.3f} m (Target: +{target_height_m:.3f} m)")
    print(f"    Drone spawn height above ground: {(final_d_ue_z - gz_drone)/100:.3f} m (Target: +{target_height_m:.3f} m)")
    print("="*60 + "\n")

    unreal.unregister_slate_post_tick_callback(state['handle'])
    unreal.SystemLibrary.quit_editor()

state['handle'] = unreal.register_slate_post_tick_callback(tick)
