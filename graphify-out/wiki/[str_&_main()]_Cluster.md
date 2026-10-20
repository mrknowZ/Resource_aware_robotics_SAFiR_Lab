# [str & main()] Cluster

> 214 nodes · cohesion 0.02

## Key Concepts

- **str** (252 connections)
- [.update()](file:///home/holetown/resource_aware_exploration/ml/exploration/online.py#L33) (80 connections)
- [.save()](file:///home/holetown/resource_aware_exploration/ml/exploration/online.py#L75) (48 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/explore_live.py#L380) (46 connections)
- [.run()](file:///home/holetown/resource_aware_exploration/ml/energy/battery.py#L144) (43 connections)
- [LiveMap](file:///home/holetown/resource_aware_exploration/ml/exploration/live_map.py#L32) (24 connections)
- [.publish()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/node.py#L88) (23 connections)
- [OnlineModel](file:///home/holetown/resource_aware_exploration/ml/exploration/online.py#L20) (22 connections)
- [Viz](file:///home/holetown/resource_aware_exploration/scripts/explore_live.py#L83) (20 connections)
- [TestCLIErrorHandlingStress](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py#L539) (16 connections)
- [.run_cli()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py#L542) (16 connections)
- [World](file:///home/holetown/resource_aware_exploration/ml/exploration/world.py#L18) (15 connections)
- [SurveyImagery](file:///home/holetown/resource_aware_exploration/ml/exploration/input_sheet.py#L34) (14 connections)
- [explore_live.py](file:///home/holetown/resource_aware_exploration/scripts/explore_live.py#L1) (12 connections)
- [decide()](file:///home/holetown/resource_aware_exploration/ml/exploration/explorer.py#L23) (11 connections)
- [run_mission()](file:///home/holetown/resource_aware_exploration/ml/exploration/explorer.py#L73) (11 connections)
- [render()](file:///home/holetown/resource_aware_exploration/ml/exploration/input_sheet.py#L111) (10 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/label_sheet.py#L32) (10 connections)
- [.integrate()](file:///home/holetown/resource_aware_exploration/ml/exploration/live_map.py#L77) (10 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/build_front_session_dataset.py#L42) (9 connections)
- [drive_leg()](file:///home/holetown/resource_aware_exploration/scripts/explore_live.py#L265) (9 connections)
- [.cells()](file:///home/holetown/resource_aware_exploration/scripts/explore_live.py#L106) (9 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/lidar_logger.py#L50) (9 connections)
- [path_outcomes()](file:///home/holetown/resource_aware_exploration/ml/exploration/planner.py#L49) (9 connections)
- [.to_ne()](file:///home/holetown/resource_aware_exploration/ml/exploration/world.py#L44) (9 connections)
- *... and 189 more nodes in this community*

## Class Diagram

```mermaid
classDiagram
    class Viz {
        +explore_live.py()
        +.__init__()
        +.P()
        +.base()
        +.cells()
        +.world_map()
        +.slope_map()
        +.obstacles()
        +.live_map()
        +.known()
    }
    class SurveyImagery {
        +input_sheet.py()
        +.__init__()
        +.locate()
        +.patch()
        +.route_view()
    }
    class LiveMap {
        +live_map.py()
        +.__init__()
        +.integrate_capture()
        +.occupancy_grid_nwu()
        +._cells()
        +.integrate()
        +.occupancy()
        +.elevation()
        +.area_m2()
        +.cell_keys()
    }
    class OnlineModel {
        +online.py()
        +.__init__()
        +._vec()
        +.update()
        +.factors()
        +.mz()
        +.correct()
        +.summary()
        +.save()
    }
    class TestCLIErrorHandlingStress {
        +test_adversarial_stress.py()
        +.run_cli()
        +.test_missing_input_path_exit_code_1()
        +.test_quarantined_input_exit_code_2()
        +.test_quarantined_weights_exit_code_2()
        +.test_invalid_start_format_exit_code_2()
        +.test_invalid_model_choice_exit_code_2()
        +.test_invalid_connectivity_choice_exit_code_2()
        +.test_out_of_bounds_start_exit_code_3()
        +.test_out_of_bounds_goal_exit_code_3()
    }
    class World {
        +world.py()
        +.__post_init__()
        +.to_cell()
        +.to_ne()
        +.surface()
        +.visible_from()
    }
    Viz --> SurveyImagery
    Viz --> OnlineModel
    Viz --> World
    Viz --> LiveMap
    SurveyImagery --> Viz
    LiveMap --> Viz
    OnlineModel --> Viz
    World --> Viz
```

## Relationships

- No strong cross-community connections detected

## Source Files

- [/home/holetown/resource_aware_exploration/docs/reports/presentations/final_2026-10_src/build_prof_deck.py](file:///home/holetown/resource_aware_exploration/docs/reports/presentations/final_2026-10_src/build_prof_deck.py)
- [/home/holetown/resource_aware_exploration/experiments/aerial_demo/spawn_fix/prepare_spawn.py](file:///home/holetown/resource_aware_exploration/experiments/aerial_demo/spawn_fix/prepare_spawn.py)
- [/home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py)
- [/home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_e2e_evaluation.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_e2e_evaluation.py)
- [/home/holetown/resource_aware_exploration/ml/aerial_features/front_bev.py](file:///home/holetown/resource_aware_exploration/ml/aerial_features/front_bev.py)
- [/home/holetown/resource_aware_exploration/ml/energy/battery.py](file:///home/holetown/resource_aware_exploration/ml/energy/battery.py)
- [/home/holetown/resource_aware_exploration/ml/exploration/explorer.py](file:///home/holetown/resource_aware_exploration/ml/exploration/explorer.py)
- [/home/holetown/resource_aware_exploration/ml/exploration/frontier.py](file:///home/holetown/resource_aware_exploration/ml/exploration/frontier.py)
- [/home/holetown/resource_aware_exploration/ml/exploration/input_sheet.py](file:///home/holetown/resource_aware_exploration/ml/exploration/input_sheet.py)
- [/home/holetown/resource_aware_exploration/ml/exploration/live_map.py](file:///home/holetown/resource_aware_exploration/ml/exploration/live_map.py)
- [/home/holetown/resource_aware_exploration/ml/exploration/online.py](file:///home/holetown/resource_aware_exploration/ml/exploration/online.py)
- [/home/holetown/resource_aware_exploration/ml/exploration/planner.py](file:///home/holetown/resource_aware_exploration/ml/exploration/planner.py)
- [/home/holetown/resource_aware_exploration/ml/exploration/tests/test_exploration.py](file:///home/holetown/resource_aware_exploration/ml/exploration/tests/test_exploration.py)
- [/home/holetown/resource_aware_exploration/ml/exploration/tests/test_live_map.py](file:///home/holetown/resource_aware_exploration/ml/exploration/tests/test_live_map.py)
- [/home/holetown/resource_aware_exploration/ml/exploration/tests/test_online.py](file:///home/holetown/resource_aware_exploration/ml/exploration/tests/test_online.py)
- [/home/holetown/resource_aware_exploration/ml/exploration/world.py](file:///home/holetown/resource_aware_exploration/ml/exploration/world.py)
- [/home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/node.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/node.py)
- [/home/holetown/resource_aware_exploration/scripts/build_front_dataset.py](file:///home/holetown/resource_aware_exploration/scripts/build_front_dataset.py)
- [/home/holetown/resource_aware_exploration/scripts/build_knowledge_graph.py](file:///home/holetown/resource_aware_exploration/scripts/build_knowledge_graph.py)
- [/home/holetown/resource_aware_exploration/scripts/build_route_dataset.py](file:///home/holetown/resource_aware_exploration/scripts/build_route_dataset.py)

## Audit Trail

- EXTRACTED: 566 (41%)
- INFERRED: 808 (59%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*
