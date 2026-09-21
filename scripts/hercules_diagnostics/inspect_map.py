import unreal

world = unreal.EditorLevelLibrary.get_editor_world()
print(f"=== INSPECT MAP: {world.get_name()} ===")
georefs = unreal.GameplayStatics.get_all_actors_of_class(world, unreal.CesiumGeoreference)
for g in georefs:
    print(f"Georef: {g.get_name()}, origin_height: {g.get_editor_property('origin_height')}, origin_lat: {g.get_editor_property('origin_latitude')}, origin_lon: {g.get_editor_property('origin_longitude')}")
tilesets = unreal.GameplayStatics.get_all_actors_of_class(world, unreal.Cesium3DTileset)
for t in tilesets:
    print(f"Tileset: {t.get_name()}, ion_id: {t.get_editor_property('ion_asset_id')}")

player_starts = unreal.GameplayStatics.get_all_actors_of_class(world, unreal.PlayerStart)
print(f"PlayerStarts: {len(player_starts)}")
for ps in player_starts:
    loc = ps.get_actor_location()
    print(f"  PlayerStart at ({loc.x}, {loc.y}, {loc.z})")

unreal.SystemLibrary.quit_editor()
