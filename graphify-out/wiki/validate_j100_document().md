# validate_j100_document()

> God node · 14 connections · [/home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/generate_j100_gltf.py](file:///home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/generate_j100_gltf.py#L713)

## Call Trace Diagram

```mermaid
sequenceDiagram
    participant P0 as validate_j100_document()
    participant P1 as GenerationError
    participant P2 as GeneratorFixture
    participant P3 as parse_model_spec()
    participant P4 as generate_j100_asset()
    participant P5 as _origin()
    participant P6 as _tag_name()
    participant P7 as _find_element()
    participant P8 as ModelSpec
    participant P9 as build_gltf()
    participant P10 as read_binary_stl()
    participant P11 as validate_gltf_files()
    participant P12 as .generate()
    participant P13 as main()
    participant P14 as decode_accessor()
    participant P15 as _parse_vector()
    participant P16 as .add_accessor()
    participant P17 as _make_primitive()
    participant P18 as _normalise()
    participant P19 as _quaternion_to_matrix()
    participant P20 as _safe_number()
    participant P21 as Transform
    participant P22 as _inverse_rigid()
    participant P23 as require()
    participant P24 as _column_major()
    participant P25 as .test_validator_rejects_wrong_bone_contract()
    participant P26 as .test_validator_rejects_wrong_inverse_bind_matrix()
    participant P27 as _close_sequence()
    P0->>+ P1: calls
    P1-->>- P0: return
    P1->>+ P0: calls
    P0-->>- P1: return
    P1->>+ P2: uses
    P2-->>- P1: return
    P2->>+ P1: uses
    P1-->>- P2: return
    P1->>+ P3: calls
    P3-->>- P1: return
    P3->>+ P1: calls
    P1-->>- P3: return
    P3->>+ P4: calls
    P4-->>- P3: return
    P3->>+ P5: calls
    P5-->>- P3: return
    P3->>+ P6: calls
    P6-->>- P3: return
    P3->>+ P7: calls
    P7-->>- P3: return
    P3->>+ P8: calls
    P8-->>- P3: return
    P1->>+ P4: calls
    P4-->>- P1: return
    P4->>+ P1: calls
    P1-->>- P4: return
    P4->>+ P9: calls
    P9-->>- P4: return
    P4->>+ P3: calls
    P3-->>- P4: return
    P4->>+ P10: calls
    P10-->>- P4: return
    P4->>+ P11: calls
    P11-->>- P4: return
    P4->>+ P12: calls
    P12-->>- P4: return
    P4->>+ P13: calls
    P13-->>- P4: return
    P1->>+ P10: calls
    P10-->>- P1: return
    P1->>+ P11: calls
    P11-->>- P1: return
    P1->>+ P14: calls
    P14-->>- P1: return
    P1->>+ P15: calls
    P15-->>- P1: return
    P1->>+ P7: calls
    P7-->>- P1: return
    P1->>+ P16: calls
    P16-->>- P1: return
    P1->>+ P17: calls
    P17-->>- P1: return
    P1->>+ P18: calls
    P18-->>- P1: return
    P1->>+ P19: calls
    P19-->>- P1: return
    P1->>+ P20: calls
    P20-->>- P1: return
    P0->>+ P9: calls
    P9-->>- P0: return
    P0->>+ P21: calls
    P21-->>- P0: return
    P0->>+ P22: calls
    P22-->>- P0: return
    P0->>+ P11: calls
    P11-->>- P0: return
    P0->>+ P14: calls
    P14-->>- P0: return
    P0->>+ P23: calls
    P23-->>- P0: return
    P0->>+ P19: calls
    P19-->>- P0: return
    P0->>+ P24: calls
    P24-->>- P0: return
    P0->>+ P25: calls
    P25-->>- P0: return
    P0->>+ P26: calls
    P26-->>- P0: return
    P0->>+ P27: calls
    P27-->>- P0: return
```

## Connections by Relation

### calls
- [[GenerationError]] `EXTRACTED`
- [[build_gltf()]] `EXTRACTED`
- [[Transform]] `EXTRACTED`
- [[_inverse_rigid()]] `EXTRACTED`
- [[validate_gltf_files()]] `EXTRACTED`
- [[decode_accessor()]] `EXTRACTED`
- [[require()]] `INFERRED`
- [[_quaternion_to_matrix()]] `EXTRACTED`
- [[_column_major()]] `EXTRACTED`
- [[.test_validator_rejects_wrong_bone_contract()]] `INFERRED`
- [[.test_validator_rejects_wrong_inverse_bind_matrix()]] `INFERRED`
- [[_close_sequence()]] `EXTRACTED`

### contains
- [[generate_j100_gltf.py]] `EXTRACTED`

### rationale_for
- [[Validate the generated contract needed by UE/HERCULES.]] `EXTRACTED`

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*