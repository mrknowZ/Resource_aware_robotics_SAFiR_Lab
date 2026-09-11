# [GeneratorFixture & _write_binary_stl()] Cluster

> 12 nodes · cohesion 0.27

## Key Concepts

- [GeneratorFixture](file:///home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/tests/test_generate_j100_gltf.py#L100) (11 connections)
- [.generate()](file:///home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/tests/test_generate_j100_gltf.py#L116) (6 connections)
- [.test_urdf_then_ros_to_gltf_coordinate_transform()](file:///home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/tests/test_generate_j100_gltf.py#L144) (4 connections)
- [test_generate_j100_gltf.py](file:///home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/tests/test_generate_j100_gltf.py#L1) (3 connections)
- [.test_output_is_deterministic_and_self_validating()](file:///home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/tests/test_generate_j100_gltf.py#L130) (3 connections)
- [.test_validator_rejects_wrong_bone_contract()](file:///home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/tests/test_generate_j100_gltf.py#L179) (3 connections)
- [.test_validator_rejects_wrong_inverse_bind_matrix()](file:///home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/tests/test_generate_j100_gltf.py#L187) (3 connections)
- [_write_binary_stl()](file:///home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/tests/test_generate_j100_gltf.py#L91) (3 connections)
- [.assertSequenceAlmostEqual()](file:///home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/tests/test_generate_j100_gltf.py#L174) (2 connections)
- [.setUp()](file:///home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/tests/test_generate_j100_gltf.py#L101) (2 connections)
- [_normal()](file:///home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/tests/test_generate_j100_gltf.py#L78) (2 connections)
- [.tearDown()](file:///home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/tests/test_generate_j100_gltf.py#L113) (1 connections)

## Class Diagram

```mermaid
classDiagram
    class GeneratorFixture {
        +test_generate_j100_gltf.py()
        +.setUp()
        +.tearDown()
        +.generate()
        +.test_output_is_deterministic_and_self_validating()
        +.test_urdf_then_ros_to_gltf_coordinate_transform()
        +.assertSequenceAlmostEqual()
        +.test_validator_rejects_wrong_bone_contract()
        +.test_validator_rejects_wrong_inverse_bind_matrix()
        +.test_binary_stl_reader_rejects_count_mismatch()
    }
```

## Relationships

- No strong cross-community connections detected

## Source Files

- [/home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/tests/test_generate_j100_gltf.py](file:///home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/tests/test_generate_j100_gltf.py)

## Audit Trail

- EXTRACTED: 37 (86%)
- INFERRED: 6 (14%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*