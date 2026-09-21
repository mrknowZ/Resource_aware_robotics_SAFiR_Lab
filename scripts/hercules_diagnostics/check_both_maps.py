import unreal

for map_name in ["/Game/CityMap", "/Game/CityMapCalibrated"]:
    unreal.EditorLoadingAndSavingUtils.load_map(map_name)
    world = unreal.EditorLevelLibrary.get_editor_world()
    print(f"\n==========================================")
    print(f"MAP: {map_name} (world: {world.get_name()})")
    print(f"==========================================")
    pss = unreal.GameplayStatics.get_all_actors_of_class(world, unreal.PlayerStart)
    print(f"Found {len(pss)} PlayerStart(s)")
    for i, ps in enumerate(pss):
        loc = ps.get_actor_location()
        print(f"  PlayerStart[{i}]: X={loc.x:.2f}, Y={loc.y:.2f}, Z={loc.z:.2f}")
        h = unreal.SystemLibrary.line_trace_single(world, unreal.Vector(loc.x, loc.y, 1000000), unreal.Vector(loc.x, loc.y, -1000000), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [], unreal.DrawDebugTrace.NONE, True)
        if h and h.to_tuple()[0]:
            gz = float(h.to_tuple()[4].z)
            print(f"  Ground under PlayerStart: {gz:.2f} cm ({gz/100:.3f} m)")
            print(f"  Distance above ground: {(loc.z - gz)/100:.3f} m")
        else:
            print("  Ground hit: None")

    # Also trace at (0, 0)
    h0 = unreal.SystemLibrary.line_trace_single(world, unreal.Vector(0, 0, 1000000), unreal.Vector(0, 0, -1000000), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [], unreal.DrawDebugTrace.NONE, True)
    if h0 and h0.to_tuple()[0]:
        gz0 = float(h0.to_tuple()[4].z)
        print(f"  Ground at (0, 0): {gz0:.2f} cm ({gz0/100:.3f} m)")

unreal.SystemLibrary.quit_editor()
