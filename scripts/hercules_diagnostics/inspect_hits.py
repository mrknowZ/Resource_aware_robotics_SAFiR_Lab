import unreal

world = unreal.EditorLevelLibrary.get_editor_world()
print("="*70)
print(f"MAP: {world.get_name()}")

pss = unreal.GameplayStatics.get_all_actors_of_class(world, unreal.PlayerStart)
for i, ps in enumerate(pss):
    loc = ps.get_actor_location()
    rot = ps.get_actor_rotation()
    print(f"PlayerStart [{i}] Name={ps.get_name()} Loc=({loc.x:.2f}, {loc.y:.2f}, {loc.z:.2f}) Rot=({rot.pitch:.2f}, {rot.yaw:.2f}, {rot.roll:.2f})")

# Also check all Cesium actors
cesium_actors = unreal.GameplayStatics.get_all_actors_of_class(world, unreal.Actor)
for a in cesium_actors:
    if "cesium" in a.get_name().lower() or "3d" in a.get_name().lower():
        print(f"Actor: {a.get_name()} Class={a.get_class().get_name()} Loc={a.get_actor_location()}")

# Multi-line trace at PlayerStart
if pss:
    ps = pss[0]
    loc = ps.get_actor_location()
    print(f"\n--- Line trace at PlayerStart ({loc.x:.1f}, {loc.y:.1f}) ---")
    
    hits = unreal.SystemLibrary.line_trace_multi(
        world,
        unreal.Vector(loc.x, loc.y, 50000.0),   # +500m
        unreal.Vector(loc.x, loc.y, -50000.0),  # -500m
        unreal.TraceTypeQuery.TRACE_TYPE_QUERY1,
        True, [], unreal.DrawDebugTrace.NONE, True
    )
    print(f"Total hits from +500m to -500m: {len(hits) if hits else 0}")
    if hits:
        for idx, h in enumerate(hits):
            tup = h.to_tuple()
            actor = tup[2]
            actor_name = actor.get_name() if actor else "None"
            comp = tup[3]
            comp_name = comp.get_name() if comp else "None"
            impact = tup[4]
            normal = tup[5]
            print(f"  Hit [{idx}]: Actor={actor_name} Comp={comp_name} ImpactPoint=({impact.x:.2f}, {impact.y:.2f}, {impact.z:.2f}) Normal=({normal.x:.2f}, {normal.y:.2f}, {normal.z:.2f})")

print("="*70)
unreal.SystemLibrary.quit_editor()
