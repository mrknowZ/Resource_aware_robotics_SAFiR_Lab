#!/usr/bin/env python3
"""Generate a rigidly skinned Jackal J100 glTF from Clearpath binary STLs.

The implementation intentionally uses only the Python standard library.  It
parses the transforms and dimensions from the supplied Clearpath Xacro files,
then emits a glTF 2.0 JSON document and an adjacent binary buffer.  Source STL
data is transformed into the output; the STL files themselves are not copied.
"""

from __future__ import annotations

import argparse
import ast
import hashlib
import json
import math
import struct
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Mapping, Sequence, Tuple


Vec3 = Tuple[float, float, float]
Mat3 = Tuple[Tuple[float, float, float], ...]
Mat4 = Tuple[Tuple[float, float, float, float], ...]
Triangle = Tuple[Vec3, Vec3, Vec3]

GENERATOR_NAME = "resource-aware-exploration J100 rig generator 1.0"
BONE_ORDER = (
    "CPHusky_Base",
    "CPHusky_Wheel_BL",
    "CPHusky_Wheel_BR",
    "CPHusky_Wheel_FL",
    "CPHusky_Wheel_FR",
)
PREFIX_TO_BONE = {
    "rear_left": "CPHusky_Wheel_BL",
    "rear_right": "CPHusky_Wheel_BR",
    "front_left": "CPHusky_Wheel_FL",
    "front_right": "CPHusky_Wheel_FR",
}
BONE_TO_ROLE = {
    "CPHusky_Wheel_BL": "rear_left",
    "CPHusky_Wheel_BR": "rear_right",
    "CPHusky_Wheel_FL": "front_left",
    "CPHusky_Wheel_FR": "front_right",
}
DIMENSION_PROPERTIES = (
    "wheelbase",
    "track",
    "wheel_vertical_offset",
    "footprint_vertical_offset",
    "wheel_radius",
    "wheel_width",
    "chassis_length",
    "chassis_width",
    "chassis_height",
)

# ROS REP-103 FLU -> standard glTF right-handed Y-up:
# (x, y, z)_gltf = (x, z, -y)_ros.  UE 5.2 Interchange subsequently maps
# this to Unreal FRU (x, -y, z)_ros and converts metres to centimetres.
GLTF_FROM_ROS: Mat3 = (
    (1.0, 0.0, 0.0),
    (0.0, 0.0, 1.0),
    (0.0, -1.0, 0.0),
)


class GenerationError(ValueError):
    """Raised when an input cannot produce an unambiguous J100 asset."""


@dataclass(frozen=True)
class Transform:
    translation: Vec3
    rotation: Mat3


@dataclass(frozen=True)
class ModelSpec:
    body_visual: Transform
    wheel_visual: Transform
    wheel_joints: Mapping[str, Transform]
    dimensions: Mapping[str, float]


@dataclass(frozen=True)
class StlMesh:
    triangles: Tuple[Triangle, ...]
    sha256: str
    filename: str


def _identity3() -> Mat3:
    return ((1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0))


def _mat3_mul(left: Mat3, right: Mat3) -> Mat3:
    return tuple(
        tuple(sum(left[row][k] * right[k][col] for k in range(3)) for col in range(3))
        for row in range(3)
    )


def _mat3_vec(matrix: Mat3, vector: Vec3) -> Vec3:
    return tuple(sum(matrix[row][k] * vector[k] for k in range(3)) for row in range(3))  # type: ignore[return-value]


def _transpose3(matrix: Mat3) -> Mat3:
    return tuple(tuple(matrix[col][row] for col in range(3)) for row in range(3))


def _add3(left: Vec3, right: Vec3) -> Vec3:
    return tuple(left[i] + right[i] for i in range(3))  # type: ignore[return-value]


def _sub3(left: Vec3, right: Vec3) -> Vec3:
    return tuple(left[i] - right[i] for i in range(3))  # type: ignore[return-value]


def _cross(left: Vec3, right: Vec3) -> Vec3:
    return (
        left[1] * right[2] - left[2] * right[1],
        left[2] * right[0] - left[0] * right[2],
        left[0] * right[1] - left[1] * right[0],
    )


def _normalise(vector: Vec3) -> Vec3:
    length = math.sqrt(sum(component * component for component in vector))
    if length <= 1.0e-15:
        raise GenerationError("STL contains a degenerate triangle")
    return tuple(component / length for component in vector)  # type: ignore[return-value]


def _rpy_matrix(roll: float, pitch: float, yaw: float) -> Mat3:
    """Return the URDF fixed-axis Rz(yaw) * Ry(pitch) * Rx(roll)."""

    cr, sr = math.cos(roll), math.sin(roll)
    cp, sp = math.cos(pitch), math.sin(pitch)
    cy, sy = math.cos(yaw), math.sin(yaw)
    rx: Mat3 = ((1.0, 0.0, 0.0), (0.0, cr, -sr), (0.0, sr, cr))
    ry: Mat3 = ((cp, 0.0, sp), (0.0, 1.0, 0.0), (-sp, 0.0, cp))
    rz: Mat3 = ((cy, -sy, 0.0), (sy, cy, 0.0), (0.0, 0.0, 1.0))
    return _mat3_mul(rz, _mat3_mul(ry, rx))


def _compose(parent: Transform, child: Transform) -> Transform:
    """Compose local-to-parent transforms, returning parent(child(point))."""

    return Transform(
        _add3(parent.translation, _mat3_vec(parent.rotation, child.translation)),
        _mat3_mul(parent.rotation, child.rotation),
    )


def _apply(transform: Transform, point: Vec3) -> Vec3:
    return _add3(transform.translation, _mat3_vec(transform.rotation, point))


def _map_joint_to_gltf(transform: Transform) -> Transform:
    # A joint rotation is a change of basis, unlike a baked mesh point.  C R C^-1
    # therefore preserves the same physical rotation in glTF coordinates.
    basis_inverse = _transpose3(GLTF_FROM_ROS)
    return Transform(
        _mat3_vec(GLTF_FROM_ROS, transform.translation),
        _mat3_mul(GLTF_FROM_ROS, _mat3_mul(transform.rotation, basis_inverse)),
    )


def _matrix4(transform: Transform) -> Mat4:
    r, t = transform.rotation, transform.translation
    return (
        (r[0][0], r[0][1], r[0][2], t[0]),
        (r[1][0], r[1][1], r[1][2], t[1]),
        (r[2][0], r[2][1], r[2][2], t[2]),
        (0.0, 0.0, 0.0, 1.0),
    )


def _inverse_rigid(transform: Transform) -> Mat4:
    inverse_rotation = _transpose3(transform.rotation)
    inverse_translation = tuple(
        -component for component in _mat3_vec(inverse_rotation, transform.translation)
    )
    return _matrix4(Transform(inverse_translation, inverse_rotation))  # type: ignore[arg-type]


def _column_major(matrix: Mat4) -> Tuple[float, ...]:
    return tuple(matrix[row][col] for col in range(4) for row in range(4))


def _matrix_to_quaternion(matrix: Mat3) -> Tuple[float, float, float, float]:
    """Convert an orthonormal rotation matrix to glTF's (x, y, z, w)."""

    trace = matrix[0][0] + matrix[1][1] + matrix[2][2]
    if trace > 0.0:
        s = math.sqrt(trace + 1.0) * 2.0
        x = (matrix[2][1] - matrix[1][2]) / s
        y = (matrix[0][2] - matrix[2][0]) / s
        z = (matrix[1][0] - matrix[0][1]) / s
        w = 0.25 * s
    elif matrix[0][0] > matrix[1][1] and matrix[0][0] > matrix[2][2]:
        s = math.sqrt(1.0 + matrix[0][0] - matrix[1][1] - matrix[2][2]) * 2.0
        x = 0.25 * s
        y = (matrix[0][1] + matrix[1][0]) / s
        z = (matrix[0][2] + matrix[2][0]) / s
        w = (matrix[2][1] - matrix[1][2]) / s
    elif matrix[1][1] > matrix[2][2]:
        s = math.sqrt(1.0 + matrix[1][1] - matrix[0][0] - matrix[2][2]) * 2.0
        x = (matrix[0][1] + matrix[1][0]) / s
        y = 0.25 * s
        z = (matrix[1][2] + matrix[2][1]) / s
        w = (matrix[0][2] - matrix[2][0]) / s
    else:
        s = math.sqrt(1.0 + matrix[2][2] - matrix[0][0] - matrix[1][1]) * 2.0
        x = (matrix[0][2] + matrix[2][0]) / s
        y = (matrix[1][2] + matrix[2][1]) / s
        z = 0.25 * s
        w = (matrix[1][0] - matrix[0][1]) / s
    quaternion = (x, y, z, w)
    length = math.sqrt(sum(component * component for component in quaternion))
    return tuple(component / length for component in quaternion)  # type: ignore[return-value]


def _quaternion_to_matrix(quaternion: Sequence[float]) -> Mat3:
    if len(quaternion) != 4:
        raise GenerationError("node rotation must be a four-component quaternion")
    x, y, z, w = (float(component) for component in quaternion)
    length = math.sqrt(x * x + y * y + z * z + w * w)
    if length <= 1.0e-15:
        raise GenerationError("node rotation quaternion has zero length")
    x, y, z, w = x / length, y / length, z / length, w / length
    return (
        (1.0 - 2.0 * (y * y + z * z), 2.0 * (x * y - z * w), 2.0 * (x * z + y * w)),
        (2.0 * (x * y + z * w), 1.0 - 2.0 * (x * x + z * z), 2.0 * (y * z - x * w)),
        (2.0 * (x * z - y * w), 2.0 * (y * z + x * w), 1.0 - 2.0 * (x * x + y * y)),
    )


def _tag_name(element: ET.Element) -> str:
    return element.tag.rsplit("}", 1)[-1]


def _safe_number(expression: str, resolve_name) -> float:
    expression = expression.strip()
    if expression.startswith("${") and expression.endswith("}"):
        expression = expression[2:-1]
    try:
        tree = ast.parse(expression, mode="eval")
    except SyntaxError as exc:
        raise GenerationError(f"unsupported Xacro numeric expression: {expression!r}") from exc

    def evaluate(node: ast.AST) -> float:
        if isinstance(node, ast.Expression):
            return evaluate(node.body)
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return float(node.value)
        if isinstance(node, ast.Name):
            return float(resolve_name(node.id))
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
            value = evaluate(node.operand)
            return value if isinstance(node.op, ast.UAdd) else -value
        if isinstance(node, ast.BinOp) and isinstance(
            node.op, (ast.Add, ast.Sub, ast.Mult, ast.Div)
        ):
            left, right = evaluate(node.left), evaluate(node.right)
            if isinstance(node.op, ast.Add):
                return left + right
            if isinstance(node.op, ast.Sub):
                return left - right
            if isinstance(node.op, ast.Mult):
                return left * right
            return left / right
        raise GenerationError(f"unsupported Xacro numeric expression: {expression!r}")

    value = evaluate(tree)
    if not math.isfinite(value):
        raise GenerationError(f"non-finite Xacro numeric expression: {expression!r}")
    return value


def _parse_vector(text: str, resolve_name) -> Vec3:
    parts = text.split()
    if len(parts) != 3:
        raise GenerationError(f"expected three values in Xacro vector, got {text!r}")
    return tuple(_safe_number(part, resolve_name) for part in parts)  # type: ignore[return-value]


def _origin(parent: ET.Element, resolve_name) -> Transform:
    origin = next((child for child in parent if _tag_name(child) == "origin"), None)
    if origin is None:
        return Transform((0.0, 0.0, 0.0), _identity3())
    xyz = _parse_vector(origin.get("xyz", "0 0 0"), resolve_name)
    rpy = _parse_vector(origin.get("rpy", "0 0 0"), resolve_name)
    return Transform(xyz, _rpy_matrix(*rpy))


def _find_element(root: ET.Element, tag: str, attribute: str, value: str) -> ET.Element:
    for element in root.iter():
        if _tag_name(element) == tag and element.get(attribute) == value:
            return element
    raise GenerationError(f"Xacro is missing {tag} with {attribute}={value!r}")


def parse_model_spec(platform_xacro: Path, wheel_xacro: Path) -> ModelSpec:
    """Parse only the numeric J100 geometry needed for the skeletal bind pose."""

    try:
        platform_root = ET.fromstring(platform_xacro.read_bytes())
        wheel_root = ET.fromstring(wheel_xacro.read_bytes())
    except (OSError, ET.ParseError) as exc:
        raise GenerationError(f"cannot parse supplied Xacro: {exc}") from exc

    raw_properties = {
        element.get("name"): element.get("value")
        for element in platform_root.iter()
        if _tag_name(element) == "property"
        and element.get("name") is not None
        and element.get("value") is not None
    }
    resolved: Dict[str, float] = {}
    resolving: set[str] = set()

    def resolve(name: str) -> float:
        if name in resolved:
            return resolved[name]
        if name in resolving:
            raise GenerationError(f"cyclic Xacro numeric property: {name}")
        if name not in raw_properties:
            raise GenerationError(f"Xacro is missing numeric property {name!r}")
        resolving.add(name)
        value = _safe_number(raw_properties[name], resolve)
        resolving.remove(name)
        resolved[name] = value
        return value

    dimensions = {name: resolve(name) for name in DIMENSION_PROPERTIES}
    if any(value <= 0.0 for name, value in dimensions.items() if name != "footprint_vertical_offset"):
        raise GenerationError("J100 dimensions must be positive")

    chassis_link = _find_element(platform_root, "link", "name", "chassis_link")
    chassis_visual = next(
        (child for child in chassis_link if _tag_name(child) == "visual"), None
    )
    if chassis_visual is None:
        raise GenerationError("chassis_link has no visual element")
    body_visual = _origin(chassis_visual, resolve)

    wheel_link = next(
        (
            element
            for element in wheel_root.iter()
            if _tag_name(element) == "link" and "wheel_link" in element.get("name", "")
        ),
        None,
    )
    if wheel_link is None:
        raise GenerationError("wheel Xacro has no wheel link")
    wheel_visual_element = next(
        (child for child in wheel_link if _tag_name(child) == "visual"), None
    )
    if wheel_visual_element is None:
        raise GenerationError("wheel link has no visual element")
    wheel_visual = _origin(wheel_visual_element, resolve)

    wheel_joints: Dict[str, Transform] = {}
    for element in platform_root.iter():
        if _tag_name(element) != "j100_wheel":
            continue
        prefix = element.get("prefix")
        if prefix in PREFIX_TO_BONE:
            wheel_joints[PREFIX_TO_BONE[prefix]] = _origin(element, resolve)
    missing = set(BONE_ORDER[1:]) - set(wheel_joints)
    if missing:
        raise GenerationError(f"platform Xacro is missing wheel joints: {sorted(missing)}")

    expected_ros = {
        "CPHusky_Wheel_BL": (-dimensions["wheelbase"] / 2.0, dimensions["track"] / 2.0, dimensions["wheel_vertical_offset"]),
        "CPHusky_Wheel_BR": (-dimensions["wheelbase"] / 2.0, -dimensions["track"] / 2.0, dimensions["wheel_vertical_offset"]),
        "CPHusky_Wheel_FL": (dimensions["wheelbase"] / 2.0, dimensions["track"] / 2.0, dimensions["wheel_vertical_offset"]),
        "CPHusky_Wheel_FR": (dimensions["wheelbase"] / 2.0, -dimensions["track"] / 2.0, dimensions["wheel_vertical_offset"]),
    }
    for bone, expected in expected_ros.items():
        actual = wheel_joints[bone].translation
        if any(abs(actual[i] - expected[i]) > 1.0e-9 for i in range(3)):
            raise GenerationError(
                f"wheel joint {bone} does not match wheelbase/track/offset properties"
            )

    return ModelSpec(body_visual, wheel_visual, wheel_joints, dimensions)


def read_binary_stl(path: Path) -> StlMesh:
    """Read a strict binary STL and reject ambiguous or malformed input."""

    try:
        data = path.read_bytes()
    except OSError as exc:
        raise GenerationError(f"cannot read STL {path}: {exc}") from exc
    if len(data) < 84:
        raise GenerationError(f"binary STL is too short: {path}")
    triangle_count = struct.unpack_from("<I", data, 80)[0]
    expected_size = 84 + triangle_count * 50
    if len(data) != expected_size:
        raise GenerationError(
            f"binary STL size/count mismatch for {path}: expected {expected_size}, got {len(data)}"
        )
    if triangle_count == 0:
        raise GenerationError(f"binary STL has no triangles: {path}")

    triangles: List[Triangle] = []
    for index in range(triangle_count):
        values = struct.unpack_from("<12fH", data, 84 + index * 50)
        vertices = tuple(
            tuple(float(values[offset + axis]) for axis in range(3))
            for offset in (3, 6, 9)
        )
        if not all(math.isfinite(component) for vertex in vertices for component in vertex):
            raise GenerationError(f"binary STL contains non-finite coordinates: {path}")
        triangles.append(vertices)  # type: ignore[arg-type]
    return StlMesh(tuple(triangles), hashlib.sha256(data).hexdigest(), path.name)


def _transform_triangles(mesh: StlMesh, ros_transform: Transform) -> Tuple[List[Vec3], List[Vec3]]:
    # Bake the full URDF transform, then rotate into standard glTF coordinates.
    transform = _compose(Transform((0.0, 0.0, 0.0), GLTF_FROM_ROS), ros_transform)
    positions: List[Vec3] = []
    normals: List[Vec3] = []
    for triangle in mesh.triangles:
        transformed = tuple(_apply(transform, vertex) for vertex in triangle)
        normal = _normalise(
            _cross(_sub3(transformed[1], transformed[0]), _sub3(transformed[2], transformed[0]))
        )
        # GLTF_FROM_ROS is a proper rotation (determinant +1), so preserve STL
        # triangle order. Unreal's Interchange conversion handles its reflection.
        positions.extend(transformed)
        normals.extend((normal, normal, normal))
    return positions, normals


class _BufferBuilder:
    COMPONENT_FORMAT = {5121: "B", 5123: "H", 5125: "I", 5126: "f"}
    TYPE_WIDTH = {"SCALAR": 1, "VEC3": 3, "VEC4": 4, "MAT4": 16}

    def __init__(self) -> None:
        self.data = bytearray()
        self.views: List[dict] = []
        self.accessors: List[dict] = []

    def add_accessor(
        self,
        values: Sequence[Sequence[float | int]],
        component_type: int,
        accessor_type: str,
        name: str,
        *,
        target: int | None = None,
        include_bounds: bool = False,
    ) -> int:
        width = self.TYPE_WIDTH[accessor_type]
        if not values or any(len(value) != width for value in values):
            raise GenerationError(f"invalid or empty accessor values for {name}")
        while len(self.data) % 4:
            self.data.append(0)
        offset = len(self.data)
        packer = struct.Struct("<" + self.COMPONENT_FORMAT[component_type] * width)
        for value in values:
            self.data.extend(packer.pack(*value))
        view = {"buffer": 0, "byteLength": len(self.data) - offset, "byteOffset": offset, "name": name}
        if target is not None:
            view["target"] = target
        view_index = len(self.views)
        self.views.append(view)
        accessor = {
            "bufferView": view_index,
            "byteOffset": 0,
            "componentType": component_type,
            "count": len(values),
            "type": accessor_type,
            "name": name,
        }
        if include_bounds:
            accessor["min"] = [min(float(value[i]) for value in values) for i in range(width)]
            accessor["max"] = [max(float(value[i]) for value in values) for i in range(width)]
        accessor_index = len(self.accessors)
        self.accessors.append(accessor)
        return accessor_index


def _make_primitive(
    builder: _BufferBuilder,
    name: str,
    positions: List[Vec3],
    normals: List[Vec3],
    joint_index: int,
    material_index: int,
    source_filename: str,
) -> dict:
    vertex_count = len(positions)
    if vertex_count != len(normals) or vertex_count % 3:
        raise GenerationError(f"invalid transformed geometry for {name}")
    index_component = 5123 if vertex_count <= 65535 else 5125
    position_accessor = builder.add_accessor(
        positions, 5126, "VEC3", f"{name}_POSITION", target=34962, include_bounds=True
    )
    normal_accessor = builder.add_accessor(
        normals, 5126, "VEC3", f"{name}_NORMAL", target=34962
    )
    joints = [(joint_index, 0, 0, 0)] * vertex_count
    weights = [(1.0, 0.0, 0.0, 0.0)] * vertex_count
    joint_accessor = builder.add_accessor(
        joints, 5121, "VEC4", f"{name}_JOINTS_0", target=34962
    )
    weight_accessor = builder.add_accessor(
        weights, 5126, "VEC4", f"{name}_WEIGHTS_0", target=34962
    )
    index_accessor = builder.add_accessor(
        [(index,) for index in range(vertex_count)],
        index_component,
        "SCALAR",
        f"{name}_INDICES",
        target=34963,
        include_bounds=True,
    )
    return {
        "attributes": {
            "JOINTS_0": joint_accessor,
            "NORMAL": normal_accessor,
            "POSITION": position_accessor,
            "WEIGHTS_0": weight_accessor,
        },
        "indices": index_accessor,
        "material": material_index,
        "mode": 4,
        "extras": {
            "rigidJoint": BONE_ORDER[joint_index],
            "sourceMesh": source_filename,
            "urdfRole": name,
        },
    }


def build_gltf(
    base_mesh: StlMesh,
    wheel_mesh: StlMesh,
    spec: ModelSpec,
    binary_uri: str,
    platform_xacro: Path,
    wheel_xacro: Path,
) -> Tuple[dict, bytes]:
    """Build a complete J100 glTF document and its binary buffer."""

    builder = _BufferBuilder()
    parts: List[Tuple[str, StlMesh, Transform, int, int]] = [
        ("body", base_mesh, spec.body_visual, 0, 0)
    ]
    gltf_joint_transforms: Dict[str, Transform] = {}
    for joint_index, bone in enumerate(BONE_ORDER[1:], start=1):
        joint = spec.wheel_joints[bone]
        parts.append((BONE_TO_ROLE[bone], wheel_mesh, _compose(joint, spec.wheel_visual), joint_index, 1))
        gltf_joint_transforms[bone] = _map_joint_to_gltf(joint)

    primitives = []
    for name, mesh, transform, joint_index, material_index in parts:
        positions, normals = _transform_triangles(mesh, transform)
        primitives.append(
            _make_primitive(
                builder,
                name,
                positions,
                normals,
                joint_index,
                material_index,
                mesh.filename,
            )
        )

    inverse_bind_matrices = [_column_major(_matrix4(Transform((0.0, 0.0, 0.0), _identity3())))]
    inverse_bind_matrices.extend(
        _column_major(_inverse_rigid(gltf_joint_transforms[bone])) for bone in BONE_ORDER[1:]
    )
    inverse_bind_accessor = builder.add_accessor(
        inverse_bind_matrices,
        5126,
        "MAT4",
        "J100_INVERSE_BIND_MATRICES",
    )

    nodes: List[dict] = [{"name": BONE_ORDER[0], "children": [1, 2, 3, 4]}]
    wheel_centres = {}
    for bone in BONE_ORDER[1:]:
        transform = gltf_joint_transforms[bone]
        node = {"name": bone, "translation": list(transform.translation)}
        quaternion = _matrix_to_quaternion(transform.rotation)
        if any(abs(quaternion[i]) > 1.0e-12 for i in range(3)) or abs(quaternion[3] - 1.0) > 1.0e-12:
            node["rotation"] = list(quaternion)
        nodes.append(node)
        wheel_centres[BONE_TO_ROLE[bone]] = list(transform.translation)
    nodes.append({"name": "Jackal_J100_SkinnedMesh", "mesh": 0, "skin": 0})

    platform_bytes = platform_xacro.read_bytes()
    wheel_xacro_bytes = wheel_xacro.read_bytes()
    document = {
        "asset": {"version": "2.0", "generator": GENERATOR_NAME},
        "scene": 0,
        "scenes": [{"name": "Jackal_J100", "nodes": [0, 5]}],
        "nodes": nodes,
        "skins": [
            {
                "name": "Jackal_J100_Skeleton",
                "inverseBindMatrices": inverse_bind_accessor,
                "joints": [0, 1, 2, 3, 4],
                "skeleton": 0,
            }
        ],
        "meshes": [{"name": "Jackal_J100_Rigged", "primitives": primitives}],
        "materials": [
            {
                "name": "Clearpath_Dark_Grey",
                "pbrMetallicRoughness": {
                    "baseColorFactor": [0.12, 0.14, 0.15, 1.0],
                    "metallicFactor": 0.0,
                    "roughnessFactor": 0.72,
                },
            },
            {
                "name": "Clearpath_Wheel_Black",
                "pbrMetallicRoughness": {
                    "baseColorFactor": [0.025, 0.025, 0.025, 1.0],
                    "metallicFactor": 0.0,
                    "roughnessFactor": 0.9,
                },
            },
        ],
        "buffers": [{"byteLength": len(builder.data), "uri": binary_uri}],
        "bufferViews": builder.views,
        "accessors": builder.accessors,
        "extras": {
            "j100Rig": {
                "boneOrder": list(BONE_ORDER),
                "coordinateConvention": {
                    "input": "ROS REP-103 FLU (+X forward, +Y left, +Z up), metres",
                    "output": "glTF RH Y-up: (x,y,z)=(ros_x,ros_z,-ros_y), metres",
                    "expectedUnreal": "UE FRU=(ros_x,-ros_y,ros_z), centimetres after Interchange import",
                },
                "dimensionsMeters": dict(spec.dimensions),
                "sourceLicense": "BSD (clearpath_platform_description package declaration)",
                "sourceMeshes": {
                    "body": {"file": base_mesh.filename, "sha256": base_mesh.sha256},
                    "wheel": {"file": wheel_mesh.filename, "sha256": wheel_mesh.sha256},
                },
                "sourceXacros": {
                    "platform": {
                        "file": platform_xacro.name,
                        "sha256": hashlib.sha256(platform_bytes).hexdigest(),
                    },
                    "wheel": {
                        "file": wheel_xacro.name,
                        "sha256": hashlib.sha256(wheel_xacro_bytes).hexdigest(),
                    },
                },
                "wheelCentersGltfMeters": wheel_centres,
            }
        },
    }
    binary = bytes(builder.data)
    validate_j100_document(document, binary)
    return document, binary


_DECODE_FORMAT = {5121: ("B", 1), 5123: ("H", 2), 5125: ("I", 4), 5126: ("f", 4)}
_DECODE_WIDTH = {"SCALAR": 1, "VEC3": 3, "VEC4": 4, "MAT4": 16}


def decode_accessor(document: Mapping, binary: bytes, accessor_index: int) -> List[Tuple[float | int, ...]]:
    """Decode a non-sparse accessor; public for validation and unit tests."""

    try:
        accessor = document["accessors"][accessor_index]
        view = document["bufferViews"][accessor["bufferView"]]
        component_format, component_size = _DECODE_FORMAT[accessor["componentType"]]
        width = _DECODE_WIDTH[accessor["type"]]
        count = accessor["count"]
    except (KeyError, IndexError, TypeError) as exc:
        raise GenerationError(f"invalid accessor {accessor_index}") from exc
    if count < 0 or accessor.get("sparse") is not None:
        raise GenerationError(f"unsupported accessor {accessor_index}")
    item_size = component_size * width
    stride = view.get("byteStride", item_size)
    if stride < item_size:
        raise GenerationError(f"invalid byte stride in accessor {accessor_index}")
    start = view.get("byteOffset", 0) + accessor.get("byteOffset", 0)
    if count:
        end = start + stride * (count - 1) + item_size
    else:
        end = start
    view_end = view.get("byteOffset", 0) + view["byteLength"]
    if start < 0 or end > view_end or end > len(binary):
        raise GenerationError(f"accessor {accessor_index} is outside its buffer view")
    unpacker = struct.Struct("<" + component_format * width)
    return [unpacker.unpack_from(binary, start + index * stride) for index in range(count)]


def _close_sequence(actual: Sequence[float], expected: Sequence[float], tolerance: float = 1.0e-6) -> bool:
    return len(actual) == len(expected) and all(
        abs(float(actual[i]) - float(expected[i])) <= tolerance for i in range(len(actual))
    )


def validate_j100_document(document: Mapping, binary: bytes) -> dict:
    """Validate the generated contract needed by UE/HERCULES."""

    def require(condition: bool, message: str) -> None:
        if not condition:
            raise GenerationError(message)

    require(document.get("asset", {}).get("version") == "2.0", "asset is not glTF 2.0")
    buffers = document.get("buffers", [])
    require(len(buffers) == 1, "asset must have one external binary buffer")
    require(buffers[0].get("byteLength") == len(binary), "binary buffer length mismatch")
    nodes = document.get("nodes", [])
    require(len(nodes) == 6, "asset must have five bones and one mesh node")
    require(tuple(node.get("name") for node in nodes[:5]) == BONE_ORDER, "bone names/order mismatch")
    require(nodes[0].get("children") == [1, 2, 3, 4], "wheel bones must be root children")
    require(nodes[5].get("mesh") == 0 and nodes[5].get("skin") == 0, "mesh node is not skinned")
    skins = document.get("skins", [])
    require(len(skins) == 1, "asset must have one skin")
    require(skins[0].get("joints") == [0, 1, 2, 3, 4], "skin joint order mismatch")
    require(skins[0].get("skeleton") == 0, "CPHusky_Base must be skeleton root")
    bind_matrices = decode_accessor(document, binary, skins[0]["inverseBindMatrices"])
    require(len(bind_matrices) == 5, "inverse bind matrix count mismatch")
    for node_index, bind_matrix in enumerate(bind_matrices):
        translation = tuple(float(value) for value in nodes[node_index].get("translation", (0.0, 0.0, 0.0)))
        require(len(translation) == 3, f"invalid bone translation at node {node_index}")
        rotation = _quaternion_to_matrix(nodes[node_index].get("rotation", (0.0, 0.0, 0.0, 1.0)))
        expected_bind = _column_major(_inverse_rigid(Transform(translation, rotation)))  # type: ignore[arg-type]
        require(_close_sequence(bind_matrix, expected_bind), f"inverse bind matrix mismatch at node {node_index}")

    primitives = document.get("meshes", [{}])[0].get("primitives", [])
    expected_roles = ("body", "rear_left", "rear_right", "front_left", "front_right")
    require(len(primitives) == len(expected_roles), "asset must have body plus four wheel primitives")
    total_vertices = 0
    for joint_index, (primitive, role) in enumerate(zip(primitives, expected_roles)):
        require(primitive.get("mode") == 4, f"{role} is not a triangle primitive")
        require(primitive.get("extras", {}).get("urdfRole") == role, f"primitive role mismatch for {role}")
        attributes = primitive.get("attributes", {})
        require(set(attributes) == {"POSITION", "NORMAL", "JOINTS_0", "WEIGHTS_0"}, f"attribute mismatch for {role}")
        positions = decode_accessor(document, binary, attributes["POSITION"])
        normals = decode_accessor(document, binary, attributes["NORMAL"])
        joints = decode_accessor(document, binary, attributes["JOINTS_0"])
        weights = decode_accessor(document, binary, attributes["WEIGHTS_0"])
        indices = decode_accessor(document, binary, primitive["indices"])
        count = len(positions)
        require(count > 0 and count % 3 == 0, f"invalid vertex count for {role}")
        require(len(normals) == len(joints) == len(weights) == len(indices) == count, f"accessor count mismatch for {role}")
        require(all(tuple(value) == (joint_index, 0, 0, 0) for value in joints), f"non-rigid joints for {role}")
        require(all(_close_sequence(value, (1.0, 0.0, 0.0, 0.0)) for value in weights), f"non-rigid weights for {role}")
        require(all(value[0] == index for index, value in enumerate(indices)), f"indices are not deterministic for {role}")
        require(all(abs(math.sqrt(sum(float(c) * float(c) for c in normal)) - 1.0) < 1.0e-5 for normal in normals), f"invalid normals for {role}")
        position_accessor = document["accessors"][attributes["POSITION"]]
        actual_min = [min(float(value[axis]) for value in positions) for axis in range(3)]
        actual_max = [max(float(value[axis]) for value in positions) for axis in range(3)]
        require(_close_sequence(position_accessor.get("min", []), actual_min), f"minimum bounds mismatch for {role}")
        require(_close_sequence(position_accessor.get("max", []), actual_max), f"maximum bounds mismatch for {role}")
        total_vertices += count

    rig = document.get("extras", {}).get("j100Rig", {})
    require(tuple(rig.get("boneOrder", [])) == BONE_ORDER, "rig metadata bone order mismatch")
    centres = rig.get("wheelCentersGltfMeters", {})
    dimensions = rig.get("dimensionsMeters", {})
    try:
        half_wheelbase = float(dimensions["wheelbase"]) / 2.0
        half_track = float(dimensions["track"]) / 2.0
        wheel_height = float(dimensions["wheel_vertical_offset"])
    except (KeyError, TypeError, ValueError) as exc:
        raise GenerationError("rig metadata is missing J100 wheel dimensions") from exc
    expected_centres = {
        "rear_left": (-half_wheelbase, wheel_height, -half_track),
        "rear_right": (-half_wheelbase, wheel_height, half_track),
        "front_left": (half_wheelbase, wheel_height, -half_track),
        "front_right": (half_wheelbase, wheel_height, half_track),
    }
    for node_index, bone in enumerate(BONE_ORDER[1:], start=1):
        role = BONE_TO_ROLE[bone]
        require(_close_sequence(centres.get(role, []), expected_centres[role]), f"metadata wheel centre mismatch for {role}")
        require(_close_sequence(nodes[node_index].get("translation", []), expected_centres[role]), f"wheel centre mismatch for {role}")

    return {
        "bones": len(BONE_ORDER),
        "primitives": len(primitives),
        "triangles": total_vertices // 3,
        "vertices": total_vertices,
    }


def validate_gltf_files(gltf_path: Path) -> dict:
    try:
        document = json.loads(gltf_path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise GenerationError(f"cannot read glTF {gltf_path}: {exc}") from exc
    try:
        uri = document["buffers"][0]["uri"]
    except (KeyError, IndexError, TypeError) as exc:
        raise GenerationError("glTF has no external binary buffer URI") from exc
    if not isinstance(uri, str) or Path(uri).name != uri:
        raise GenerationError("binary buffer URI must be an adjacent filename")
    binary_path = gltf_path.parent / uri
    try:
        binary = binary_path.read_bytes()
    except OSError as exc:
        raise GenerationError(f"cannot read binary buffer {binary_path}: {exc}") from exc
    return validate_j100_document(document, binary)


def generate_j100_asset(
    base_stl: Path,
    wheel_stl: Path,
    platform_xacro: Path,
    wheel_xacro: Path,
    output: Path,
) -> dict:
    if output.suffix.lower() != ".gltf":
        raise GenerationError("--output must end in .gltf")
    if not output.name or output.name in {".gltf", "..gltf"}:
        raise GenerationError("--output must have a non-empty filename stem")
    spec = parse_model_spec(platform_xacro, wheel_xacro)
    base_mesh = read_binary_stl(base_stl)
    wheel_mesh = read_binary_stl(wheel_stl)
    binary_path = output.with_suffix(".bin")
    document, binary = build_gltf(
        base_mesh, wheel_mesh, spec, binary_path.name, platform_xacro, wheel_xacro
    )
    output.parent.mkdir(parents=True, exist_ok=True)
    binary_path.write_bytes(binary)
    output.write_text(
        json.dumps(document, indent=2, sort_keys=True, allow_nan=False) + "\n",
        encoding="utf-8",
    )
    return validate_gltf_files(output)


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-stl", required=True, type=Path, help="explicit path to j100_base.stl")
    parser.add_argument("--wheel-stl", required=True, type=Path, help="explicit path to j100_wheel.stl")
    parser.add_argument("--platform-xacro", required=True, type=Path, help="explicit path to j100.urdf.xacro")
    parser.add_argument("--wheel-xacro", required=True, type=Path, help="explicit path to wheel.urdf.xacro")
    parser.add_argument("--output", required=True, type=Path, help="output .gltf path; an adjacent .bin is also written")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    try:
        summary = generate_j100_asset(
            args.base_stl,
            args.wheel_stl,
            args.platform_xacro,
            args.wheel_xacro,
            args.output,
        )
    except GenerationError as exc:
        raise SystemExit(f"error: {exc}") from exc
    print(
        f"generated {args.output} and {args.output.with_suffix('.bin')} "
        f"({summary['bones']} bones, {summary['triangles']} triangles)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
