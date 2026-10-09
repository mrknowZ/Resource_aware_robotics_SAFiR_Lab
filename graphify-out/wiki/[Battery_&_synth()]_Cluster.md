# [Battery & synth()] Cluster

> 80 nodes · cohesion 0.04

## Key Concepts

- [.run()](file:///home/holetown/resource_aware_exploration/ml/energy/battery.py#L144) (26 connections)
- [Battery](file:///home/holetown/resource_aware_exploration/ml/energy/battery.py#L108) (15 connections)
- [.step()](file:///home/holetown/resource_aware_exploration/ml/energy/battery.py#L121) (15 connections)
- [test_battery.py](file:///home/holetown/resource_aware_exploration/ml/energy/test_battery.py#L1) (15 connections)
- [test_paper_protocol_cv.py](file:///home/holetown/resource_aware_exploration/scripts/tests/test_paper_protocol_cv.py#L1) (15 connections)
- [sim_status.py](file:///home/holetown/resource_aware_exploration/scripts/sim_status.py#L1) (11 connections)
- [synth()](file:///home/holetown/resource_aware_exploration/ml/energy/test_battery.py#L18) (11 connections)
- [BatteryParams](file:///home/holetown/resource_aware_exploration/ml/energy/battery.py#L33) (10 connections)
- [battery.py](file:///home/holetown/resource_aware_exploration/ml/energy/battery.py#L1) (8 connections)
- [Terrain-cost self-supervised labels (sim-agnostic).  Shared by the HERCULES UAV-](file:///home/holetown/resource_aware_exploration/ml/terrain_costs/__init__.py#L1) (7 connections)
- [test_views_field_and_dino_path_with_stub()](file:///home/holetown/resource_aware_exploration/scripts/tests/test_paper_protocol_cv.py#L133) (7 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/sim_status.py#L316) (6 connections)
- [query_sim()](file:///home/holetown/resource_aware_exploration/scripts/sim_status.py#L143) (6 connections)
- [.soc_from_ocv()](file:///home/holetown/resource_aware_exploration/ml/energy/battery.py#L65) (5 connections)
- [current_from_power()](file:///home/holetown/resource_aware_exploration/ml/energy/battery.py#L86) (5 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/capture_landscape_runs.py#L79) (5 connections)
- [crash_report()](file:///home/holetown/resource_aware_exploration/scripts/sim_status.py#L86) (5 connections)
- [unreal_processes()](file:///home/holetown/resource_aware_exploration/scripts/sim_status.py#L60) (5 connections)
- [test_run_matches_steps()](file:///home/holetown/resource_aware_exploration/ml/energy/test_battery.py#L99) (5 connections)
- [test_soc_from_ocv_roundtrip_and_init()](file:///home/holetown/resource_aware_exploration/ml/energy/test_battery.py#L84) (5 connections)
- [test_step_mech_uses_power_split()](file:///home/holetown/resource_aware_exploration/ml/energy/test_battery.py#L92) (5 connections)
- [test_paper_table1_paired_comparison()](file:///home/holetown/resource_aware_exploration/scripts/tests/test_paper_protocol_cv.py#L214) (5 connections)
- [.step_mech()](file:///home/holetown/resource_aware_exploration/ml/energy/battery.py#L140) (4 connections)
- [electrical_power()](file:///home/holetown/resource_aware_exploration/ml/energy/battery.py#L80) (4 connections)
- [__init__.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/__init__.py#L1) (4 connections)
- *... and 55 more nodes in this community*

## Class Diagram

```mermaid
classDiagram
    class Battery {
        +battery.py()
        +.__init__()
        +.step()
        +.step_mech()
        +.run()
    }
    class BatteryParams {
        +battery.py()
        +.__post_init__()
        +.placeholders()
        +.ocv()
        +.soc_from_ocv()
        +.with_()
    }
    class StepResult {
        +battery.py()
    }
```

## Relationships

- No strong cross-community connections detected

## Source Files

- [/home/holetown/resource_aware_exploration/experiments/wp5_evaluation/__init__.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/__init__.py)
- [/home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/__init__.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/__init__.py)
- [/home/holetown/resource_aware_exploration/experiments/wp5_evaluation/visualize.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/visualize.py)
- [/home/holetown/resource_aware_exploration/ml/energy/__init__.py](file:///home/holetown/resource_aware_exploration/ml/energy/__init__.py)
- [/home/holetown/resource_aware_exploration/ml/energy/battery.py](file:///home/holetown/resource_aware_exploration/ml/energy/battery.py)
- [/home/holetown/resource_aware_exploration/ml/energy/test_battery.py](file:///home/holetown/resource_aware_exploration/ml/energy/test_battery.py)
- [/home/holetown/resource_aware_exploration/ml/terrain_costs/__init__.py](file:///home/holetown/resource_aware_exploration/ml/terrain_costs/__init__.py)
- [/home/holetown/resource_aware_exploration/scripts/capture_landscape_runs.py](file:///home/holetown/resource_aware_exploration/scripts/capture_landscape_runs.py)
- [/home/holetown/resource_aware_exploration/scripts/sim_status.py](file:///home/holetown/resource_aware_exploration/scripts/sim_status.py)
- [/home/holetown/resource_aware_exploration/scripts/tests/test_paper_protocol_cv.py](file:///home/holetown/resource_aware_exploration/scripts/tests/test_paper_protocol_cv.py)

## Audit Trail

- EXTRACTED: 219 (66%)
- INFERRED: 113 (34%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*
