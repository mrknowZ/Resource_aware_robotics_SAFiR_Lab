import json
import os

import unreal


WORLD = unreal.EditorLevelLibrary.get_editor_world()
print(f"=== PLAYERSTART SETUP: {WORLD.get_name()} ===")

# Use environment variables so you can position the spawn without editing the file.
SPAWN_X = float(os.getenv("HERCULES_SPAWN_X", "0.0"))
SPAWN_Y = float(os.getenv("HERCULES_SPAWN_Y", "0.0"))
SPAWN_Z = float(os.getenv("HERCULES_SPAWN_Z", "5635.0"))
TARGET_HEIGHT_ABOVE_GROUND_M = float(os.getenv("HERCULES_SPAWN_OFFSET_M", "2.0"))


def trace_ground_z(x_cm, y_cm):
    hit = unreal.SystemLibrary.line_trace_single(
        WORLD,
        unreal.Vector(x_cm, y_cm, 1_000_000.0),
        unreal.Vector(x_cm, y_cm, -1_000_000.0),
        unreal.TraceTypeQuery.TRACE_TYPE_QUERY1,
        True,
        [],
        unreal.DrawDebugTrace.NONE,
        True,
    )
    if hit is not None and bool(hit.to_tuple()[0]):
        return float(hit.to_tuple()[4].z)
    return None


# Clear stale PlayerStarts first so there is only one canonical spawn.
existing = unreal.GameplayStatics.get_all_actors_of_class(WORLD, unreal.PlayerStart)
for actor in existing:
    unreal.EditorLevelLibrary.destroy_actor(actor)
print(f"Removed {len(existing)} existing PlayerStart actors.")

# Optional: if no Z was supplied, compute it from terrain height at the chosen XY.
if os.getenv("HERCULES_SPAWN_Z") is None:
    ground_z = trace_ground_z(SPAWN_X, SPAWN_Y)
    if ground_z is not None:
        SPAWN_Z = ground_z + (TARGET_HEIGHT_ABOVE_GROUND_M * 100.0)
        print(f"Auto-calculated PlayerStart Z from ground: {SPAWN_Z:.2f} cm")
    else:
        print("Warning: no ground hit found under spawn point; using default Z.")

spawn_loc = unreal.Vector(SPAWN_X, SPAWN_Y, SPAWN_Z)
spawn_rot = unreal.Rotator(0.0, 0.0, 0.0)
new_ps = unreal.EditorLevelLibrary.spawn_actor_from_class(unreal.PlayerStart, spawn_loc, spawn_rot)
if new_ps:
    print(f"Created PlayerStart at X={SPAWN_X}, Y={SPAWN_Y}, Z={SPAWN_Z}")
else:
    print("Failed to create PlayerStart.")
    unreal.SystemLibrary.quit_editor()
    raise SystemExit(1)

# Save the current map so the spawn location persists.
unreal.EditorLoadingAndSavingUtils.save_current_level()
print("Saved current level.")

# Also mirror the spawn offset to the active AirSim settings to keep the vehicle spawn consistent.
settings_path = "/home/holetown/Documents/AirSim/settings.json"
if os.path.exists(settings_path):
    with open(settings_path, "r", encoding="utf-8") as f:
        cfg = json.load(f)
    cfg["Vehicles"]["Husky1"]["X"] = SPAWN_X / 100.0
    cfg["Vehicles"]["Husky1"]["Y"] = SPAWN_Y / 100.0
    cfg["Vehicles"]["Drone1"]["X"] = (SPAWN_X + 3.0) / 100.0
    cfg["Vehicles"]["Drone1"]["Y"] = SPAWN_Y / 100.0
    with open(settings_path, "w", encoding="utf-8") as f:
        json.dump(cfg, f, indent=2)
        f.write("\n")
    print(f"Updated AirSim settings at {settings_path}")

# Only close the editor after the user is ready to start the play session.
print("PlayerStart ready. Press Play in the editor to start the sim.")
