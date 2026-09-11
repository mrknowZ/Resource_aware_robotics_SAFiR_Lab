"""Read-only Unreal API probe for the HERCULES Jackal integration."""

import unreal


def log(label, value):
    unreal.log(f"JACKAL_PROBE {label}={value}")


def probe_property(label, obj, property_name):
    try:
        log(label, obj.get_editor_property(property_name))
    except Exception as exc:  # Unreal exposes different names across versions.
        log(label, f"UNAVAILABLE:{type(exc).__name__}:{exc}")


log("python", "available")
log("jackal_mount", unreal.EditorAssetLibrary.does_directory_exist("/JackalJ100"))
log("airsim_mount", unreal.EditorAssetLibrary.does_directory_exist("/AirSim"))

assets = {
    "husky_pawn": "/AirSim/VehicleAdv/CPHusky/CPHuskyPawn",
    "husky_wheel": "/AirSim/VehicleAdv/CPHusky/CPHuskyWheel",
    "husky_mesh": "/AirSim/VehicleAdv/CPHusky/CPHusky",
    "husky_physics": "/AirSim/VehicleAdv/CPHusky/CPHusky_PhysicsAsset",
    "husky_animation": "/AirSim/VehicleAdv/CPHusky/CPHusky_Animation",
}

for name, path in assets.items():
    obj = unreal.EditorAssetLibrary.load_asset(path)
    log(f"asset_{name}", obj.get_class().get_name() if obj else "MISSING")
    if name == "husky_animation" and obj:
        log(
            "husky_animation_members",
            [
                member
                for member in dir(obj)
                if "skeleton" in member.lower() or "target" in member.lower()
            ],
        )
        probe_property("husky_animation_target_skeleton", obj, "target_skeleton")
    if name == "husky_mesh" and obj:
        source_skeleton = obj.get_editor_property("skeleton")
        source_pose = source_skeleton.get_reference_pose()
        try:
            source_bones = list(source_pose.get_bone_names())
        except Exception:
            source_bones = list(
                unreal.AnimPoseExtensions.get_bone_names(source_pose)
            )
        log("husky_skeleton_reference_bones", source_bones)

log("has_asset_import_task", hasattr(unreal, "AssetImportTask"))
log("has_blueprint_factory", hasattr(unreal, "BlueprintFactory"))
log("has_skid_vehicle_pawn", hasattr(unreal, "SkidVehiclePawn"))
log("has_chaos_wheel", hasattr(unreal, "ChaosVehicleWheel"))
log("has_material_editing_library", hasattr(unreal, "MaterialEditingLibrary"))
log("has_material_usage", hasattr(unreal, "MaterialUsage"))
if hasattr(unreal, "MaterialUsage"):
    log(
        "material_usage_members",
        [name for name in dir(unreal.MaterialUsage) if "skeletal" in name.lower()],
    )
if hasattr(unreal, "MaterialEditingLibrary"):
    log(
        "material_set_usage_doc",
        unreal.MaterialEditingLibrary.set_material_usage.__doc__,
    )
    log(
        "material_has_usage_doc",
        unreal.MaterialEditingLibrary.has_material_usage.__doc__,
    )
log("has_subobject_subsystem", hasattr(unreal, "SubobjectDataSubsystem"))
if hasattr(unreal, "SubobjectDataSubsystem"):
    subsystem_methods = [
        name
        for name in dir(unreal.SubobjectDataSubsystem)
        if "subobject" in name.lower() or "gather" in name.lower()
    ]
    library_methods = [
        name
        for name in dir(unreal.SubobjectDataBlueprintFunctionLibrary)
        if "object" in name.lower() or "data" in name.lower()
    ]
    log("subobject_subsystem_methods", subsystem_methods)
    log("subobject_library_methods", library_methods)

husky_bp = unreal.EditorAssetLibrary.load_asset(assets["husky_pawn"])
if husky_bp:
    generated_class = husky_bp.generated_class()
    cdo = unreal.get_default_object(generated_class)
    log("husky_generated_class", generated_class.get_name())
    log("husky_cdo", cdo.get_name())
    components = cdo.get_components_by_class(unreal.ActorComponent)
    for component in components:
        log(
            "husky_component",
            f"{component.get_name()}:{component.get_class().get_name()}",
        )
        if component.get_class().get_name() == "SkeletalMeshComponent":
            probe_property("mesh_skeletal_mesh_asset", component, "skeletal_mesh_asset")
            probe_property("mesh_skeletal_mesh", component, "skeletal_mesh")
            probe_property("mesh_anim_class", component, "anim_class")
            probe_property("mesh_animation_mode", component, "animation_mode")
            probe_property("mesh_body_instance", component, "body_instance")
        if component.get_class().get_name() == "ChaosWheeledVehicleMovementComponent":
            wheel_setups = component.get_editor_property("wheel_setups")
            log("movement_wheel_setup_count", len(wheel_setups))
            for index, setup in enumerate(wheel_setups):
                for property_name in ("wheel_class", "bone_name", "additional_offset"):
                    probe_property(
                        f"movement_wheel_{index}_{property_name}",
                        setup,
                        property_name,
                    )
            probe_property("movement_engine_setup", component, "engine_setup")
            probe_property("movement_inertia_tensor_scale", component, "inertia_tensor_scale")

wheel_bp = unreal.EditorAssetLibrary.load_asset(assets["husky_wheel"])
if wheel_bp:
    wheel_cdo = unreal.get_default_object(wheel_bp.generated_class())
    for property_name in (
        "wheel_radius",
        "wheel_width",
        "wheel_mass",
        "spring_rate",
        "suspension_max_raise",
        "suspension_max_drop",
        "suspension_damping_ratio",
    ):
        probe_property(f"wheel_{property_name}", wheel_cdo, property_name)

for blueprint_path in (assets["husky_pawn"], "/JackalJ100/Vehicle/BP_JackalJ100Pawn"):
    blueprint = unreal.EditorAssetLibrary.load_asset(blueprint_path)
    if blueprint and hasattr(unreal, "SubobjectDataSubsystem"):
        subsystem = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
        handles = subsystem.k2_gather_subobject_data_for_blueprint(blueprint)
        log(f"subobjects_{blueprint.get_name()}_count", len(handles))
        for handle in handles:
            data = unreal.SubobjectDataBlueprintFunctionLibrary.get_data(handle)
            raw_obj = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(data)
            obj = unreal.SubobjectDataBlueprintFunctionLibrary.get_object_for_blueprint(
                data, blueprint
            )
            log(
                f"subobject_data_{blueprint.get_name()}",
                "name={} raw={} editable={}".format(
                    unreal.SubobjectDataBlueprintFunctionLibrary.get_variable_name(data),
                    (
                        f"{raw_obj.get_name()}:{raw_obj.get_class().get_name()}"
                        if raw_obj
                        else "None"
                    ),
                    (
                        f"{obj.get_name()}:{obj.get_class().get_name()}"
                        if obj
                        else "None"
                    ),
                ),
            )
            if obj:
                log(
                    f"subobject_{blueprint.get_name()}",
                    f"{obj.get_name()}:{obj.get_class().get_name()}",
                )

jackal_mesh = unreal.EditorAssetLibrary.load_asset(
    "/JackalJ100/Vehicle/SK_JackalJ100"
)
if jackal_mesh:
    jackal_skeleton = jackal_mesh.get_editor_property("skeleton")
    jackal_physics = jackal_mesh.get_editor_property("physics_asset")
    log(
        "skeleton_methods",
        [
            name
            for name in dir(jackal_skeleton)
            if "bone" in name.lower() or "reference" in name.lower()
        ],
    )
    reference_pose = jackal_skeleton.get_reference_pose()
    try:
        reference_bones = list(reference_pose.get_bone_names())
    except Exception:
        reference_bones = list(
            unreal.AnimPoseExtensions.get_bone_names(reference_pose)
        )
    log("skeleton_reference_bones", reference_bones)
    for material in jackal_mesh.get_editor_property("materials"):
        interface = material.material_interface
        log(
            "jackal_material",
            f"{interface.get_path_name()}:{interface.get_class().get_name()}",
        )
        probe_property(
            f"material_{interface.get_name()}_used_with_skeletal_mesh",
            interface,
            "used_with_skeletal_mesh",
        )
        if hasattr(unreal, "MaterialEditingLibrary") and hasattr(
            unreal, "MaterialUsage"
        ):
            for usage_name in dir(unreal.MaterialUsage):
                if "skeletal" in usage_name.lower():
                    usage = getattr(unreal.MaterialUsage, usage_name)
                    try:
                        log(
                            f"material_{interface.get_name()}_has_{usage_name}",
                            unreal.MaterialEditingLibrary.has_material_usage(
                                interface, usage
                            ),
                        )
                    except Exception as exc:
                        log(
                            f"material_{interface.get_name()}_has_{usage_name}",
                            f"UNAVAILABLE:{type(exc).__name__}:{exc}",
                        )
    log(
        "physics_methods",
        [
            name
            for name in dir(jackal_physics)
            if "body" in name.lower()
            or "bodies" in name.lower()
            or "constraint" in name.lower()
        ],
    )
    source_animation = unreal.EditorAssetLibrary.load_asset(
        assets["husky_animation"]
    )
    source_skeleton = source_animation.get_editor_property("target_skeleton")
    probe_property(
        "jackal_compatible_skeletons", jackal_skeleton, "compatible_skeletons"
    )
    for label, left, right in (
        ("jackal_accepts_husky", jackal_skeleton, source_skeleton),
        ("husky_accepts_jackal", source_skeleton, jackal_skeleton),
    ):
        try:
            log(label, left.is_compatible_for_editor(right))
        except Exception as exc:
            log(label, f"UNAVAILABLE:{type(exc).__name__}:{exc}")

jackal_pawn_bp = unreal.EditorAssetLibrary.load_asset(
    "/JackalJ100/Vehicle/BP_JackalJ100Pawn"
)
if jackal_pawn_bp:
    jackal_cdo = unreal.get_default_object(jackal_pawn_bp.generated_class())
    jackal_mesh_component = jackal_cdo.get_components_by_class(
        unreal.SkeletalMeshComponent
    )[0]
    jackal_movement = jackal_cdo.get_components_by_class(
        unreal.ChaosWheeledVehicleMovementComponent
    )[0]
    probe_property(
        "jackal_mesh_asset", jackal_mesh_component, "skeletal_mesh_asset"
    )
    probe_property("jackal_anim_class", jackal_mesh_component, "anim_class")
    probe_property(
        "jackal_component_tick_enabled",
        jackal_mesh_component,
        "component_tick_enabled",
    )
    jackal_body = jackal_mesh_component.get_editor_property("body_instance")
    probe_property("jackal_body_mass", jackal_body, "mass_in_kg_override")
    probe_property("jackal_body_com", jackal_body, "com_nudge")
    for index, setup in enumerate(jackal_movement.get_editor_property("wheel_setups")):
        probe_property(f"jackal_wheel_{index}_class", setup, "wheel_class")
        probe_property(f"jackal_wheel_{index}_bone", setup, "bone_name")

unreal.log("JACKAL_PROBE_COMPLETE")
