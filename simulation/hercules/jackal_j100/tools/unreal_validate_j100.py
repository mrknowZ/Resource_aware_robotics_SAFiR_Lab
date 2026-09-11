"""Fresh-process static validation for the imported HERCULES J100 assets."""

from __future__ import annotations

import json
from pathlib import Path
import traceback

import unreal


ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "generated" / "unreal_validation_report.json"
MESH_PATH = "/JackalJ100/Vehicle/SK_JackalJ100"
WHEEL_PATH = "/JackalJ100/Vehicle/BP_JackalJ100Wheel"
PAWN_PATH = "/JackalJ100/Vehicle/BP_JackalJ100Pawn"
HUSKY_ANIMATION_PATH = "/AirSim/VehicleAdv/CPHusky/CPHusky_Animation"
EXPECTED_BONES = [
    "CPHusky_Base",
    "CPHusky_Wheel_BL",
    "CPHusky_Wheel_BR",
    "CPHusky_Wheel_FL",
    "CPHusky_Wheel_FR",
]
EXPECTED_WHEEL_BONES = [
    "CPHusky_Wheel_FL",
    "CPHusky_Wheel_FR",
    "CPHusky_Wheel_BL",
    "CPHusky_Wheel_BR",
]


def require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def close(actual: float, expected: float, tolerance: float = 1e-4) -> bool:
    return abs(actual - expected) <= tolerance


def vector_dict(vector) -> dict[str, float]:
    return {"x": vector.x, "y": vector.y, "z": vector.z}


def blueprint_subobjects(blueprint):
    subsystem = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    handles = subsystem.k2_gather_subobject_data_for_blueprint(blueprint)
    objects = []
    for handle in handles:
        data = unreal.SubobjectDataBlueprintFunctionLibrary.get_data(handle)
        obj = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(data)
        if obj:
            objects.append(obj)
    return objects


def main() -> None:
    mesh = unreal.EditorAssetLibrary.load_asset(MESH_PATH)
    wheel_bp = unreal.EditorAssetLibrary.load_asset(WHEEL_PATH)
    pawn_bp = unreal.EditorAssetLibrary.load_asset(PAWN_PATH)
    require(mesh is not None, f"Missing {MESH_PATH}")
    require(wheel_bp is not None, f"Missing {WHEEL_PATH}")
    require(pawn_bp is not None, f"Missing {PAWN_PATH}")
    require(mesh.get_class().get_name() == "SkeletalMesh", "Mesh class mismatch")
    require(wheel_bp.get_class().get_name() == "Blueprint", "Wheel class mismatch")
    require(pawn_bp.get_class().get_name() == "Blueprint", "Pawn class mismatch")

    skeleton = mesh.get_editor_property("skeleton")
    physics_asset = mesh.get_editor_property("physics_asset")
    require(skeleton is not None, "Skeletal mesh has no skeleton")
    require(physics_asset is not None, "Skeletal mesh has no physics asset")
    material_slots = mesh.get_editor_property("materials")
    require(len(material_slots) == 2, "Expected two J100 material slots")
    materials = [slot.material_interface for slot in material_slots]
    require(all(material is not None for material in materials), "Empty material slot")
    material_usage = [
        unreal.MaterialEditingLibrary.has_material_usage(
            material, unreal.MaterialUsage.MATUSAGE_SKELETAL_MESH
        )
        for material in materials
    ]
    require(
        material_usage == [True, True],
        f"Skeletal-mesh material usage mismatch: {material_usage}",
    )
    pose = skeleton.get_reference_pose()
    try:
        bones = [str(name) for name in pose.get_bone_names()]
    except Exception:
        bones = [
            str(name)
            for name in unreal.AnimPoseExtensions.get_bone_names(pose)
        ]
    require(bones == EXPECTED_BONES, f"Reference skeleton mismatch: {bones}")

    wheel_class = wheel_bp.generated_class()
    wheel_cdo = unreal.get_default_object(wheel_class)
    wheel_radius = wheel_cdo.get_editor_property("wheel_radius")
    wheel_width = wheel_cdo.get_editor_property("wheel_width")
    wheel_mass = wheel_cdo.get_editor_property("wheel_mass")
    require(close(wheel_radius, 9.8), f"Wheel radius mismatch: {wheel_radius}")
    require(close(wheel_width, 4.0), f"Wheel width mismatch: {wheel_width}")
    require(close(wheel_mass, 0.477), f"Wheel mass mismatch: {wheel_mass}")

    pawn_cdo = unreal.get_default_object(pawn_bp.generated_class())
    mesh_components = pawn_cdo.get_components_by_class(unreal.SkeletalMeshComponent)
    movement_components = pawn_cdo.get_components_by_class(
        unreal.ChaosWheeledVehicleMovementComponent
    )
    require(len(mesh_components) == 1, "Expected one pawn skeletal mesh component")
    require(len(movement_components) == 1, "Expected one pawn movement component")
    vehicle_mesh = mesh_components[0]
    movement = movement_components[0]
    assigned_mesh = vehicle_mesh.get_editor_property("skeletal_mesh_asset")
    require(assigned_mesh is not None, "Pawn has no skeletal mesh")
    require(assigned_mesh.get_path_name() == mesh.get_path_name(), "Pawn mesh mismatch")
    source_animation = unreal.EditorAssetLibrary.load_asset(HUSKY_ANIMATION_PATH)
    require(source_animation is not None, "HERCULES wheel animation is missing")
    animation_class = vehicle_mesh.get_editor_property("anim_class")
    require(animation_class is not None, "Pawn has no animation instance class")
    require(
        animation_class.get_path_name()
        == source_animation.generated_class().get_path_name(),
        f"Unexpected animation class: {animation_class.get_path_name()}",
    )
    require(
        vehicle_mesh.get_editor_property("animation_mode")
        == unreal.AnimationMode.ANIMATION_BLUEPRINT,
        "Unexpected animation mode",
    )
    static_mesh_components = [
        component
        for component in pawn_cdo.get_components_by_class(unreal.ActorComponent)
        if component.get_class().get_name() == "StaticMeshComponent"
    ]
    static_mesh_components.extend(
        obj
        for obj in blueprint_subobjects(pawn_bp)
        if obj.get_class().get_name() == "StaticMeshComponent"
    )
    static_mesh_components = list(
        {
            component.get_path_name(): component
            for component in static_mesh_components
        }.values()
    )
    require(static_mesh_components, "Expected an inherited static mesh slot")
    inherited_static_meshes = [
        component.get_editor_property("static_mesh")
        for component in static_mesh_components
    ]
    require(
        all(asset is None for asset in inherited_static_meshes),
        "Inherited Husky mesh remains: "
        + repr(
            [asset.get_path_name() if asset else None for asset in inherited_static_meshes]
        ),
    )

    body_instance = vehicle_mesh.get_editor_property("body_instance")
    body_mass = body_instance.get_editor_property("mass_in_kg_override")
    body_com = body_instance.get_editor_property("com_nudge")
    require(close(body_mass, 18.431), f"Body mass mismatch: {body_mass}")
    require(close(body_com.x, 1.2), f"COM x mismatch: {body_com.x}")
    require(close(body_com.y, -0.2), f"COM y mismatch: {body_com.y}")
    require(close(body_com.z, 6.7), f"COM z mismatch: {body_com.z}")

    movement_inertia = movement.get_editor_property("inertia_tensor_scale")
    require(close(movement_inertia.x, 1.0), "Inherited Husky inertia x leaked")
    require(close(movement_inertia.y, 1.0), "Inherited Husky inertia y leaked")
    require(close(movement_inertia.z, 1.0), "Inherited Husky inertia z leaked")
    setups = movement.get_editor_property("wheel_setups")
    require(len(setups) == 4, "Expected four wheel setups")
    wheel_bones = [str(setup.get_editor_property("bone_name")) for setup in setups]
    wheel_classes = [
        setup.get_editor_property("wheel_class").get_path_name() for setup in setups
    ]
    require(wheel_bones == EXPECTED_WHEEL_BONES, "Wheel bone order mismatch")
    require(
        wheel_classes == [wheel_class.get_path_name()] * 4,
        f"Non-Jackal wheel class remains: {wheel_classes}",
    )

    report = {
        "status": "static_validation_pass",
        "mesh": mesh.get_path_name(),
        "skeleton": skeleton.get_path_name(),
        "physics_asset": physics_asset.get_path_name(),
        "materials": [material.get_path_name() for material in materials],
        "materials_support_skeletal_mesh": material_usage,
        "bones": bones,
        "pawn": pawn_bp.get_path_name(),
        "animation_class": animation_class.get_path_name(),
        "inherited_static_meshes": [None for _ in inherited_static_meshes],
        "wheel_blueprint": wheel_bp.get_path_name(),
        "wheel_bones": wheel_bones,
        "wheel_classes": wheel_classes,
        "wheel_radius_cm": wheel_radius,
        "wheel_width_cm": wheel_width,
        "wheel_mass_kg": wheel_mass,
        "body_mass_override_kg": body_mass,
        "body_com_nudge_cm": vector_dict(body_com),
        "movement_inertia_tensor_scale": vector_dict(movement_inertia),
        "physics_shape_visual_validation": False,
        "motion_calibrated": False,
    }
    REPORT.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    unreal.log(f"JACKAL_VALIDATE report={REPORT}")
    unreal.log("JACKAL_VALIDATE_COMPLETE")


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
    unreal.log_error(f"JACKAL_VALIDATE_FAILED {failure['error']}")
    unreal.log_error(failure["traceback"])
    raise
