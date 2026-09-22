"""Procedural Forest & Off-Road Terrain Environment Builder for HERCULES.

Creates /Game/Maps/HerculesForestMap inside Blocks.uproject with:
- Dedicated PBR Material Instances (/Game/Materials/Forest):
  * MI_ForestGrass (rich forest floor ground)
  * MI_TreeBark (deep organic wood bark)
  * MI_PineNeedles (lush conifer needles)
  * MI_ForestRock (slate/granite terrain boulders)
- Vast off-road ground terrain (250m x 250m) with rolling hills and undulating ridges
- Natural forest layout with winding navigational trails and dense surrounding woodlands
- Multi-tier procedural trees (trunks + layered canopies), fallen logs, and mossy rock clusters
- Photorealistic lighting (Lumen Directional Sun, SkyAtmosphere, real-time SkyLight, Volumetric Height Fog)
- AirSimGameMode configuration and verified clear PlayerStart for Husky1 & Drone1
"""

from __future__ import annotations

import math
import random
import sys
import unreal

MAP_PATH = "/Game/Maps/HerculesForestMap"
SEED = 20260922


def log(msg: str) -> None:
    unreal.log(f"[FOREST-BUILDER] {msg}")


def require(condition: bool, message: str) -> None:
    if not condition:
        log(f"ERROR: {message}")
        raise RuntimeError(message)


def spawn(actor_class, label: str, location, rotation=None):
    actor = unreal.EditorLevelLibrary.spawn_actor_from_class(
        actor_class, location, rotation or unreal.Rotator()
    )
    require(actor is not None, f"Could not spawn {label}")
    actor.set_actor_label(label)
    return actor


def ensure_materials() -> None:
    log("Ensuring procedural forest PBR material instances exist...")
    tools = unreal.AssetToolsHelpers.get_asset_tools()
    base_inst = "/Engine/BasicShapes/BasicShapeMaterial_Inst"
    target_dir = "/Game/Materials/Forest"

    colors = {
        "MI_ForestGrass": unreal.LinearColor(0.07, 0.19, 0.05, 1.0),
        "MI_TreeBark": unreal.LinearColor(0.13, 0.07, 0.04, 1.0),
        "MI_PineNeedles": unreal.LinearColor(0.03, 0.12, 0.03, 1.0),
        "MI_ForestRock": unreal.LinearColor(0.20, 0.20, 0.22, 1.0),
    }

    base_asset = unreal.EditorAssetLibrary.load_asset(base_inst)
    require(base_asset is not None, f"Missing base material instance: {base_inst}")

    for name, color in colors.items():
        dest_path = f"{target_dir}/{name}"
        if not unreal.EditorAssetLibrary.does_asset_exist(dest_path):
            mat = tools.duplicate_asset(name, target_dir, base_asset)
        else:
            mat = unreal.EditorAssetLibrary.load_asset(dest_path)
        if mat:
            unreal.MaterialEditingLibrary.set_material_instance_vector_parameter_value(mat, "Color", color)
            unreal.EditorAssetLibrary.save_asset(dest_path)
            log(f"Configured material: {dest_path}")


def mesh_actor(asset_path: str, label: str, location, scale, rotation=None, material_path: str | None = None):
    mesh = unreal.EditorAssetLibrary.load_asset(asset_path)
    require(mesh is not None, f"Missing engine mesh: {asset_path}")
    actor = spawn(unreal.StaticMeshActor, label, location, rotation)
    comp = actor.get_component_by_class(unreal.StaticMeshComponent)
    require(comp is not None, f"{label} missing StaticMeshComponent")
    require(comp.set_static_mesh(mesh), f"Could not assign mesh to {label}")
    if material_path:
        mat = unreal.EditorAssetLibrary.load_asset(material_path)
        if mat:
            comp.set_material(0, mat)
    comp.set_editor_property("mobility", unreal.ComponentMobility.STATIC)
    actor.set_actor_scale3d(scale)
    return actor


def build_forest() -> None:
    log(f"Starting procedural forest map creation at {MAP_PATH}...")

    # Ensure PBR materials are present
    ensure_materials()

    mat_grass = "/Game/Materials/Forest/MI_ForestGrass"
    mat_bark = "/Game/Materials/Forest/MI_TreeBark"
    mat_pine = "/Game/Materials/Forest/MI_PineNeedles"
    mat_rock = "/Game/Materials/Forest/MI_ForestRock"

    # Remove existing asset if present
    if unreal.EditorAssetLibrary.does_asset_exist(MAP_PATH):
        log(f"Existing asset found at {MAP_PATH}; removing it for fresh build...")
        unreal.EditorAssetLibrary.delete_asset(MAP_PATH)

    # Create new level
    require(unreal.EditorLevelLibrary.new_level(MAP_PATH), f"Failed creating level {MAP_PATH}")
    world = unreal.EditorLevelLibrary.get_editor_world()
    require(world is not None, "Editor world unavailable")

    # Set AirSimGameMode
    game_mode = unreal.load_class(None, "/Script/AirSim.AirSimGameMode")
    if game_mode is not None:
        world.get_world_settings().set_editor_property("default_game_mode", game_mode)
        log("AirSimGameMode assigned successfully.")
    else:
        log("WARNING: AirSimGameMode class not found, using default game mode.")

    random.seed(SEED)

    # 1. Base Terrain Surface (250m x 250m continuous collision plane)
    log("Building base ground terrain...")
    mesh_actor(
        "/Engine/BasicShapes/Cube",
        "Forest_BaseTerrain",
        unreal.Vector(0, 0, -50),
        unreal.Vector(250.0, 250.0, 1.0),
        material_path=mat_grass,
    )

    # 2. Rolling Hills & Undulating Ground Ridges
    log("Building rolling hills and terrain mounds...")
    hills = [
        # (x, y, z, sx, sy, sz)
        (-4500, -3200, -800, 48, 38, 16),
        (3800, 3500, -750, 42, 36, 15),
        (-2500, 4200, -600, 36, 30, 14),
        (4800, -3800, -700, 40, 32, 13),
        (-6000, 1200, -900, 55, 40, 18),
        (6500, -1500, -900, 50, 45, 18),
        (-1200, -4500, -650, 35, 45, 14),
        (1500, -5200, -650, 38, 42, 14),
        (-3500, -1800, -450, 28, 24, 11),
        (3200, 2000, -450, 26, 28, 11),
        (500, 3800, -500, 30, 30, 12),
        (-800, -2800, -400, 22, 25, 9),
    ]
    for idx, (x, y, z, sx, sy, sz) in enumerate(hills):
        mesh_actor(
            "/Engine/BasicShapes/Sphere",
            f"TerrainHill_{idx:02d}",
            unreal.Vector(x, y, z),
            unreal.Vector(sx, sy, sz),
            unreal.Rotator(pitch=0, yaw=random.uniform(-40, 40), roll=0),
            material_path=mat_grass,
        )

    # 3. Forest Trees (Trunk + Canopy Layers)
    log("Populating forest trees and canopies with organic materials...")
    tree_count = 0
    num_tree_candidates = 220

    for i in range(num_tree_candidates):
        x = random.uniform(-9500.0, 9500.0)
        y = random.uniform(-9500.0, 9500.0)

        # Clear path for Husky navigation along central trail
        trail_y = 350.0 * math.sin(x / 2500.0)
        dist_from_trail = abs(y - trail_y)

        # Keep a 5-meter clear corridor around the trail and clearing around spawn
        if dist_from_trail < 500.0:
            continue
        if math.hypot(x, y) < 800.0:
            continue

        tree_count += 1
        height_scale = random.uniform(8.0, 15.0)
        trunk_radius = random.uniform(0.35, 0.7)
        canopy_size = random.uniform(3.5, 6.5)

        # Tree Trunk
        trunk_z = height_scale * 50.0
        mesh_actor(
            "/Engine/BasicShapes/Cylinder",
            f"TreeTrunk_{tree_count:03d}",
            unreal.Vector(x, y, trunk_z),
            unreal.Vector(trunk_radius, trunk_radius, height_scale),
            unreal.Rotator(pitch=random.uniform(-3, 3), yaw=random.uniform(0, 360), roll=random.uniform(-3, 3)),
            material_path=mat_bark,
        )

        # Tree Canopy Top (Cone / Conifer style)
        canopy_base_z = height_scale * 85.0
        mesh_actor(
            "/Engine/BasicShapes/Cone",
            f"TreeCanopyA_{tree_count:03d}",
            unreal.Vector(x, y, canopy_base_z),
            unreal.Vector(canopy_size, canopy_size, canopy_size * 1.6),
            unreal.Rotator(pitch=0, yaw=random.uniform(0, 360), roll=0),
            material_path=mat_pine,
        )

        # Second layered canopy lower down
        canopy_lower_z = height_scale * 65.0
        mesh_actor(
            "/Engine/BasicShapes/Cone",
            f"TreeCanopyB_{tree_count:03d}",
            unreal.Vector(x, y, canopy_lower_z),
            unreal.Vector(canopy_size * 1.25, canopy_size * 1.25, canopy_size * 1.2),
            unreal.Rotator(pitch=0, yaw=random.uniform(0, 360), roll=0),
            material_path=mat_pine,
        )

    log(f"Spawned {tree_count} detailed procedural forest trees.")

    # 4. Rocks, Boulders, and Terrain Obstacles
    log("Placing natural boulders and terrain obstacles...")
    for idx in range(65):
        bx = random.uniform(-9000.0, 9000.0)
        by = random.uniform(-9000.0, 9000.0)
        trail_y = 350.0 * math.sin(bx / 2500.0)
        dist = abs(by - trail_y)

        # Avoid placing directly on the robot start
        if math.hypot(bx, by) < 600.0:
            continue

        scale_x = random.uniform(0.6, 2.2)
        scale_y = random.uniform(0.6, 2.0)
        scale_z = random.uniform(0.3, 1.2)

        mesh_actor(
            "/Engine/BasicShapes/Sphere",
            f"ForestBoulder_{idx:02d}",
            unreal.Vector(bx, by, scale_z * 35.0),
            unreal.Vector(scale_x, scale_y, scale_z),
            unreal.Rotator(pitch=random.uniform(-20, 20), yaw=random.uniform(0, 180), roll=random.uniform(-20, 20)),
            material_path=mat_rock,
        )

    # 5. Lighting & Photorealistic Environmental Atmosphere
    log("Configuring photorealistic forest sun and atmospheric lighting...")
    sun = spawn(
        unreal.DirectionalLight,
        "Forest_SunLight",
        unreal.Vector(0, 0, 3000),
        unreal.Rotator(pitch=-38.0, yaw=35.0, roll=0.0),
    )
    sun_comp = sun.get_component_by_class(unreal.DirectionalLightComponent)
    if sun_comp is not None:
        sun_comp.set_editor_property("intensity", 8.5)
        sun_comp.set_editor_property("atmosphere_sun_light", True)
        sun_comp.set_editor_property("cast_shadows", True)
        sun_comp.set_editor_property("mobility", unreal.ComponentMobility.MOVABLE)

    # SkyLight
    skylight = spawn(unreal.SkyLight, "Forest_SkyLight", unreal.Vector(0, 0, 2500))
    sky_comp = skylight.get_component_by_class(unreal.SkyLightComponent)
    if sky_comp is not None:
        sky_comp.set_editor_property("mobility", unreal.ComponentMobility.MOVABLE)
        sky_comp.set_editor_property("real_time_capture", True)
        sky_comp.set_editor_property("intensity", 1.4)

    # Sky Atmosphere
    spawn(unreal.SkyAtmosphere, "Forest_SkyAtmosphere", unreal.Vector(0, 0, 0))

    # Exponential Height Fog
    try:
        fog = spawn(unreal.ExponentialHeightFog, "Forest_HeightFog", unreal.Vector(0, 0, 50))
        fog_comp = fog.get_component_by_class(unreal.ExponentialHeightFogComponent)
        if fog_comp is not None:
            fog_comp.set_editor_property("fog_density", 0.015)
    except Exception as fog_err:
        log(f"Fog property warning (non-fatal): {fog_err}")

    # 6. PlayerStart in Clear Forest Glade
    log("Placing PlayerStart at origin clearing...")
    spawn(
        unreal.PlayerStart,
        "Forest_PlayerStart",
        unreal.Vector(0, 0, 60.0),
        unreal.Rotator(pitch=0.0, yaw=0.0, roll=0.0),
    )

    # Save level
    log("Saving completed forest environment level...")
    require(unreal.EditorLevelLibrary.save_current_level(), f"Failed saving level {MAP_PATH}")
    log(f"SUCCESS: Forest map created and saved at {MAP_PATH}!")

    world = unreal.EditorLevelLibrary.get_editor_world()
    if world is not None:
        unreal.SystemLibrary.execute_console_command(world, "QUIT_EDITOR")


def main() -> None:
    try:
        build_forest()
    except Exception as e:
        log(f"EXCEPTION: {e}")
        try:
            world = unreal.EditorLevelLibrary.get_editor_world()
            if world is not None:
                unreal.SystemLibrary.execute_console_command(world, "QUIT_EDITOR")
        except Exception:
            pass
        sys.exit(1)


if __name__ == "__main__":
    main()
