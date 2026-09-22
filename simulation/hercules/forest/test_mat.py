"""Test and create procedural forest materials in Unreal Engine."""

import unreal

tools = unreal.AssetToolsHelpers.get_asset_tools()
base_inst = "/Engine/BasicShapes/BasicShapeMaterial_Inst"
target_dir = "/Game/Materials/Forest"

colors = {
    "MI_ForestGrass": unreal.LinearColor(0.06, 0.18, 0.04, 1.0),
    "MI_TreeBark": unreal.LinearColor(0.12, 0.06, 0.03, 1.0),
    "MI_PineNeedles": unreal.LinearColor(0.02, 0.11, 0.02, 1.0),
    "MI_ForestRock": unreal.LinearColor(0.18, 0.18, 0.20, 1.0),
}

for name, color in colors.items():
    dest_path = f"{target_dir}/{name}"
    if not unreal.EditorAssetLibrary.does_asset_exist(dest_path):
        mat = tools.duplicate_asset(name, target_dir, unreal.EditorAssetLibrary.load_asset(base_inst))
    else:
        mat = unreal.EditorAssetLibrary.load_asset(dest_path)
    if mat:
        unreal.MaterialEditingLibrary.set_material_instance_vector_parameter_value(mat, "Color", color)
        unreal.EditorAssetLibrary.save_asset(dest_path)
        unreal.log(f"CREATED_MAT: {dest_path}")

world = unreal.EditorLevelLibrary.get_editor_world()
if world:
    unreal.SystemLibrary.execute_console_command(world, "QUIT_EDITOR")
