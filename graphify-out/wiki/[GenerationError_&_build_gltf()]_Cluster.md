# [GenerationError & build_gltf()] Cluster

> 54 nodes · cohesion 0.09

## Key Concepts

- [generate_j100_gltf.py](file:///home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/generate_j100_gltf.py#L1) (39 connections)
- [GenerationError](file:///home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/generate_j100_gltf.py#L71) (17 connections)
- [build_gltf()](file:///home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/generate_j100_gltf.py#L546) (16 connections)
- [validate_j100_document()](file:///home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/generate_j100_gltf.py#L713) (14 connections)
- [_compose()](file:///home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/generate_j100_gltf.py#L150) (8 connections)
- [generate_j100_asset()](file:///home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/generate_j100_gltf.py#L818) (8 connections)
- [parse_model_spec()](file:///home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/generate_j100_gltf.py#L308) (8 connections)
- [Transform](file:///home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/generate_j100_gltf.py#L76) (8 connections)
- [_transform_triangles()](file:///home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/generate_j100_gltf.py#L427) (8 connections)
- [_inverse_rigid()](file:///home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/generate_j100_gltf.py#L183) (7 connections)
- [_origin()](file:///home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/generate_j100_gltf.py#L292) (7 connections)
- [_map_joint_to_gltf()](file:///home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/generate_j100_gltf.py#L163) (6 connections)
- [read_binary_stl()](file:///home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/generate_j100_gltf.py#L396) (6 connections)
- [validate_gltf_files()](file:///home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/generate_j100_gltf.py#L799) (6 connections)
- [decode_accessor()](file:///home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/generate_j100_gltf.py#L678) (5 connections)
- [_mat3_vec()](file:///home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/generate_j100_gltf.py#L107) (5 connections)
- [_apply()](file:///home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/generate_j100_gltf.py#L159) (4 connections)
- [_BufferBuilder](file:///home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/generate_j100_gltf.py#L444) (4 connections)
- [.add_accessor()](file:///home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/generate_j100_gltf.py#L453) (4 connections)
- [_find_element()](file:///home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/generate_j100_gltf.py#L301) (4 connections)
- [_make_primitive()](file:///home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/generate_j100_gltf.py#L493) (4 connections)
- [_mat3_mul()](file:///home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/generate_j100_gltf.py#L100) (4 connections)
- [_parse_vector()](file:///home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/generate_j100_gltf.py#L285) (4 connections)
- [_rpy_matrix()](file:///home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/generate_j100_gltf.py#L138) (4 connections)
- [_tag_name()](file:///home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/generate_j100_gltf.py#L243) (4 connections)
- *... and 29 more nodes in this community*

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
```

## Relationships

- No strong cross-community connections detected

## Source Files

- [/home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/generate_j100_gltf.py](file:///home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/generate_j100_gltf.py)
- [/home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/tests/test_generate_j100_gltf.py](file:///home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/tests/test_generate_j100_gltf.py)
- [/home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/validate_j100_gltf.py](file:///home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/validate_j100_gltf.py)

## Audit Trail

- EXTRACTED: 250 (96%)
- INFERRED: 11 (4%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*