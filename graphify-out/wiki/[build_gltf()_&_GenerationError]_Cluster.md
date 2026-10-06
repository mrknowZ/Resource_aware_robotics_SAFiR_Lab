# [build_gltf() & GenerationError] Cluster

> 72 nodes · cohesion 0.06

## Key Concepts

- [generate_j100_gltf.py](file:///home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/generate_j100_gltf.py#L1) (39 connections)
- [build_gltf()](file:///home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/generate_j100_gltf.py#L546) (17 connections)
- [GenerationError](file:///home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/generate_j100_gltf.py#L71) (17 connections)
- [validate_j100_document()](file:///home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/generate_j100_gltf.py#L713) (14 connections)
- [GeneratorFixture](file:///home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/tests/test_generate_j100_gltf.py#L100) (11 connections)
- [_compose()](file:///home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/generate_j100_gltf.py#L150) (8 connections)
- [generate_j100_asset()](file:///home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/generate_j100_gltf.py#L818) (8 connections)
- [parse_model_spec()](file:///home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/generate_j100_gltf.py#L308) (8 connections)
- [Transform](file:///home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/generate_j100_gltf.py#L76) (8 connections)
- [_transform_triangles()](file:///home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/generate_j100_gltf.py#L427) (8 connections)
- [_inverse_rigid()](file:///home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/generate_j100_gltf.py#L183) (7 connections)
- [_origin()](file:///home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/generate_j100_gltf.py#L292) (7 connections)
- [read_binary_stl()](file:///home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/generate_j100_gltf.py#L396) (7 connections)
- [validate_gltf_files()](file:///home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/generate_j100_gltf.py#L799) (7 connections)
- [_map_joint_to_gltf()](file:///home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/generate_j100_gltf.py#L163) (6 connections)
- [.generate()](file:///home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/tests/test_generate_j100_gltf.py#L116) (6 connections)
- [decode_accessor()](file:///home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/generate_j100_gltf.py#L678) (5 connections)
- [_mat3_vec()](file:///home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/generate_j100_gltf.py#L107) (5 connections)
- [unreal_create_rough_demo.py](file:///home/holetown/resource_aware_exploration/simulation/hercules/uav_husky/tools/unreal_create_rough_demo.py#L1) (5 connections)
- [create_map()](file:///home/holetown/resource_aware_exploration/simulation/hercules/uav_husky/tools/unreal_create_rough_demo.py#L45) (5 connections)
- [require()](file:///home/holetown/resource_aware_exploration/simulation/hercules/uav_husky/tools/unreal_create_rough_demo.py#L19) (5 connections)
- [_apply()](file:///home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/generate_j100_gltf.py#L159) (4 connections)
- [_BufferBuilder](file:///home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/generate_j100_gltf.py#L444) (4 connections)
- [.add_accessor()](file:///home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/generate_j100_gltf.py#L453) (4 connections)
- [_find_element()](file:///home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/generate_j100_gltf.py#L301) (4 connections)
- *... and 47 more nodes in this community*

## Class Diagram

```mermaid
classDiagram
    class _BufferBuilder {
        +generate_j100_gltf.py()
        +.__init__()
        +.add_accessor()
    }
    class GenerationError {
        +generate_j100_gltf.py()
    }
    class ModelSpec {
        +generate_j100_gltf.py()
    }
    class StlMesh {
        +generate_j100_gltf.py()
    }
    class Transform {
        +generate_j100_gltf.py()
    }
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
    GenerationError --> GeneratorFixture
    GeneratorFixture --> GenerationError
```

## Relationships

- No strong cross-community connections detected

## Source Files

- [/home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/generate_j100_gltf.py](file:///home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/generate_j100_gltf.py)
- [/home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/tests/test_generate_j100_gltf.py](file:///home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/tests/test_generate_j100_gltf.py)
- [/home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/validate_j100_gltf.py](file:///home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/validate_j100_gltf.py)
- [/home/holetown/resource_aware_exploration/simulation/hercules/uav_husky/tools/unreal_create_rough_demo.py](file:///home/holetown/resource_aware_exploration/simulation/hercules/uav_husky/tools/unreal_create_rough_demo.py)

## Audit Trail

- EXTRACTED: 309 (93%)
- INFERRED: 24 (7%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*
