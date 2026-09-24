"""Temporarily return /Game/CityMapCalibrated to a Cesium-only level.

Run headless:
    UnrealEditor Blocks.uproject -run=pythonscript \
        -script="<repo>/simulation/hercules/validation_env/cesium_only_level.py"

The imported validation landscape sits ~33 m below the Cesium ground. With
PlayerStart moved onto it, the robot drove under the Cesium earth, and the
tileset overhead most likely shaded the landscape. For Cesium testing the
landscape is removed and PlayerStart is put back at its original XY, raised
PLAYERSTART_RAISE_CM above its original height.

Reversible: the landscape version of the level is kept as a file copy
(CityMapCalibrated_with_landscape.umap in the session scratchpad); copying it
back over Content/CityMapCalibrated.umap restores it.
"""
import unreal

LEVEL = "/Game/CityMapCalibrated"
PLAYERSTART_ORIGINAL_CM = (4869.4, -33128.0, 3389.9)   # as found before any edit
PLAYERSTART_RAISE_CM = 300.0


def log(msg):
    unreal.log(f"[cesium_only] {msg}")


def main():
    if not unreal.EditorLevelLibrary.load_level(LEVEL):
        raise RuntimeError(f"could not load {LEVEL}")

    actors = unreal.EditorLevelLibrary.get_all_level_actors()
    landscapes = [a for a in actors
                  if isinstance(a, (unreal.Landscape, unreal.LandscapeStreamingProxy))]
    starts = [a for a in actors if isinstance(a, unreal.PlayerStart)]
    tilesets = [a for a in actors if "Cesium3DTileset" in a.get_class().get_name()]
    log(f"found {len(landscapes)} landscape actor(s), {len(starts)} player start(s), "
        f"{len(tilesets)} Cesium tileset(s)")

    for ls in landscapes:
        name = ls.get_name()
        unreal.EditorLevelLibrary.destroy_actor(ls)
        log(f"removed {name}")

    x, y, z = PLAYERSTART_ORIGINAL_CM
    target = unreal.Vector(x, y, z + PLAYERSTART_RAISE_CM)
    for ps in starts:
        was = ps.get_actor_location()
        ps.set_actor_location(target, False, True)
        log(f"{ps.get_name()}: ({was.x:.1f}, {was.y:.1f}, {was.z:.1f}) -> "
            f"({target.x:.1f}, {target.y:.1f}, {target.z:.1f}) cm")

    left = [a for a in unreal.EditorLevelLibrary.get_all_level_actors()
            if isinstance(a, (unreal.Landscape, unreal.LandscapeStreamingProxy))]
    log(f"landscape actors remaining: {len(left)}")

    unreal.EditorLevelLibrary.save_current_level()
    log("LEVEL SAVED")


main()
