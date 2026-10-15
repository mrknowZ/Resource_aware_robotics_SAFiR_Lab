# [Battery & synth()] Cluster

> 114 nodes · cohesion 0.03

## Key Concepts

- [.run()](file:///home/holetown/resource_aware_exploration/ml/energy/battery.py#L144) (37 connections)
- [Battery](file:///home/holetown/resource_aware_exploration/ml/energy/battery.py#L108) (16 connections)
- [.step()](file:///home/holetown/resource_aware_exploration/ml/energy/battery.py#L121) (16 connections)
- [test_battery.py](file:///home/holetown/resource_aware_exploration/ml/energy/test_battery.py#L1) (15 connections)
- [test_safety_data_boundaries.py](file:///home/holetown/resource_aware_exploration/scripts/tests/test_safety_data_boundaries.py#L1) (13 connections)
- [sim_status.py](file:///home/holetown/resource_aware_exploration/scripts/sim_status.py#L1) (11 connections)
- [synth()](file:///home/holetown/resource_aware_exploration/ml/energy/test_battery.py#L18) (11 connections)
- [BatteryParams](file:///home/holetown/resource_aware_exploration/ml/energy/battery.py#L33) (10 connections)
- [mechanical_power()](file:///home/holetown/resource_aware_exploration/ml/energy/drive_power.py#L114) (9 connections)
- [simulate()](file:///home/holetown/resource_aware_exploration/scripts/sim_battery.py#L52) (9 connections)
- [battery.py](file:///home/holetown/resource_aware_exploration/ml/energy/battery.py#L1) (8 connections)
- [test_drive_power.py](file:///home/holetown/resource_aware_exploration/ml/energy/test_drive_power.py#L1) (8 connections)
- [Terrain-cost self-supervised labels (sim-agnostic).  Shared by the HERCULES UAV-](file:///home/holetown/resource_aware_exploration/ml/terrain_costs/__init__.py#L1) (8 connections)
- [sample()](file:///home/holetown/resource_aware_exploration/scripts/tests/test_safety_data_boundaries.py#L8) (8 connections)
- [motion_from_pose()](file:///home/holetown/resource_aware_exploration/ml/energy/drive_power.py#L86) (7 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/sim_battery.py#L72) (7 connections)
- [electrical_power()](file:///home/holetown/resource_aware_exploration/ml/energy/battery.py#L80) (6 connections)
- [parse_nvidia_smi()](file:///home/holetown/resource_aware_exploration/scripts/resource_logger.py#L28) (6 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/sim_status.py#L316) (6 connections)
- [query_sim()](file:///home/holetown/resource_aware_exploration/scripts/sim_status.py#L143) (6 connections)
- [.soc_from_ocv()](file:///home/holetown/resource_aware_exploration/ml/energy/battery.py#L65) (5 connections)
- [current_from_power()](file:///home/holetown/resource_aware_exploration/ml/energy/battery.py#L86) (5 connections)
- [get_params()](file:///home/holetown/resource_aware_exploration/ml/energy/battery.py#L250) (5 connections)
- [resource_logger.py](file:///home/holetown/resource_aware_exploration/scripts/resource_logger.py#L1) (5 connections)
- [sim_battery.py](file:///home/holetown/resource_aware_exploration/scripts/sim_battery.py#L1) (5 connections)
- *... and 89 more nodes in this community*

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
    class DriveParams {
        +drive_power.py()
        +.placeholders()
        +.coeffs()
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
- [/home/holetown/resource_aware_exploration/ml/energy/drive_power.py](file:///home/holetown/resource_aware_exploration/ml/energy/drive_power.py)
- [/home/holetown/resource_aware_exploration/ml/energy/test_battery.py](file:///home/holetown/resource_aware_exploration/ml/energy/test_battery.py)
- [/home/holetown/resource_aware_exploration/ml/energy/test_drive_power.py](file:///home/holetown/resource_aware_exploration/ml/energy/test_drive_power.py)
- [/home/holetown/resource_aware_exploration/ml/exploration/__init__.py](file:///home/holetown/resource_aware_exploration/ml/exploration/__init__.py)
- [/home/holetown/resource_aware_exploration/ml/terrain_costs/__init__.py](file:///home/holetown/resource_aware_exploration/ml/terrain_costs/__init__.py)
- [/home/holetown/resource_aware_exploration/scripts/resource_logger.py](file:///home/holetown/resource_aware_exploration/scripts/resource_logger.py)
- [/home/holetown/resource_aware_exploration/scripts/sim_battery.py](file:///home/holetown/resource_aware_exploration/scripts/sim_battery.py)
- [/home/holetown/resource_aware_exploration/scripts/sim_status.py](file:///home/holetown/resource_aware_exploration/scripts/sim_status.py)
- [/home/holetown/resource_aware_exploration/scripts/tests/test_resource_logger.py](file:///home/holetown/resource_aware_exploration/scripts/tests/test_resource_logger.py)
- [/home/holetown/resource_aware_exploration/scripts/tests/test_safety_data_boundaries.py](file:///home/holetown/resource_aware_exploration/scripts/tests/test_safety_data_boundaries.py)

## Audit Trail

- EXTRACTED: 302 (63%)
- INFERRED: 175 (37%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*
