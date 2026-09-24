"""Phase 0 of docs/plans/CESIUM_10RUN_TEST_PLAN.md: keep only the original tileset.

Run headless:
    UnrealEditor Blocks.uproject -run=pythonscript \
        -script="<repo>/simulation/hercules/validation_env/keep_one_tileset.py"

Earlier valid Cesium captures ran with one tileset, Cesium3DTileset_0. On
2026-09-24 the level had three (_0, _1, _3), UE ran at 660% CPU, and the logged
Husky position lagged the real vehicle by up to 12 m. Removing the two added
tilesets is the cheapest test of whether they cause it.

Every removed tileset's source is logged first, so it can be re-added from
Cesium ion; the level file is also backed up before this runs.
"""
import unreal

LEVEL = "/Game/CityMapCalibrated"
KEEP = "Cesium3DTileset_0"
PROPS = ("ion_asset_id", "url", "tileset_source", "ion_access_token")


def log(msg):
    unreal.log(f"[keep_one_tileset] {msg}")


def describe(a):
    out = []
    for p in PROPS:
        try:
            v = a.get_editor_property(p)
            if p == "ion_access_token" and v:
                v = "<set>"
            out.append(f"{p}={v}")
        except Exception:
            pass
    try:
        out.append(f"hidden_in_game={a.get_editor_property('hidden')}")
    except Exception:
        pass
    return ", ".join(out)


def main():
    if not unreal.EditorLevelLibrary.load_level(LEVEL):
        raise RuntimeError(f"could not load {LEVEL}")

    tilesets = [a for a in unreal.EditorLevelLibrary.get_all_level_actors()
                if a.get_class().get_name() == "Cesium3DTileset"]
    log(f"{len(tilesets)} tileset(s) in the level")
    for t in tilesets:
        log(f"  {t.get_name()} label='{t.get_actor_label()}'  {describe(t)}")

    if KEEP not in [t.get_name() for t in tilesets]:
        log(f"ABORT: {KEEP} not present -- nothing removed, level NOT saved")
        return

    for t in tilesets:
        if t.get_name() != KEEP:
            name, label = t.get_name(), t.get_actor_label()
            unreal.EditorLevelLibrary.destroy_actor(t)
            log(f"removed {name} ('{label}')")

    left = [a.get_name() for a in unreal.EditorLevelLibrary.get_all_level_actors()
            if a.get_class().get_name() == "Cesium3DTileset"]
    log(f"tilesets remaining: {left}")
    unreal.EditorLevelLibrary.save_current_level()
    log("LEVEL SAVED")


main()
