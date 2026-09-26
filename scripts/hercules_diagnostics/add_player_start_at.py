"""Unreal Editor Python: put ONE PlayerStart into a map at a given place and save the map.

Why: a map without a PlayerStart spawns the AirSim vehicles at the world origin in standalone (-game) mode. On
RuralAustralia_Example_01 the ground there is ~3.5 m ABOVE the origin, so the Husky spawned inside the terrain and
fell forever (2026-09-26). In Play-In-Editor it spawned at the editor camera instead, which is not reproducible.

Parameters come from environment variables (NED metres are converted to Unreal cm: X = N*100, Y = E*100,
Z = -D*100):
    PS_MAP   map path, e.g. /Game/RuralAustralia/Maps/RuralAustralia_Example_01
    PS_X_CM, PS_Y_CM, PS_Z_CM   location in Unreal cm
    PS_YAW_DEG                  heading (0 = +X = north, 90 = east)
Existing PlayerStarts are removed first; the editor quits afterwards. Run with a full editor (the headless
`-run=pythonscript -nullrhi` commandlet crashed in 5.4 on a Slate assertion, 2026-09-26); Python plugins are
enabled for this run only:
    PS_MAP=... PS_X_CM=... UnrealEditor Blocks.uproject <PS_MAP> -ExecutePythonScript=<this file> \\
        -EnablePlugins=PythonScriptPlugin,EditorScriptingUtilities
Back up the .umap first.
"""
import os

import unreal

map_path = os.environ["PS_MAP"]
loc = unreal.Vector(float(os.environ["PS_X_CM"]), float(os.environ["PS_Y_CM"]), float(os.environ["PS_Z_CM"]))
rot = unreal.Rotator(0.0, 0.0, float(os.environ.get("PS_YAW_DEG", "0")))   # (roll, pitch, yaw)

world = unreal.EditorLoadingAndSavingUtils.load_map(map_path)
print(f"=== ADD PLAYER START: {map_path} (world {world.get_name()}) ===")
old = unreal.GameplayStatics.get_all_actors_of_class(world, unreal.PlayerStart)
for p in old:
    unreal.EditorLevelLibrary.destroy_actor(p)
print(f"removed {len(old)} existing PlayerStart(s)")
ps = unreal.EditorLevelLibrary.spawn_actor_from_class(unreal.PlayerStart, loc, rot)
if not ps:
    raise SystemExit("FAILED to spawn PlayerStart")
print(f"spawned PlayerStart at {ps.get_actor_location()} yaw {ps.get_actor_rotation().yaw:.1f}")
ok = unreal.EditorLoadingAndSavingUtils.save_map(world, map_path)
print(f"saved {map_path}: {ok}")
unreal.SystemLibrary.quit_editor()
