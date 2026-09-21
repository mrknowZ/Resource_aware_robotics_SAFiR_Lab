import unreal

world = unreal.EditorLevelLibrary.get_editor_world()
print(f"=== ADD PLAYER START TO: {world.get_name()} ===")

# Remove any existing PlayerStarts to ensure clean placement
existing = unreal.GameplayStatics.get_all_actors_of_class(world, unreal.PlayerStart)
for p in existing:
    unreal.EditorLevelLibrary.destroy_actor(p)
print(f"Removed {len(existing)} old PlayerStarts.")

# In CityMapCalibrated, ground at (0,0) is at Z = 5613.5 cm (56.14m).
# A PlayerStart at Z = 5635 cm places the spawn origin 21 cm above ground,
# which allows vehicles with Z=0.0 in settings.json to spawn flush on the terrain.
spawn_loc = unreal.Vector(0.0, 0.0, 5635.0)
spawn_rot = unreal.Rotator(0.0, 0.0, 0.0)

new_ps = unreal.EditorLevelLibrary.spawn_actor_from_class(unreal.PlayerStart, spawn_loc, spawn_rot)
if new_ps:
    print(f"Successfully spawned PlayerStart at {spawn_loc}")
else:
    print("FAILED to spawn PlayerStart!")

unreal.EditorLoadingAndSavingUtils.save_map(world, "/Game/CityMapCalibrated")
print("Saved map: /Game/CityMapCalibrated")
unreal.SystemLibrary.quit_editor()
