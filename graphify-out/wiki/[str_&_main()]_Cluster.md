# [str & main()] Cluster

> 171 nodes · cohesion 0.03

## Key Concepts

- **str** (242 connections)
- [.update()](file:///home/holetown/resource_aware_exploration/ml/exploration/online.py#L33) (79 connections)
- [.save()](file:///home/holetown/resource_aware_exploration/ml/exploration/online.py#L75) (46 connections)
- [.run()](file:///home/holetown/resource_aware_exploration/ml/energy/battery.py#L144) (42 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/explore_live.py#L349) (37 connections)
- [.publish()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/node.py#L88) (22 connections)
- [OnlineModel](file:///home/holetown/resource_aware_exploration/ml/exploration/online.py#L20) (21 connections)
- [dijkstra()](file:///home/holetown/resource_aware_exploration/ml/costmap/costmap.py#L194) (19 connections)
- [Viz](file:///home/holetown/resource_aware_exploration/scripts/explore_live.py#L79) (18 connections)
- [TestCLIErrorHandlingStress](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py#L539) (16 connections)
- [.run_cli()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py#L542) (16 connections)
- [World](file:///home/holetown/resource_aware_exploration/ml/exploration/world.py#L18) (14 connections)
- [SurveyImagery](file:///home/holetown/resource_aware_exploration/ml/exploration/input_sheet.py#L34) (13 connections)
- [explore_live.py](file:///home/holetown/resource_aware_exploration/scripts/explore_live.py#L1) (12 connections)
- [decide()](file:///home/holetown/resource_aware_exploration/ml/exploration/explorer.py#L23) (11 connections)
- [run_mission()](file:///home/holetown/resource_aware_exploration/ml/exploration/explorer.py#L73) (11 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/label_sheet.py#L32) (10 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/build_front_session_dataset.py#L42) (9 connections)
- [drive_leg()](file:///home/holetown/resource_aware_exploration/scripts/explore_live.py#L234) (9 connections)
- [.cells()](file:///home/holetown/resource_aware_exploration/scripts/explore_live.py#L101) (9 connections)
- [render()](file:///home/holetown/resource_aware_exploration/ml/exploration/input_sheet.py#L111) (9 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/lidar_logger.py#L50) (9 connections)
- [path_outcomes()](file:///home/holetown/resource_aware_exploration/ml/exploration/planner.py#L49) (9 connections)
- [.to_ne()](file:///home/holetown/resource_aware_exploration/ml/exploration/world.py#L44) (9 connections)
- [measure_leg()](file:///home/holetown/resource_aware_exploration/scripts/explore_live.py#L263) (8 connections)
- *... and 146 more nodes in this community*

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
        +.known()
        +.robot()
    }
    class SurveyImagery {
        +input_sheet.py()
        +.__init__()
        +.locate()
        +.patch()
        +.route_view()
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
    SurveyImagery --> Viz
    OnlineModel --> Viz
    World --> Viz
```

## Relationships

- No strong cross-community connections detected

## Source Files

- [/home/holetown/resource_aware_exploration/experiments/aerial_demo/spawn_fix/prepare_spawn.py](file:///home/holetown/resource_aware_exploration/experiments/aerial_demo/spawn_fix/prepare_spawn.py)
- [/home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py)
- [/home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_e2e_evaluation.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_e2e_evaluation.py)
- [/home/holetown/resource_aware_exploration/ml/aerial_features/front_bev.py](file:///home/holetown/resource_aware_exploration/ml/aerial_features/front_bev.py)
- [/home/holetown/resource_aware_exploration/ml/costmap/costmap.py](file:///home/holetown/resource_aware_exploration/ml/costmap/costmap.py)
- [/home/holetown/resource_aware_exploration/ml/energy/battery.py](file:///home/holetown/resource_aware_exploration/ml/energy/battery.py)
- [/home/holetown/resource_aware_exploration/ml/exploration/explorer.py](file:///home/holetown/resource_aware_exploration/ml/exploration/explorer.py)
- [/home/holetown/resource_aware_exploration/ml/exploration/frontier.py](file:///home/holetown/resource_aware_exploration/ml/exploration/frontier.py)
- [/home/holetown/resource_aware_exploration/ml/exploration/input_sheet.py](file:///home/holetown/resource_aware_exploration/ml/exploration/input_sheet.py)
- [/home/holetown/resource_aware_exploration/ml/exploration/online.py](file:///home/holetown/resource_aware_exploration/ml/exploration/online.py)
- [/home/holetown/resource_aware_exploration/ml/exploration/planner.py](file:///home/holetown/resource_aware_exploration/ml/exploration/planner.py)
- [/home/holetown/resource_aware_exploration/ml/exploration/tests/test_exploration.py](file:///home/holetown/resource_aware_exploration/ml/exploration/tests/test_exploration.py)
- [/home/holetown/resource_aware_exploration/ml/exploration/tests/test_online.py](file:///home/holetown/resource_aware_exploration/ml/exploration/tests/test_online.py)
- [/home/holetown/resource_aware_exploration/ml/exploration/world.py](file:///home/holetown/resource_aware_exploration/ml/exploration/world.py)
- [/home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/node.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/node.py)
- [/home/holetown/resource_aware_exploration/scripts/build_front_dataset.py](file:///home/holetown/resource_aware_exploration/scripts/build_front_dataset.py)
- [/home/holetown/resource_aware_exploration/scripts/build_knowledge_graph.py](file:///home/holetown/resource_aware_exploration/scripts/build_knowledge_graph.py)
- [/home/holetown/resource_aware_exploration/scripts/build_route_dataset.py](file:///home/holetown/resource_aware_exploration/scripts/build_route_dataset.py)
- [/home/holetown/resource_aware_exploration/scripts/explore_live.py](file:///home/holetown/resource_aware_exploration/scripts/explore_live.py)
- [/home/holetown/resource_aware_exploration/scripts/field/build_front_session_dataset.py](file:///home/holetown/resource_aware_exploration/scripts/field/build_front_session_dataset.py)

## Audit Trail

- EXTRACTED: 462 (39%)
- INFERRED: 723 (61%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*
