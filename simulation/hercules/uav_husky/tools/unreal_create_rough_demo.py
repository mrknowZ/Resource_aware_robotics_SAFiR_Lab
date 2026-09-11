"""Create a lightweight HERCULES-only rough-terrain demonstration map.

This is a procedural stand-in for visual validation. It uses only UE5 engine
assets and is not the Rural Australia Fab environment used in the paper.
"""

from __future__ import annotations

import math
import random

import unreal


MAP_PATH = "/JackalJ100/Maps/HerculesHillyTerrainDemoV2"
SEED = 260622756


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def spawn(actor_class, label, location, rotation=None):
    actor = unreal.EditorLevelLibrary.spawn_actor_from_class(
        actor_class, location, rotation or unreal.Rotator()
    )
    require(actor is not None, f"Could not spawn {label}")
    actor.set_actor_label(label)
    return actor


def mesh_actor(asset_path, label, location, scale, rotation=None):
    mesh = unreal.EditorAssetLibrary.load_asset(asset_path)
    require(mesh is not None, f"Missing engine mesh {asset_path}")
    actor = spawn(unreal.StaticMeshActor, label, location, rotation)
    component = actor.get_component_by_class(unreal.StaticMeshComponent)
    require(component is not None, f"{label} has no mesh component")
    require(component.set_static_mesh(mesh), f"Could not set mesh on {label}")
    component.set_editor_property("mobility", unreal.ComponentMobility.STATIC)
    actor.set_actor_scale3d(scale)
    return actor


def create_map():
    require(unreal.EditorLevelLibrary.new_level(MAP_PATH), "Could not create map")
    world = unreal.EditorLevelLibrary.get_editor_world()
    require(world is not None, "Editor world is unavailable")
    game_mode = unreal.load_class(None, "/Script/AirSim.AirSimGameMode")
    require(game_mode is not None, "AirSimGameMode is unavailable")
    world.get_world_settings().set_editor_property("default_game_mode", game_mode)

    # A continuous collision floor. Hills are large solid meshes buried deeply
    # into this floor, so there are no separated or floating terrain plates.
    mesh_actor(
        "/Engine/BasicShapes/Cube", "RoughDemo_Base",
        unreal.Vector(0, 0, -35), unreal.Vector(65, 45, 0.5)
    )

    random.seed(SEED)
    hills = (
        (-2200, -850, -500, 30, 22, 13),
        (1900, 900, -620, 34, 27, 17),
        (2500, -1500, -430, 23, 18, 11),
        (-400, 1900, -360, 28, 15, 9),
        (-3200, 1600, -300, 19, 15, 8),
    )
    for index, (x, y, z, sx, sy, sz) in enumerate(hills):
        mesh_actor(
            "/Engine/BasicShapes/Sphere", f"Hill_{index}",
            unreal.Vector(x, y, z), unreal.Vector(sx, sy, sz),
            unreal.Rotator(pitch=0, yaw=random.uniform(-25, 25), roll=0),
        )

    # Scattered boulders flank the centre corridor without blocking the spawn.
    for index in range(42):
        x = random.uniform(-3100.0, 3100.0)
        y = random.choice((-1.0, 1.0)) * random.uniform(900.0, 1950.0)
        size = random.uniform(0.35, 1.15)
        mesh_actor(
            "/Engine/BasicShapes/Sphere", f"Boulder_{index:02d}",
            unreal.Vector(x, y, random.uniform(30.0, 90.0)),
            unreal.Vector(size * 1.5, size, size * 0.75),
            unreal.Rotator(
                pitch=random.uniform(-25, 25),
                yaw=random.uniform(0, 180),
                roll=random.uniform(-25, 25),
            ),
        )

    spawn(
        unreal.PlayerStart,
        "RoughDemo_PlayerStart",
        unreal.Vector(0, -100, 260.0),
        unreal.Rotator(pitch=-6.0, yaw=15.0, roll=0.0),
    )

    sun = spawn(
        unreal.DirectionalLight, "RoughDemo_Sun", unreal.Vector(0, 0, 1200),
        unreal.Rotator(pitch=-38, yaw=-25, roll=0),
    )
    sun_component = sun.get_component_by_class(unreal.DirectionalLightComponent)
    sun_component.set_editor_property("intensity", 9.0)
    sun_component.set_editor_property("atmosphere_sun_light", True)

    sky = spawn(unreal.SkyLight, "RoughDemo_SkyLight", unreal.Vector(0, 0, 900))
    sky_component = sky.get_component_by_class(unreal.SkyLightComponent)
    sky_component.set_editor_property("mobility", unreal.ComponentMobility.MOVABLE)
    sky_component.set_editor_property("real_time_capture", True)
    sky_component.set_editor_property("intensity", 1.2)
    spawn(unreal.SkyAtmosphere, "RoughDemo_Atmosphere", unreal.Vector())

    require(unreal.EditorLevelLibrary.save_current_level(), "Could not save map")
    unreal.log(f"ROUGH_DEMO_COMPLETE map={MAP_PATH}")


if unreal.EditorAssetLibrary.does_asset_exist(MAP_PATH):
    require(unreal.EditorLevelLibrary.load_level(MAP_PATH), "Could not load map")
    unreal.log(f"ROUGH_DEMO_COMPLETE map={MAP_PATH} existing=true")
else:
    create_map()
