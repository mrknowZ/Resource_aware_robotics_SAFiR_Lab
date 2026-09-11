"""Import and configure the stationary J100 pawn in Unreal Engine 5.2.

Run only with the project-owned JackalJ100 content plugin mounted. This script
does not modify HERCULES source code. It deliberately prepares a stationary
vehicle; torque/friction calibration and motion are separate gates.
"""

from __future__ import annotations

import json
from pathlib import Path
import traceback

import unreal


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "generated" / "SK_JackalJ100.gltf"
REPORT = ROOT / "generated" / "unreal_import_report.json"
DESTINATION = "/JackalJ100/Vehicle"
MESH_NAME = "SK_JackalJ100"
MESH_PATH = f"{DESTINATION}/{MESH_NAME}"
WHEEL_PATH = f"{DESTINATION}/BP_JackalJ100Wheel"
PAWN_PATH = f"{DESTINATION}/BP_JackalJ100Pawn"
HUSKY_ANIMATION_PATH = "/AirSim/VehicleAdv/CPHusky/CPHusky_Animation"

EXPECTED_BONES = (
    "CPHusky_Base",
    "CPHusky_Wheel_BL",
    "CPHusky_Wheel_BR",
    "CPHusky_Wheel_FL",
    "CPHusky_Wheel_FR",
)
WHEEL_BONES = (
    "CPHusky_Wheel_FL",
    "CPHusky_Wheel_FR",
    "CPHusky_Wheel_BL",
    "CPHusky_Wheel_BR",
)


def log(label: str, value) -> None:
    unreal.log(f"JACKAL_IMPORT {label}={value}")


def require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def asset_class_name(asset) -> str:
    return asset.get_class().get_name() if asset else "MISSING"


def save_asset(path: str) -> None:
    require(
        unreal.EditorAssetLibrary.save_asset(path, only_if_is_dirty=False),
        f"Failed to save {path}",
    )


def import_skeletal_source():
    require(SOURCE.is_file(), f"Generated source is missing: {SOURCE}")
    require(
        unreal.EditorAssetLibrary.does_directory_exist("/JackalJ100"),
        "JackalJ100 plugin is not mounted",
    )

    # Keep the preparation script idempotent. Interchange marks replacement
    # material packages as partially loaded in the same editor process, which
    # prevents their required usage flags from being saved. A deliberate mesh
    # reimport is therefore a separate editor gate; normal preparation reuses
    # the existing repository-owned asset and validates it below.
    existing_mesh = unreal.EditorAssetLibrary.load_asset(MESH_PATH)
    if existing_mesh:
        require(
            existing_mesh.get_class().get_name() == "SkeletalMesh",
            f"Expected SkeletalMesh, got {asset_class_name(existing_mesh)}",
        )
        log("source_import", "reused_existing_asset")
        return existing_mesh, []

    task = unreal.AssetImportTask()
    task.set_editor_property("filename", str(SOURCE))
    task.set_editor_property("destination_path", DESTINATION)
    task.set_editor_property("destination_name", MESH_NAME)
    task.set_editor_property("automated", True)
    task.set_editor_property("replace_existing", True)
    task.set_editor_property("replace_existing_settings", True)
    task.set_editor_property("save", True)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])

    imported_paths = list(task.get_editor_property("imported_object_paths"))
    log("imported_paths", imported_paths)
    imported_assets = [
        unreal.EditorAssetLibrary.load_asset(path) for path in imported_paths
    ]
    skeletal_meshes = [
        asset
        for asset in imported_assets
        if asset and asset.get_class().get_name() == "SkeletalMesh"
    ]

    mesh = unreal.EditorAssetLibrary.load_asset(MESH_PATH)
    if not mesh and len(skeletal_meshes) == 1:
        mesh = skeletal_meshes[0]
    require(mesh is not None, "Interchange did not produce a SkeletalMesh")
    require(
        mesh.get_class().get_name() == "SkeletalMesh",
        f"Expected SkeletalMesh, got {asset_class_name(mesh)}",
    )
    return mesh, imported_paths


def configure_materials(mesh):
    """Make the imported glTF materials valid for a skeletal mesh."""
    usage = unreal.MaterialUsage.MATUSAGE_SKELETAL_MESH
    configured = []
    for slot in mesh.get_editor_property("materials"):
        material = slot.material_interface
        require(material is not None, "Skeletal mesh has an empty material slot")
        require(
            material.get_class().get_name() == "Material",
            f"Expected an imported Material, got {asset_class_name(material)}",
        )
        material.modify()
        unreal.MaterialEditingLibrary.set_material_usage(material, usage)
        require(
            unreal.MaterialEditingLibrary.has_material_usage(material, usage),
            f"Could not enable skeletal-mesh usage for {material.get_path_name()}",
        )
        save_asset(material.get_path_name().split(".", 1)[0])
        configured.append(material)
    require(len(configured) == 2, "Expected exactly two J100 materials")
    return configured


def load_or_duplicate(source: str, destination: str):
    existing = unreal.EditorAssetLibrary.load_asset(destination)
    if existing:
        return existing
    asset = unreal.EditorAssetLibrary.duplicate_asset(source, destination)
    require(asset is not None, f"Could not duplicate {source} to {destination}")
    return asset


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


def configure_wheel_blueprint():
    wheel_bp = load_or_duplicate(
        "/AirSim/VehicleAdv/CPHusky/CPHuskyWheel",
        WHEEL_PATH,
    )
    wheel_bp.modify()
    wheel_cdo = unreal.get_default_object(wheel_bp.generated_class())
    wheel_cdo.modify()
    wheel_cdo.set_editor_property("wheel_radius", 9.8)
    wheel_cdo.set_editor_property("wheel_width", 4.0)
    wheel_cdo.set_editor_property("wheel_mass", 0.477)
    # Retain the upstream suspension only for the stationary spawn. These
    # parameters are not accepted as calibrated Jackal dynamics.
    if hasattr(unreal, "KismetEditorUtilities"):
        unreal.KismetEditorUtilities.compile_blueprint(wheel_bp)
    save_asset(WHEEL_PATH)
    return wheel_bp


def configure_pawn_blueprint(mesh, wheel_bp):
    pawn_bp = load_or_duplicate(
        "/AirSim/VehicleAdv/CPHusky/CPHuskyPawn",
        PAWN_PATH,
    )
    pawn_bp.modify()
    pawn_cdo = unreal.get_default_object(pawn_bp.generated_class())
    pawn_cdo.modify()

    mesh_components = pawn_cdo.get_components_by_class(
        unreal.SkeletalMeshComponent
    )
    movement_components = pawn_cdo.get_components_by_class(
        unreal.ChaosWheeledVehicleMovementComponent
    )
    require(len(mesh_components) == 1, "Expected exactly one vehicle mesh component")
    require(
        len(movement_components) == 1,
        "Expected exactly one Chaos vehicle movement component",
    )

    vehicle_mesh = mesh_components[0]
    movement = movement_components[0]
    vehicle_mesh.modify()
    movement.modify()

    vehicle_mesh.set_editor_property("skeletal_mesh_asset", mesh)
    source_animation = unreal.EditorAssetLibrary.load_asset(HUSKY_ANIMATION_PATH)
    require(source_animation is not None, "HERCULES wheel animation is missing")
    require(
        source_animation.get_class().get_name() == "AnimBlueprint",
        "HERCULES wheel animation has an unexpected asset class",
    )
    # The upstream pawn graph casts its Anim Instance to this exact class.
    # Both rigs use the same five CPHusky_* bones, so reuse the procedural
    # wheel animation while replacing every visual and vehicle parameter.
    vehicle_mesh.set_editor_property("anim_class", source_animation.generated_class())
    vehicle_mesh.set_editor_property(
        "animation_mode", unreal.AnimationMode.ANIMATION_BLUEPRINT
    )

    # The source Husky pawn carries a separate top-panel mesh. It must not be
    # present on the J100 pawn in addition to the custom J100 skeletal mesh.
    all_components = pawn_cdo.get_components_by_class(unreal.ActorComponent)
    log(
        "pawn_components",
        [f"{component.get_name()}:{component.get_class().get_name()}" for component in all_components],
    )
    static_mesh_components = [
        component
        for component in all_components
        if component.get_class().get_name() == "StaticMeshComponent"
    ]
    static_mesh_templates = [
        obj
        for obj in blueprint_subobjects(pawn_bp)
        if obj.get_class().get_name() == "StaticMeshComponent"
    ]
    log(
        "pawn_static_mesh_templates",
        [template.get_path_name() for template in static_mesh_templates],
    )
    require(
        static_mesh_components or static_mesh_templates,
        "Could not find the inherited Husky top-panel component; got "
        + repr(
            [
                f"{component.get_name()}:{component.get_class().get_name()}"
                for component in all_components
            ]
        ),
    )
    static_mesh_targets = {
        component.get_path_name(): component
        for component in static_mesh_components + static_mesh_templates
    }
    for component in static_mesh_targets.values():
        component.modify()
        component.set_static_mesh(None)

    body_instance = vehicle_mesh.get_editor_property("body_instance")
    body_instance.set_editor_property("mass_in_kg_override", 18.431)
    body_instance.set_editor_property(
        "com_nudge", unreal.Vector(x=1.2, y=-0.2, z=6.7)
    )
    body_instance.set_editor_property(
        "inertia_tensor_scale", unreal.Vector(x=1.0, y=1.0, z=1.0)
    )
    vehicle_mesh.set_editor_property("body_instance", body_instance)
    try:
        vehicle_mesh.set_mass_override_in_kg("", 18.431, True)
    except Exception as exc:
        # The serialized BodyInstance value above remains authoritative. Some
        # UE builds reject the runtime convenience call on component templates.
        log("mass_override_call", f"skipped:{type(exc).__name__}:{exc}")

    wheel_class = wheel_bp.generated_class()
    existing_wheel_setups = movement.get_editor_property("wheel_setups")
    require(
        len(existing_wheel_setups) == 4,
        "Expected exactly four Chaos wheel setups",
    )
    wheel_setups = []
    for bone_name in WHEEL_BONES:
        setup = unreal.ChaosWheelSetup()
        setup.set_editor_property("wheel_class", wheel_class)
        setup.set_editor_property("bone_name", bone_name)
        setup.set_editor_property("additional_offset", unreal.Vector())
        wheel_setups.append(setup)
    movement.set_editor_property("wheel_setups", wheel_setups)
    movement.set_editor_property(
        "inertia_tensor_scale", unreal.Vector(x=1.0, y=1.0, z=1.0)
    )

    # Do not compile after modifying inherited native component defaults.
    # Compilation reconstructs this Blueprint CDO from its component templates
    # and restores the upstream Husky/UGV wheel classes. The duplicated source
    # Blueprint is already compiled; save the modified generated defaults and
    # verify them again in a fresh editor process.
    save_asset(PAWN_PATH)
    return pawn_bp


def collect_report(mesh, materials, wheel_bp, pawn_bp, imported_paths):
    physics_asset = mesh.get_editor_property("physics_asset")
    skeleton = mesh.get_editor_property("skeleton")
    wheel_cdo = unreal.get_default_object(wheel_bp.generated_class())
    pawn_cdo = unreal.get_default_object(pawn_bp.generated_class())
    vehicle_mesh = pawn_cdo.get_components_by_class(unreal.SkeletalMeshComponent)[0]
    static_meshes = [
        component
        for component in pawn_cdo.get_components_by_class(unreal.ActorComponent)
        if component.get_class().get_name() == "StaticMeshComponent"
    ]
    static_meshes.extend(
        obj
        for obj in blueprint_subobjects(pawn_bp)
        if obj.get_class().get_name() == "StaticMeshComponent"
    )
    static_meshes = list(
        {component.get_path_name(): component for component in static_meshes}.values()
    )
    movement = pawn_cdo.get_components_by_class(
        unreal.ChaosWheeledVehicleMovementComponent
    )[0]
    body_instance = vehicle_mesh.get_editor_property("body_instance")
    wheel_setups = movement.get_editor_property("wheel_setups")

    report = {
        "status": "prepared_for_editor_validation",
        "source": str(SOURCE),
        "mesh_path": mesh.get_path_name(),
        "mesh_class": asset_class_name(mesh),
        "skeleton_path": skeleton.get_path_name() if skeleton else None,
        "physics_asset_path": physics_asset.get_path_name() if physics_asset else None,
        "pawn_path": pawn_bp.get_path_name(),
        "wheel_path": wheel_bp.get_path_name(),
        "animation_class": vehicle_mesh.get_editor_property(
            "anim_class"
        ).get_path_name(),
        "materials": [material.get_path_name() for material in materials],
        "materials_support_skeletal_mesh": [
            unreal.MaterialEditingLibrary.has_material_usage(
                material, unreal.MaterialUsage.MATUSAGE_SKELETAL_MESH
            )
            for material in materials
        ],
        "inherited_static_meshes": [
            component.get_editor_property("static_mesh").get_path_name()
            if component.get_editor_property("static_mesh")
            else None
            for component in static_meshes
        ],
        "imported_paths": imported_paths,
        "expected_bones": list(EXPECTED_BONES),
        "wheel_bones": [str(item.get_editor_property("bone_name")) for item in wheel_setups],
        "wheel_classes": [
            item.get_editor_property("wheel_class").get_name() for item in wheel_setups
        ],
        "wheel_radius_cm": wheel_cdo.get_editor_property("wheel_radius"),
        "wheel_width_cm": wheel_cdo.get_editor_property("wheel_width"),
        "wheel_mass_kg": wheel_cdo.get_editor_property("wheel_mass"),
        "body_mass_override_kg": body_instance.get_editor_property(
            "mass_in_kg_override"
        ),
        "body_com_nudge_cm": str(body_instance.get_editor_property("com_nudge")),
        "motion_calibrated": False,
    }
    require(physics_asset is not None, "No physics asset was created")
    require(skeleton is not None, "No skeleton was created")
    require(
        report["materials_support_skeletal_mesh"] == [True, True],
        "A J100 material is not enabled for skeletal-mesh rendering",
    )
    require(
        report["inherited_static_meshes"]
        and all(asset is None for asset in report["inherited_static_meshes"]),
        "An inherited Husky static mesh remains on the J100 pawn",
    )
    require(report["wheel_bones"] == list(WHEEL_BONES), "Wheel bone mapping mismatch")
    require(
        report["wheel_classes"]
        == [wheel_bp.generated_class().get_name()] * 4,
        "Jackal wheel class did not persist in all four wheel setups",
    )
    require(abs(report["wheel_radius_cm"] - 9.8) < 1e-4, "Wheel radius mismatch")
    require(abs(report["wheel_width_cm"] - 4.0) < 1e-4, "Wheel width mismatch")
    require(abs(report["wheel_mass_kg"] - 0.477) < 1e-4, "Wheel mass mismatch")
    REPORT.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    return report


def main() -> None:
    mesh, imported_paths = import_skeletal_source()
    materials = configure_materials(mesh)
    wheel_bp = configure_wheel_blueprint()
    pawn_bp = configure_pawn_blueprint(mesh, wheel_bp)
    report = collect_report(mesh, materials, wheel_bp, pawn_bp, imported_paths)
    log("report", REPORT)
    log("status", report["status"])
    unreal.log("JACKAL_IMPORT_COMPLETE")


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
    unreal.log_error(f"JACKAL_IMPORT_FAILED {failure['error']}")
    unreal.log_error(failure["traceback"])
    raise
