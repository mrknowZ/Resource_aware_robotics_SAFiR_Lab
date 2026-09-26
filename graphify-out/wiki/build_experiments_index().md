# build_experiments_index()

> God node · 21 connections · [/home/holetown/resource_aware_exploration/scripts/index_records.py](file:///home/holetown/resource_aware_exploration/scripts/index_records.py#L422)

## Call Trace Diagram

```mermaid
sequenceDiagram
    participant P0 as build_experiments_index()
    participant P1 as load_json()
    participant P2 as folder_note()
    participant P3 as first_heading_and_paragraph()
    participant P4 as shorten()
    participant P5 as load_sessions()
    participant P6 as gate_result()
    participant P7 as results_status()
    participant P8 as build_results_index()
    participant P9 as git_tracked_counts()
    participant P10 as first_git_date()
    participant P11 as md_cell()
    participant P12 as citation_texts()
    participant P13 as date_from_name()
    participant P14 as manifest_fields()
    participant P15 as count_files()
    participant P16 as session_gate_summary()
    participant P17 as key_numbers()
    participant P18 as validity()
    participant P19 as main()
    participant P20 as kind_of()
    participant P21 as tag_of()
    participant P22 as environment()
    participant P23 as raw_status()
    participant P24 as cited_in()
    P0->>+ P1: calls
    P1-->>- P0: return
    P1->>+ P0: calls
    P0-->>- P1: return
    P1->>+ P2: calls
    P2-->>- P1: return
    P2->>+ P0: calls
    P0-->>- P2: return
    P2->>+ P1: calls
    P1-->>- P2: return
    P2->>+ P3: calls
    P3-->>- P2: return
    P2->>+ P4: calls
    P4-->>- P2: return
    P1->>+ P5: calls
    P5-->>- P1: return
    P5->>+ P0: calls
    P0-->>- P5: return
    P5->>+ P1: calls
    P1-->>- P5: return
    P1->>+ P6: calls
    P6-->>- P1: return
    P6->>+ P0: calls
    P0-->>- P6: return
    P6->>+ P1: calls
    P1-->>- P6: return
    P1->>+ P7: calls
    P7-->>- P1: return
    P7->>+ P8: calls
    P8-->>- P7: return
    P7->>+ P1: calls
    P1-->>- P7: return
    P0->>+ P9: calls
    P9-->>- P0: return
    P0->>+ P10: calls
    P10-->>- P0: return
    P0->>+ P2: calls
    P2-->>- P0: return
    P0->>+ P11: calls
    P11-->>- P0: return
    P0->>+ P5: calls
    P5-->>- P0: return
    P0->>+ P12: calls
    P12-->>- P0: return
    P0->>+ P13: calls
    P13-->>- P0: return
    P0->>+ P14: calls
    P14-->>- P0: return
    P0->>+ P15: calls
    P15-->>- P0: return
    P0->>+ P16: calls
    P16-->>- P0: return
    P0->>+ P6: calls
    P6-->>- P0: return
    P0->>+ P17: calls
    P17-->>- P0: return
    P0->>+ P18: calls
    P18-->>- P0: return
    P0->>+ P19: calls
    P19-->>- P0: return
    P0->>+ P20: calls
    P20-->>- P0: return
    P0->>+ P21: calls
    P21-->>- P0: return
    P0->>+ P22: calls
    P22-->>- P0: return
    P0->>+ P23: calls
    P23-->>- P0: return
    P0->>+ P24: calls
    P24-->>- P0: return
```

## Connections by Relation

### calls
- [[load_json()]] `EXTRACTED`
- [[git_tracked_counts()]] `EXTRACTED`
- [[first_git_date()]] `EXTRACTED`
- [[folder_note()]] `EXTRACTED`
- [[md_cell()]] `EXTRACTED`
- [[load_sessions()]] `EXTRACTED`
- [[citation_texts()]] `EXTRACTED`
- [[date_from_name()]] `EXTRACTED`
- [[manifest_fields()]] `EXTRACTED`
- [[count_files()]] `EXTRACTED`
- [[session_gate_summary()]] `EXTRACTED`
- [[gate_result()]] `EXTRACTED`
- [[key_numbers()]] `EXTRACTED`
- [[validity()]] `EXTRACTED`
- [[main()]] `EXTRACTED`
- [[kind_of()]] `EXTRACTED`
- [[tag_of()]] `EXTRACTED`
- [[environment()]] `EXTRACTED`
- [[raw_status()]] `EXTRACTED`
- [[cited_in()]] `EXTRACTED`

### contains
- [[index_records.py]] `EXTRACTED`

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*
