"""Build a terrain-roughness validation track with KNOWN ground truth.

Run inside the Unreal editor's Python:
    py "<repo>/simulation/hercules/validation_env/build_validation_track.py"

WHY THIS EXISTS
---------------
Every environment used so far gave the robot a FLAT collision surface. The
previous forest builder says it plainly: "Base Terrain Surface (250m x 250m
continuous collision plane)". Rolling hills were separate large mounds; nothing
existed at the centimetre scale an IMU actually registers. So the roughness
label had almost nothing to measure, and no vision model could have predicted
it however good the imagery was.

This builds the opposite: a track whose roughness is REAL GEOMETRY the wheels
strike, laid out in bands whose APPEARANCE differs as clearly as their
roughness. The relationship between how ground looks and how rough it is, is
put there deliberately and is known exactly.

WHAT THAT BUYS
--------------
A test harness, not a claim about real terrain. If the pipeline recovers a
relationship that was built in on purpose, the measurement chain works
end-to-end and every earlier negative result can be attributed to the
environment. If the pipeline fails on ground truth it was handed, the pipeline
is broken -- and that is far more useful to discover on data where the answer is
known than on terrain nobody controls.

It is NOT evidence that aerial imagery predicts roughness in the real world.
That still needs real or realistic terrain. This establishes only that the
instrument works.

LAYOUT
------
A straight corridor divided into transverse bands, cycling through four
surfaces. Driving the length crosses a boundary roughly every 12.5 m -- about
14 s at 0.87 m/s -- so one run yields many boundary crossings rather than one.

    band        appearance          bumps                 expected Mz
    asphalt     dark, uniform       none                  lowest (control)
    grass       green               sparse, 1-2 cm        low
    gravel      light, speckled     dense, 2-4 cm         medium
    rocky       brown, broken       sparse, 6-12 cm       highest

Bumps are half-buried spheres and cubes: a wheel striking a discrete step is a
broadband impulse, so even ~0.5 m spacing puts energy across the 1-30 Hz band
the Mz label integrates.

Every band stays comfortably drivable at 0.85-1.0 m/s, the speed the label
window accepts and the speed that historically yielded samples.
"""
from __future__ import annotations

import math
import random

import unreal

MAP_PATH = "/Game/Maps/HerculesValidationTrack"
MAT_DIR = "/Game/Materials/Validation"

TRACK_LENGTH_M = 150.0
TRACK_WIDTH_M = 20.0
LANE_WIDTH_M = 4.0          # bumps only where the robot actually drives
BAND_LENGTH_M = 12.5
SEED = 20260922

# name, base colour (linear RGB), roughness, bump height range (m), spacing (m)
BANDS = [
    ("Asphalt", (0.055, 0.055, 0.060), 0.85, None,          None),
    ("Grass",   (0.085, 0.230, 0.070), 0.95, (0.010, 0.022), 1.00),
    ("Gravel",  (0.430, 0.410, 0.375), 0.92, (0.020, 0.042), 0.42),
    ("Rocky",   (0.230, 0.160, 0.110), 0.88, (0.060, 0.120), 0.85),
]

M = 100.0  # Unreal works in centimetres


def log(msg: str) -> None:
    unreal.log(f"[validation_track] {msg}")


def require(cond: bool, msg: str) -> None:
    if not cond:
        raise RuntimeError(msg)


def make_material(name: str, colour, roughness: float) -> str:
    """One constant-colour material per band, so bands are separable from the air."""
    path = f"{MAT_DIR}/M_{name}"
    if unreal.EditorAssetLibrary.does_asset_exist(path):
        return path
    tools = unreal.AssetToolsHelpers.get_asset_tools()
    mat = tools.create_asset(f"M_{name}", MAT_DIR, unreal.Material,
                             unreal.MaterialFactoryNew())
    require(mat is not None, f"could not create material {name}")
    col = unreal.MaterialEditingLibrary.create_material_expression(
        mat, unreal.MaterialExpressionVectorParameter, -400, 0)
    col.set_editor_property("parameter_name", "BaseColor")
    col.set_editor_property("default_value",
                            unreal.LinearColor(colour[0], colour[1], colour[2], 1.0))
    rough = unreal.MaterialEditingLibrary.create_material_expression(
        mat, unreal.MaterialExpressionScalarParameter, -400, 220)
    rough.set_editor_property("parameter_name", "Roughness")
    rough.set_editor_property("default_value", roughness)
    unreal.MaterialEditingLibrary.connect_material_property(
        col, "", unreal.MaterialProperty.MP_BASE_COLOR)
    unreal.MaterialEditingLibrary.connect_material_property(
        rough, "", unreal.MaterialProperty.MP_ROUGHNESS)
    unreal.MaterialEditingLibrary.recompile_material(mat)
    unreal.EditorAssetLibrary.save_asset(path)
    return path


def spawn_mesh(mesh_path: str, label: str, loc, scale, material: str | None):
    actor = unreal.EditorLevelLibrary.spawn_actor_from_class(
        unreal.StaticMeshActor, loc, unreal.Rotator(0, 0, 0))
    require(actor is not None, f"failed to spawn {label}")
    actor.set_actor_label(label)
    comp = actor.get_component_by_class(unreal.StaticMeshComponent)
    require(comp is not None, f"{label} has no StaticMeshComponent")
    mesh = unreal.EditorAssetLibrary.load_asset(mesh_path)
    require(mesh is not None, f"missing engine mesh {mesh_path}")
    comp.set_static_mesh(mesh)
    if material:
        mat = unreal.EditorAssetLibrary.load_asset(material)
        if mat:
            comp.set_material(0, mat)
    # Collision must be ON: this geometry is what the wheels strike, and the
    # whole point of the track is that roughness is physical rather than painted.
    comp.set_collision_enabled(unreal.CollisionEnabled.QUERY_AND_PHYSICS)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    actor.set_actor_scale3d(scale)
    return actor


def build() -> None:
    random.seed(SEED)
    log(f"creating {MAP_PATH}")
    unreal.EditorLevelLibrary.new_level(MAP_PATH)

    cube = "/Engine/BasicShapes/Cube"
    sphere = "/Engine/BasicShapes/Sphere"

    mats = {name: make_material(name, colour, rough)
            for name, colour, rough, _, _ in BANDS}

    n_bands = int(TRACK_LENGTH_M / BAND_LENGTH_M)
    log(f"{n_bands} bands of {BAND_LENGTH_M} m over {TRACK_LENGTH_M} m")

    bump_total = 0
    manifest = []
    for b in range(n_bands):
        name, colour, rough, bump_h, spacing = BANDS[b % len(BANDS)]
        y0 = b * BAND_LENGTH_M - TRACK_LENGTH_M / 2.0
        y_mid = y0 + BAND_LENGTH_M / 2.0

        # Band surface: a thin slab, so each band is a flat reference plane and
        # every bump above it is a known, measurable departure from flat.
        spawn_mesh(cube, f"Band_{b:02d}_{name}",
                   unreal.Vector(0.0, y_mid * M, -50.0),
                   unreal.Vector(TRACK_WIDTH_M, BAND_LENGTH_M, 1.0),
                   mats[name])

        n_here = 0
        if bump_h and spacing:
            nx = max(1, int(LANE_WIDTH_M / spacing))
            ny = max(1, int(BAND_LENGTH_M / spacing))
            for ix in range(nx):
                for iy in range(ny):
                    # Jitter off the lattice: a perfectly regular grid would put
                    # all its energy at one frequency and make the label a tone
                    # rather than terrain.
                    px = (-LANE_WIDTH_M / 2.0 + (ix + 0.5) * spacing
                          + random.uniform(-0.3, 0.3) * spacing)
                    py = y0 + (iy + 0.5) * spacing + random.uniform(-0.3, 0.3) * spacing
                    h = random.uniform(*bump_h)
                    r = h * random.uniform(1.6, 3.0)
                    mesh = sphere if random.random() < 0.7 else cube
                    # Half-buried, so only the cap protrudes and the wheel meets
                    # a rounded step rather than a wall.
                    spawn_mesh(mesh, f"Bump_{b:02d}_{ix}_{iy}",
                               unreal.Vector(px * M, py * M, -h * M * 0.25),
                               unreal.Vector(r, r, h * 2.0),
                               mats[name])
                    n_here += 1
        bump_total += n_here
        manifest.append((b, name, round(y0, 2), round(y0 + BAND_LENGTH_M, 2), n_here))
        log(f"  band {b:02d} {name:<8} y {y0:7.1f}..{y0 + BAND_LENGTH_M:7.1f} m  "
            f"{n_here} bumps")

    # Start the robot on the smooth control band, facing down the track.
    start_y = -TRACK_LENGTH_M / 2.0 + BAND_LENGTH_M * 0.5
    ps = unreal.EditorLevelLibrary.spawn_actor_from_class(
        unreal.PlayerStart, unreal.Vector(0.0, start_y * M, 60.0),
        unreal.Rotator(0.0, 90.0, 0.0))
    require(ps is not None, "failed to spawn PlayerStart")
    ps.set_actor_label("PlayerStart")

    sun = unreal.EditorLevelLibrary.spawn_actor_from_class(
        unreal.DirectionalLight, unreal.Vector(0, 0, 1200),
        unreal.Rotator(-52.0, 35.0, 0.0))
    sun.set_actor_label("Sun")
    unreal.EditorLevelLibrary.spawn_actor_from_class(
        unreal.SkyAtmosphere, unreal.Vector(0, 0, 0)).set_actor_label("SkyAtmosphere")
    unreal.EditorLevelLibrary.spawn_actor_from_class(
        unreal.SkyLight, unreal.Vector(0, 0, 400)).set_actor_label("SkyLight")

    unreal.EditorLevelLibrary.save_current_level()
    log(f"done: {n_bands} bands, {bump_total} collision bumps")
    log("band manifest (band, surface, y_start_m, y_end_m, bumps):")
    for row in manifest:
        log(f"    {row}")
    log("Expected ordering of Mz: Asphalt < Grass < Gravel < Rocky.")
    log("If a drive does not reproduce that ordering, the measurement chain is "
        "at fault -- the ground truth here is known by construction.")


build()
