# Codebase knowledge map

> Scope update (2026-09-14): [../plans/RESEARCH_SCOPE.md](../plans/RESEARCH_SCOPE.md) governs the active paper/DINO workstream; [../status/CURRENT_STATUS.md](../status/CURRENT_STATUS.md) distinguishes current evidence from historical notes. Earlier phase restrictions and proposed architecture below are retained as historical context, not active scope.


Generated 2026-09-09 using the installed Graphify VS Code extension's engine
(`anytechie-graphify==0.4.41`; extension `0.1.35`). Analysis covers the current
working tree, including uncommitted source. It does not establish runtime correctness.

## Open the graph

In VS Code, run **Graphify: Open Interactive Visualizer** from the command
palette and select this workspace's `graphify-out/graph.html`.

- [Interactive graph](../graphify-out/graph.html)
- [Machine-readable knowledge graph](../graphify-out/graph.json)
- [Generated analysis](../graphify-out/GRAPH_REPORT.md)
- [Compact context for code assistants](../graphify-out/graph.compact.txt)
- [Existing ROS/system diagrams](CODEBASE_VISUALIZATION.md)
- [Input hashes, versions and validation](../graphify-out/provenance.json)

The latest validated artifacts contain **26 code files, 336 nodes, 720 edges
and 22 communities**. Graphify labels 93 relationships as inferred; treat these as navigation hints.
Its connectivity and risk scores are heuristics, not safety assessments.

## Source-backed component guide

| Component | Responsibility and source |
| --- | --- |
| ROS package | `ros2_ws/src/resource_aware_bringup/`: the implemented package; CMake installs launch/config/behavior-tree/RViz resources, the watchdog, and the C++ map probe. |
| Navigation entry points | `launch/j100_nav2.launch.py` and `launch/j100_nav2_first_motion.launch.py`: baseline and conservative first-motion Nav2 bringup. Paths in these rows are relative to the ROS package. |
| Simulation setup | `launch/j100_first_motion_simulation.launch.py`: controlled simulation wrapper. |
| Watchdog | `scripts/j100_first_motion_watchdog.py`: lifecycle readiness, command and odometry monitoring, cancellation/pause and stop confirmation. The `FirstMotionWatchdog` class is a major graph hub. |
| Passive map probe | `src/j100_map_freshness_probe.cpp`: map/clock freshness evidence. |
| Configuration | `config/`, `behavior_trees/`, `rviz/`: controller/watchdog parameters, no-recovery navigation trees and operator visualization. Static code extraction does not fully represent these runtime dependencies. |
| Watchdog tests | `test/test_watchdog_lifecycle.py`, `test_watchdog_cleanup.py`, `test_watchdog_stop_confirmation.py`: focused regression coverage registered by CMake. |
| Experiment tools | `experiments/20260831T182123Z_j100_warehouse_p1b_r01/` and `experiments/20260902T185229Z_j100_warehouse_p1b_r02/`: goal selection/supervision, preflight and bag analysis. Similar names belong to separate historical runs. |
| HERCULES preparation | `simulation/hercules/jackal_j100/`: deterministic J100 glTF generation, validation and asset preparation; see its README for the incomplete Unreal vehicle integration. |
| Operational helpers | Root shell scripts install/build/start external software. Read them before use; graph generation did not execute them. Shell behavior is not fully represented in the AST graph. |

## Evidence boundaries

The project remains Phase 1. `../status/CURRENT_STATUS.md` records P1-A passing and
P1-B not passing; a short Nav2 success does not imply a complete safety-gate pass.
Resource monitoring, frontier planning, terrain/energy models and aerial ML
remain future work, not implemented capabilities.

Some overview documentation predates newer HERCULES evidence. In particular,
the [2026-09-07 smoke-test record](../experiments/20260907T033732Z_hercules_entry_smoke_r01/experiment.md)
records `pass_with_limitations` for a passive CPHusky Unreal/RPC/ROS sensor
chain. This supersedes older claims that HERCULES has never run, but does not
establish navigation, a completed J100 vehicle, or a project phase pass.

The graph excludes build/install/log directories, archived configuration and
evidence copies, datasets, bags and results via `.graphifyignore`. Markdown,
ROS topic/remapping semantics, YAML/XML configuration and external ROS/Unreal
code are not comprehensively captured by code AST extraction. Use the source
documents and runtime evidence alongside the graph.

## Rebuild locally

The engine is isolated at `/home/holetown/.local/share/graphify-venv`.
Workspace-local `.vscode/settings.json` points the extension to it; that file
is ignored by the repository's existing Git rules.

```bash
env -u PYTHONPATH /home/holetown/.local/share/graphify-venv/bin/python \
  scripts/build_knowledge_graph.py
```

The helper invokes Graphify's `vscode-build` entry point and disables online
community summaries using the engine's heuristic fallback. The extension's
own Build command can attempt remote summaries even in AST mode; use the
helper for local-only rebuilding, then reopen the visualizer. No ROS node or
robot motion is needed. Rebuilding changes graph artifacts; regenerate the
provenance snapshot when recording a new analysis.
