# 20260831T182123Z_j100_warehouse_p1b_r01 — first Nav2 short-motion test in Gazebo (aborted for safety)

**Date:** 2026-08-31 · **Status: `aborted_for_safety`; phase P1-B did not pass** (`metrics.json` →
`classification`). Simulation only: Gazebo Fortress, Clearpath J100 warehouse simulation, ROS 2 Humble. This
predates the terrain-awareness work and is preserved as frozen Gazebo evidence (`AGENTS.md`, D-012).

## What was run

Exactly one 1.0 m forward `NavigateToPose` goal, selected from the live map and revalidated at the send gate.
Derived values here were computed after acquisition by
`experiments/20260831T182123Z_j100_warehouse_p1b_r01/analyze_p1b_bag.py` from the bag
`rosbags/20260831T182123Z_j100_warehouse_p1b_r01/` (`analysis_manifest.yaml` records the script hash and
invocation).

## Headline numbers (copied from `summary.md`)

- Goal accepted and returned `SUCCEEDED` in 3.361 s; three replans, no recovery, no TF/lifecycle failure.
- Velocity maxima 0.250000 m/s and 0.147368 rad/s.
- Afterwards the watchdog latched `COMMAND_STOP_TIMEOUT` because `/cmd_vel_nav` did not emit a new zero after
  the goal ended; the formal `ABORT_STOP_CONFIRMED` and automatic exit did not occur. Hence `aborted_for_safety`.
- Map byte-identical between acceptance and analysis; minimum obstacle clearance along the executed path is not
  available (only the ≥ 0.8 m clearance proof at selection).

## Contents

| File | What it is |
|---|---|
| `summary.md` | human-readable summary |
| `metrics.json`, `metrics.csv` | classification, environment, gates, velocities, timings |
| `events.csv` | event timeline from the bag |
| `analysis_output.json` | full analysis output |
| `analysis_manifest.yaml` | how the analysis was produced (script path and sha256, inputs, invocation) |

All tracked in git. Full record: `experiments/20260831T182123Z_j100_warehouse_p1b_r01/` and the matching entry
in `docs/status/EXPERIMENT_LOG.md`.
