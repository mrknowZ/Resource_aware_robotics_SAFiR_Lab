"""Create a minimal, local HERCULES-only stage for stationary J100 checks.

The map uses only Unreal Engine basic shapes and lights. It does not depend on
Cesium, external terrain, or the user's unfinished CityMap assets.
"""

from __future__ import annotations

import json
from pathlib import Path
import traceback

import unreal


ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "generated" / "unreal_validation_map_report.json"
MAP_PATH = "/JackalJ100/Maps/J100ValidationMap"
EXPECTED_LABELS = {
    "J100_Floor",
    "J100_Forward_Marker",
    "J100_Left_Marker",
    "J100_Right_Marker",
    "J100_PlayerStart",
    "J100_DirectionalLight",
    "J100_SkyLight",
    "J100_SkyAtmosphere",
}


def require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def spawn(actor_class, label: str, location, rotation=None):
    actor = unreal.EditorLevelLibrary.spawn_actor_from_class(
        actor_class,
        location,
        rotation or unreal.Rotator(),
    )
    require(actor is not None, f"Could not spawn {label}")
    actor.set_actor_label(label)
    return actor


def spawn_cube(label: str, location, scale):
    cube = unreal.EditorAssetLibrary.load_asset("/Engine/BasicShapes/Cube")
    require(cube is not None, "Unreal basic cube asset is missing")
    actor = spawn(unreal.StaticMeshActor, label, location)
    component = actor.get_component_by_class(unreal.StaticMeshComponent)
    require(component is not None, f"{label} has no StaticMeshComponent")
    require(component.set_static_mesh(cube), f"Could not assign cube to {label}")
    actor.set_actor_scale3d(scale)
    component.set_editor_property("mobility", unreal.ComponentMobility.STATIC)
    return actor


def create_map() -> None:
    require(
        unreal.EditorLevelLibrary.new_level(MAP_PATH),
        f"Could not create {MAP_PATH}",
    )

    world = unreal.EditorLevelLibrary.get_editor_world()
    require(world is not None, "Editor world is unavailable")
    world_settings = world.get_world_settings()
    game_mode = unreal.load_class(None, "/Script/AirSim.AirSimGameMode")
    require(game_mode is not None, "AirSimGameMode class is unavailable")
    world_settings.set_editor_property("default_game_mode", game_mode)

    # A 40 m square collision floor whose top surface is at Unreal Z=0.
    spawn_cube(
        "J100_Floor",
        unreal.Vector(x=0.0, y=0.0, z=-10.0),
        unreal.Vector(x=40.0, y=40.0, z=0.2),
    )

    # Simple asymmetrical landmarks make orientation and movement visually
    # obvious without importing any external environment assets.
    spawn_cube(
        "J100_Forward_Marker",
        unreal.Vector(x=600.0, y=0.0, z=100.0),
        unreal.Vector(x=0.5, y=2.0, z=2.0),
    )
    spawn_cube(
        "J100_Left_Marker",
        unreal.Vector(x=250.0, y=-500.0, z=50.0),
        unreal.Vector(x=1.0, y=1.0, z=1.0),
    )
    spawn_cube(
        "J100_Right_Marker",
        unreal.Vector(x=-250.0, y=500.0, z=75.0),
        unreal.Vector(x=1.5, y=1.5, z=1.5),
    )

    spawn(
        unreal.PlayerStart,
        "J100_PlayerStart",
        unreal.Vector(x=0.0, y=0.0, z=30.0),
    )

    directional = spawn(
        unreal.DirectionalLight,
        "J100_DirectionalLight",
        unreal.Vector(x=0.0, y=0.0, z=500.0),
        unreal.Rotator(pitch=-45.0, yaw=-30.0, roll=0.0),
    )
    directional_component = directional.get_component_by_class(
        unreal.DirectionalLightComponent
    )
    directional_component.set_editor_property("intensity", 8.0)
    directional_component.set_editor_property("atmosphere_sun_light", True)

    sky = spawn(
        unreal.SkyLight,
        "J100_SkyLight",
        unreal.Vector(x=0.0, y=0.0, z=500.0),
    )
    sky_component = sky.get_component_by_class(unreal.SkyLightComponent)
    sky_component.set_editor_property("mobility", unreal.ComponentMobility.MOVABLE)
    sky_component.set_editor_property("real_time_capture", True)
    sky_component.set_editor_property("intensity", 1.0)

    spawn(
        unreal.SkyAtmosphere,
        "J100_SkyAtmosphere",
        unreal.Vector(),
    )

    require(
        unreal.EditorLevelLibrary.save_current_level(),
        f"Could not save {MAP_PATH}",
    )


def tune_existing_map() -> None:
    actors = {
        actor.get_actor_label(): actor
        for actor in unreal.EditorLevelLibrary.get_all_level_actors()
    }
    missing = sorted(EXPECTED_LABELS.difference(actors))
    require(not missing, f"Validation map is missing actors: {missing}")

    directional = actors["J100_DirectionalLight"].get_component_by_class(
        unreal.DirectionalLightComponent
    )
    require(directional is not None, "Directional light component is missing")
    directional.set_editor_property("intensity", 8.0)
    directional.set_editor_property("atmosphere_sun_light", True)

    sky = actors["J100_SkyLight"].get_component_by_class(unreal.SkyLightComponent)
    require(sky is not None, "Sky light component is missing")
    sky.set_editor_property("mobility", unreal.ComponentMobility.MOVABLE)
    sky.set_editor_property("real_time_capture", True)
    sky.set_editor_property("intensity", 1.0)
    require(unreal.EditorLevelLibrary.save_current_level(), "Could not save map tuning")


def collect_report(created: bool) -> dict:
    actors = unreal.EditorLevelLibrary.get_all_level_actors()
    labels = sorted(actor.get_actor_label() for actor in actors)
    missing = sorted(EXPECTED_LABELS.difference(labels))
    require(not missing, f"Validation map is missing actors: {missing}")
    require(
        unreal.EditorAssetLibrary.does_asset_exist(MAP_PATH),
        f"Map asset is missing after save: {MAP_PATH}",
    )
    report = {
        "status": "validation_map_ready",
        "created": created,
        "map": MAP_PATH,
        "expected_actor_labels": sorted(EXPECTED_LABELS),
        "external_assets": False,
        "gazebo_dependencies": False,
        "intended_use": "stationary_visual_and_passive_sensor_validation_only",
    }
    REPORT.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    return report


def main() -> None:
    exists = unreal.EditorAssetLibrary.does_asset_exist(MAP_PATH)
    if exists:
        require(
            unreal.EditorLevelLibrary.load_level(MAP_PATH),
            f"Could not load existing {MAP_PATH}",
        )
    else:
        create_map()
    tune_existing_map()
    report = collect_report(created=not exists)
    unreal.log(f"JACKAL_MAP report={REPORT}")
    unreal.log(f"JACKAL_MAP status={report['status']}")
    unreal.log("JACKAL_MAP_COMPLETE")


try:
    main()
except Exception as error:
    failure = {
        "status": "failed",
        "error": f"{type(error).__name__}: {error}",
        "traceback": traceback.format_exc(),
    }
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps(failure, indent=2, sort_keys=True) + "\n")
    unreal.log_error(f"JACKAL_MAP_FAILED {failure['error']}")
    unreal.log_error(failure["traceback"])
    raise
