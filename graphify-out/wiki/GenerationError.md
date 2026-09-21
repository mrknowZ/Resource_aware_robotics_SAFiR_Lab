# GenerationError

> God node · 17 connections · [/home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/generate_j100_gltf.py](file:///home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/generate_j100_gltf.py#L71)

## Call Trace Diagram

```mermaid
sequenceDiagram
    participant P0 as GenerationError
    participant P1 as validate_j100_document()
    participant P2 as build_gltf()
    participant P3 as sha256()
    participant P4 as _compose()
    participant P5 as _transform_triangles()
    participant P6 as Transform
    participant P7 as generate_j100_asset()
    participant P8 as _inverse_rigid()
    participant P9 as _map_joint_to_gltf()
    participant P10 as _BufferBuilder
    participant P11 as _make_primitive()
    participant P12 as .add_accessor()
    participant P13 as _column_major()
    participant P14 as _matrix4()
    participant P15 as _identity3()
    participant P16 as _matrix_to_quaternion()
    participant P17 as validate_gltf_files()
    participant P18 as decode_accessor()
    participant P19 as require()
    participant P20 as _quaternion_to_matrix()
    participant P21 as .test_validator_rejects_wrong_bone_contract()
    participant P22 as .test_validator_rejects_wrong_inverse_bind_matrix()
    participant P23 as _close_sequence()
    participant P24 as GeneratorFixture
    participant P25 as parse_model_spec()
    participant P26 as read_binary_stl()
    participant P27 as _safe_number()
    participant P28 as _parse_vector()
    participant P29 as _find_element()
    participant P30 as _normalise()
    P0->>+ P1: calls
    P1-->>- P0: return
    P1->>+ P2: calls
    P2-->>- P1: return
    P2->>+ P3: calls
    P3-->>- P2: return
    P2->>+ P1: calls
    P1-->>- P2: return
    P2->>+ P4: calls
    P4-->>- P2: return
    P2->>+ P5: calls
    P5-->>- P2: return
    P2->>+ P6: calls
    P6-->>- P2: return
    P2->>+ P7: calls
    P7-->>- P2: return
    P2->>+ P8: calls
    P8-->>- P2: return
    P2->>+ P9: calls
    P9-->>- P2: return
    P2->>+ P10: calls
    P10-->>- P2: return
    P2->>+ P11: calls
    P11-->>- P2: return
    P2->>+ P12: calls
    P12-->>- P2: return
    P2->>+ P13: calls
    P13-->>- P2: return
    P2->>+ P14: calls
    P14-->>- P2: return
    P2->>+ P15: calls
    P15-->>- P2: return
    P2->>+ P16: calls
    P16-->>- P2: return
    P1->>+ P0: calls
    P0-->>- P1: return
    P1->>+ P6: calls
    P6-->>- P1: return
    P1->>+ P8: calls
    P8-->>- P1: return
    P1->>+ P17: calls
    P17-->>- P1: return
    P1->>+ P18: calls
    P18-->>- P1: return
    P1->>+ P19: calls
    P19-->>- P1: return
    P1->>+ P20: calls
    P20-->>- P1: return
    P1->>+ P13: calls
    P13-->>- P1: return
    P1->>+ P21: calls
    P21-->>- P1: return
    P1->>+ P22: calls
    P22-->>- P1: return
    P1->>+ P23: calls
    P23-->>- P1: return
    P0->>+ P24: uses
    P24-->>- P0: return
    P0->>+ P25: calls
    P25-->>- P0: return
    P0->>+ P7: calls
    P7-->>- P0: return
    P0->>+ P26: calls
    P26-->>- P0: return
    P0->>+ P17: calls
    P17-->>- P0: return
    P0->>+ P18: calls
    P18-->>- P0: return
    P0->>+ P27: calls
    P27-->>- P0: return
    P0->>+ P28: calls
    P28-->>- P0: return
    P0->>+ P29: calls
    P29-->>- P0: return
    P0->>+ P12: calls
    P12-->>- P0: return
    P0->>+ P11: calls
    P11-->>- P0: return
    P0->>+ P30: calls
    P30-->>- P0: return
    P0->>+ P20: calls
    P20-->>- P0: return
```

## Connections by Relation

### calls
- [[validate_j100_document()]] `EXTRACTED`
- [[parse_model_spec()]] `EXTRACTED`
- [[generate_j100_asset()]] `EXTRACTED`
- [[read_binary_stl()]] `EXTRACTED`
- [[validate_gltf_files()]] `EXTRACTED`
- [[decode_accessor()]] `EXTRACTED`
- [[_safe_number()]] `EXTRACTED`
- [[_parse_vector()]] `EXTRACTED`
- [[_find_element()]] `EXTRACTED`
- [[.add_accessor()]] `EXTRACTED`
- [[_make_primitive()]] `EXTRACTED`
- [[_normalise()]] `EXTRACTED`
- [[_quaternion_to_matrix()]] `EXTRACTED`

### contains
- [[generate_j100_gltf.py]] `EXTRACTED`

### inherits
- [[ValueError]] `EXTRACTED`

### rationale_for
- [[Raised when an input cannot produce an unambiguous J100 asset.]] `EXTRACTED`

### uses
- [[GeneratorFixture]] `INFERRED`

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*
