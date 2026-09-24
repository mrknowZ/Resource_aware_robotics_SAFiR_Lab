"""Prepare /Game/CityMapCalibrated so the landscape can carry a visual signal.

Run headless:
    UnrealEditor Blocks.uproject -run=pythonscript \
        -script="<repo>/simulation/hercules/validation_env/prepare_landscape_level.py"

WHY THIS EXISTS
---------------
Two defects block the simulation experiment, and both live in the level rather
than in any code we own.

1. The landscape renders with the default `WorldGridMaterial` checker. Measured
   against the Cesium control with the same Laplacian method, the nadir frame
   has 95x more high-frequency content but only **2x variation across the whole
   frame** (Cesium varies 2555x within one frame). A uniform checker is texture
   that carries no information: every patch looks the same however rough the
   ground under it is. A plain diffuse material removes it, leaving shading
   from the relief geometry as the only image variation -- which is exactly
   what the label responds to (Mz tracks |d2z/dy2| at rho = +0.856).

2. `PlayerStart` sits at UE (4869, -33128, 3390) cm, which is 315 m horizontally
   and 33 m above the landscape, over the Cesium tileset -- and that tileset has
   no collision, so the robot falls through the world until the simulator
   segfaults. Moving PlayerStart onto the landscape fixes it permanently
   instead of requiring a teleport every session.

WHAT IT DOES NOT DO
-------------------
It does not paint the four surface types. Mz does not track surface type here
(17/3426 band alignments recover the ground-truth ordering, at or below the
4.2% chance rate) -- it tracks relief curvature. Painting zone albedo would add
a visual feature uncorrelated with the label, i.e. a distractor. Shading from
relief is the honest signal, so shading is what this leaves in place.
"""
import unreal

LEVEL = "/Game/CityMapCalibrated"
MAT_PKG = "/Game/ValidationEnv"
MAT_NAME = "M_ValidationTerrain"
MAT_PATH = f"{MAT_PKG}/{MAT_NAME}"

# Landscape actor location and extent, measured over RPC and confirmed in the
# editor audit: location (-2520, -2520, 100) cm, 50.4 m across, so it is centred
# on the UE origin and its surface sits ~124 cm up at the middle.
PLAYERSTART_UE = unreal.Vector(0.0, 0.0, 250.0)


def log(msg):
    unreal.log(f"[prepare_landscape] {msg}")


def build_material():
    """A plain diffuse terrain material: no checker, no albedo pattern.

    Relief shading is then the only thing that varies across the nadir frame.
    """
    existing = unreal.EditorAssetLibrary.load_asset(MAT_PATH)
    if existing:
        log(f"material already exists at {MAT_PATH}")
        return existing

    if not unreal.EditorAssetLibrary.does_directory_exist(MAT_PKG):
        unreal.EditorAssetLibrary.make_directory(MAT_PKG)

    tools = unreal.AssetToolsHelpers.get_asset_tools()
    mat = tools.create_asset(MAT_NAME, MAT_PKG, unreal.Material,
                             unreal.MaterialFactoryNew())
    if mat is None:
        raise RuntimeError("create_asset returned None for the terrain material")

    mel = unreal.MaterialEditingLibrary

    base = mel.create_material_expression(mat, unreal.MaterialExpressionConstant3Vector, -380, 0)
    base.set_editor_property("constant", unreal.LinearColor(0.42, 0.40, 0.36, 1.0))
    mel.connect_material_property(base, "", unreal.MaterialProperty.MP_BASE_COLOR)

    rough = mel.create_material_expression(mat, unreal.MaterialExpressionConstant, -380, 160)
    rough.set_editor_property("r", 0.92)
    mel.connect_material_property(rough, "", unreal.MaterialProperty.MP_ROUGHNESS)

    spec = mel.create_material_expression(mat, unreal.MaterialExpressionConstant, -380, 260)
    spec.set_editor_property("r", 0.06)
    mel.connect_material_property(spec, "", unreal.MaterialProperty.MP_SPECULAR)

    mel.recompile_material(mat)
    unreal.EditorAssetLibrary.save_asset(MAT_PATH)
    log(f"created {MAT_PATH}: diffuse 0.42/0.40/0.36, roughness 0.92, specular 0.06")
    return mat


def main():
    log(f"loading {LEVEL}")
    if not unreal.EditorLevelLibrary.load_level(LEVEL):
        raise RuntimeError(f"could not load {LEVEL}")

    mat = build_material()

    actors = unreal.EditorLevelLibrary.get_all_level_actors()
    landscapes = [a for a in actors if isinstance(a, unreal.Landscape)]
    starts = [a for a in actors if isinstance(a, unreal.PlayerStart)]
    log(f"found {len(landscapes)} landscape(s), {len(starts)} player start(s)")

    if not landscapes:
        raise RuntimeError("no Landscape actor in the level")

    for ls in landscapes:
        loc = ls.get_actor_location()
        before = ls.get_editor_property("landscape_material")
        ls.set_editor_property("landscape_material", mat)
        log(f"{ls.get_name()} at ({loc.x:.1f}, {loc.y:.1f}, {loc.z:.1f}) cm: "
            f"material {before} -> {MAT_NAME}")

    if starts:
        for ps in starts:
            was = ps.get_actor_location()
            ps.set_actor_location(PLAYERSTART_UE, False, True)
            now = ps.get_actor_location()
            log(f"{ps.get_name()}: ({was.x:.1f}, {was.y:.1f}, {was.z:.1f}) -> "
                f"({now.x:.1f}, {now.y:.1f}, {now.z:.1f}) cm")
    else:
        spawned = unreal.EditorLevelLibrary.spawn_actor_from_class(
            unreal.PlayerStart, PLAYERSTART_UE, unreal.Rotator(0, 0, 0))
        log(f"no PlayerStart existed; spawned {spawned.get_name()} at "
            f"({PLAYERSTART_UE.x}, {PLAYERSTART_UE.y}, {PLAYERSTART_UE.z}) cm")

    unreal.EditorLevelLibrary.save_current_level()
    log("LEVEL SAVED")
    log("prepare_landscape: DONE")


main()
