from __future__ import annotations

import json
import math
import struct
import sys
import tempfile
import unittest
from pathlib import Path


MODULE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(MODULE_DIR))

from generate_j100_gltf import (  # noqa: E402
    BONE_ORDER,
    GenerationError,
    decode_accessor,
    generate_j100_asset,
    read_binary_stl,
    validate_gltf_files,
    validate_j100_document,
)


PLATFORM_XACRO = """<?xml version="1.0"?>
<robot name="j100" xmlns:xacro="http://www.ros.org/wiki/xacro">
  <xacro:property name="PI" value="3.1415926535897931" />
  <xacro:property name="wheelbase" value="0.262" />
  <xacro:property name="track" value="0.37559" />
  <xacro:property name="wheel_vertical_offset" value="0.0345" />
  <xacro:property name="footprint_vertical_offset" value="-0.0655" />
  <xacro:property name="wheel_radius" value="0.098" />
  <xacro:property name="wheel_width" value="0.040" />
  <xacro:property name="chassis_length" value="0.420" />
  <xacro:property name="chassis_width" value="0.310" />
  <xacro:property name="chassis_height" value="0.184" />
  <xacro:macro name="j100" params="wheel:='default'">
    <xacro:j100_wheel prefix="front_left">
      <origin xyz="${wheelbase/2} ${track/2} ${wheel_vertical_offset}" rpy="0 0 0" />
    </xacro:j100_wheel>
    <xacro:j100_wheel prefix="front_right">
      <origin xyz="${wheelbase/2} ${-track/2} ${wheel_vertical_offset}" rpy="0 0 0" />
    </xacro:j100_wheel>
    <xacro:j100_wheel prefix="rear_left">
      <origin xyz="${-wheelbase/2} ${track/2} ${wheel_vertical_offset}" rpy="0 0 0" />
    </xacro:j100_wheel>
    <xacro:j100_wheel prefix="rear_right">
      <origin xyz="${-wheelbase/2} ${-track/2} ${wheel_vertical_offset}" rpy="0 0 0" />
    </xacro:j100_wheel>
    <link name="chassis_link">
      <visual>
        <origin xyz="0 0 ${footprint_vertical_offset}" rpy="${PI/2} 0 ${PI/2}" />
      </visual>
    </link>
  </xacro:macro>
</robot>
"""

WHEEL_XACRO = """<?xml version="1.0"?>
<robot name="j100_wheel" xmlns:xacro="http://www.ros.org/wiki/xacro">
  <xacro:macro name="j100_wheel" params="prefix *joint_pose">
    <link name="${prefix}_wheel_link">
      <visual><origin xyz="0 0 0" rpy="${PI/2} 0 0" /></visual>
    </link>
  </xacro:macro>
</robot>
"""

TETRAHEDRON = (
    ((0.0, 0.0, 0.0), (1.0, 0.0, 0.0), (0.0, 1.0, 0.0)),
    ((0.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0)),
    ((0.0, 0.0, 0.0), (0.0, 0.0, 1.0), (1.0, 0.0, 0.0)),
    ((1.0, 0.0, 0.0), (0.0, 0.0, 1.0), (0.0, 1.0, 0.0)),
)


def _normal(triangle):
    a, b, c = triangle
    u = tuple(b[i] - a[i] for i in range(3))
    v = tuple(c[i] - a[i] for i in range(3))
    cross = (
        u[1] * v[2] - u[2] * v[1],
        u[2] * v[0] - u[0] * v[2],
        u[0] * v[1] - u[1] * v[0],
    )
    length = math.sqrt(sum(value * value for value in cross))
    return tuple(value / length for value in cross)


def _write_binary_stl(path: Path, triangles=TETRAHEDRON) -> None:
    payload = bytearray(b"unit-test".ljust(80, b"\0"))
    payload.extend(struct.pack("<I", len(triangles)))
    for triangle in triangles:
        flat_vertices = tuple(component for vertex in triangle for component in vertex)
        payload.extend(struct.pack("<12fH", *_normal(triangle), *flat_vertices, 0))
    path.write_bytes(payload)


class GeneratorFixture(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary_directory.name)
        self.base_stl = self.root / "j100_base.stl"
        self.wheel_stl = self.root / "j100_wheel.stl"
        self.platform_xacro = self.root / "j100.urdf.xacro"
        self.wheel_xacro = self.root / "wheel.urdf.xacro"
        _write_binary_stl(self.base_stl)
        _write_binary_stl(self.wheel_stl)
        self.platform_xacro.write_text(PLATFORM_XACRO, encoding="utf-8")
        self.wheel_xacro.write_text(WHEEL_XACRO, encoding="utf-8")

    def tearDown(self) -> None:
        self.temporary_directory.cleanup()

    def generate(self, directory: str = "first") -> Path:
        output = self.root / directory / "jackal_j100.gltf"
        summary = generate_j100_asset(
            self.base_stl,
            self.wheel_stl,
            self.platform_xacro,
            self.wheel_xacro,
            output,
        )
        self.assertEqual(summary["bones"], 5)
        self.assertEqual(summary["primitives"], 5)
        self.assertEqual(summary["triangles"], 20)
        return output

    def test_output_is_deterministic_and_self_validating(self) -> None:
        first = self.generate("first")
        second = self.generate("second")
        self.assertEqual(first.read_bytes(), second.read_bytes())
        self.assertEqual(first.with_suffix(".bin").read_bytes(), second.with_suffix(".bin").read_bytes())
        self.assertEqual(validate_gltf_files(first)["vertices"], 60)

        document = json.loads(first.read_text(encoding="utf-8"))
        self.assertEqual(tuple(node["name"] for node in document["nodes"][:5]), BONE_ORDER)
        self.assertEqual(document["skins"][0]["joints"], [0, 1, 2, 3, 4])
        self.assertEqual(
            document["extras"]["j100Rig"]["dimensionsMeters"]["wheelbase"], 0.262
        )

    def test_urdf_then_ros_to_gltf_coordinate_transform(self) -> None:
        output = self.generate()
        document = json.loads(output.read_text(encoding="utf-8"))
        binary = output.with_suffix(".bin").read_bytes()
        primitives = document["meshes"][0]["primitives"]

        body_positions = decode_accessor(
            document, binary, primitives[0]["attributes"]["POSITION"]
        )
        expected_body = (
            (0.0, -0.0655, 0.0),
            (0.0, -0.0655, -1.0),
            (0.0, 0.9345, 0.0),
        )
        for actual, expected in zip(body_positions[:3], expected_body):
            self.assertSequenceAlmostEqual(actual, expected)

        expected_centres = {
            "rear_left": (-0.131, 0.0345, -0.187795),
            "rear_right": (-0.131, 0.0345, 0.187795),
            "front_left": (0.131, 0.0345, -0.187795),
            "front_right": (0.131, 0.0345, 0.187795),
        }
        for primitive in primitives[1:]:
            role = primitive["extras"]["urdfRole"]
            positions = decode_accessor(
                document, binary, primitive["attributes"]["POSITION"]
            )
            self.assertSequenceAlmostEqual(positions[0], expected_centres[role])

    def assertSequenceAlmostEqual(self, actual, expected) -> None:
        self.assertEqual(len(actual), len(expected))
        for actual_value, expected_value in zip(actual, expected):
            self.assertAlmostEqual(actual_value, expected_value, places=6)

    def test_validator_rejects_wrong_bone_contract(self) -> None:
        output = self.generate()
        document = json.loads(output.read_text(encoding="utf-8"))
        binary = output.with_suffix(".bin").read_bytes()
        document["nodes"][1]["name"] = "wrong_wheel_bone"
        with self.assertRaisesRegex(GenerationError, "bone names/order"):
            validate_j100_document(document, binary)

    def test_validator_rejects_wrong_inverse_bind_matrix(self) -> None:
        output = self.generate()
        document = json.loads(output.read_text(encoding="utf-8"))
        binary = bytearray(output.with_suffix(".bin").read_bytes())
        accessor = document["accessors"][document["skins"][0]["inverseBindMatrices"]]
        view = document["bufferViews"][accessor["bufferView"]]
        offset = view.get("byteOffset", 0) + accessor.get("byteOffset", 0)
        struct.pack_into("<f", binary, offset, 2.0)
        with self.assertRaisesRegex(GenerationError, "inverse bind matrix"):
            validate_j100_document(document, bytes(binary))

    def test_binary_stl_reader_rejects_count_mismatch(self) -> None:
        broken = self.root / "broken.stl"
        broken.write_bytes(b"binary".ljust(80, b"\0") + struct.pack("<I", 1))
        with self.assertRaisesRegex(GenerationError, "size/count mismatch"):
            read_binary_stl(broken)


if __name__ == "__main__":
    unittest.main()
