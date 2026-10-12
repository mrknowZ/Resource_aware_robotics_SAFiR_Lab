# SAFiR navigation and exploration sequence — 2026-10-12

User direction: use aerial images to plan global routes; LiDAR and onboard camera to plan locally; select a suitable feasible path and produce velocity commands; ultimately explore off-road terrain. This document defines the sequence, not a claim of implemented autonomy or authorization for physical motion. The earlier terrain/DINO work supplies a prior to this system. Frontier exploration is a later milestone in this roadmap; no frontier implementation is started here.

## System flow

Registered aerial image + terrain predictions -> global terrain/unknown map -> feasible global route candidates -> selected route and local subgoal.

LiDAR + onboard camera + synchronized robot pose -> rolling local obstacle/terrain/unknown map -> feasible local trajectories -> selected trajectory -> controller -> velocity/acceleration limits and independent stop/watchdog -> robot velocity command.

Local observations update the map and can trigger global replanning. When exploring, a goal selector chooses the next reachable observation goal and sends it through the same navigation system. A global map frame can be local to the mission; Earth/GNSS registration is needed only for Earth-referenced goals and remains unverified in current field evidence.

## Ordered milestones

| Order | Build and verify | Completion evidence |
|---|---|---|
| 1 | Map and localization contract: calibrated frames/timestamps, image scale/orientation/origin, robot footprint, pose uncertainty; obtain platform limits from Jackal evidence rather than Warthog assumptions. | In an offline replay, robot track, image landmarks and LiDAR agree within a declared application tolerance. Missing registration is rejected. |
| 2 | Image-based global routing: map terrain cost and uncertainty, retain unknown/no-go cells, generate spatially different routes to a human-chosen goal. | Show each route, feasibility result and ranking on one registered map; unsafe start/goal and unreachable target fail explicitly. |
| 3 | Local perception: align LiDAR and camera to the robot pose; represent obstacles, ground slope/steps, traversability and unknown space in a rolling map. | Recorded-sensor replay checks against inspected obstacles/terrain; stale or insufficient sensing cannot become free space. |
| 4 | Local planning and control in HERCULES: generate robot-feasible trajectories toward a subgoal on the global route; select one and track it. | Closed-loop simulation reaches a chosen target, avoids an inserted obstacle, observes speed/acceleration limits and stops on stale data or no feasible trajectory. |
| 5 | Global/local feedback: incorporate newly observed blockage and changed terrain; reroute when local progress cannot be made safely. | Simulation demonstrates local detour, global reroute, unreachable-goal handling and safe stopping without oscillatory route switching. |
| 6 | Exploration goal selection: choose reachable frontiers/observation goals using expected information gain and travel cost; apply the same feasibility gate. | Simulation expands known area, respects boundaries, skips unreachable goals and terminates on explicit mission/time/return conditions. Unknown space is an observation objective, never automatically safe driving space. |
| 7 | Separately approved supervised Jackal evaluation after simulation gates. | Operator-approved tests with emergency stop, measured platform limits, logs and predicted-versus-measured outcomes. No automatic physical-motion commands from this planning session. |

## Selecting among paths

Reject infeasible candidates first: collision/footprint, unsupported slope/tilt/clearance, invalid registration, missing required prediction, unknown swept space, dynamics or predicted stall. The existing feasibility code is a software starting point, not a validated physical safety certificate.

Rank remaining global routes by travel distance/time, validated terrain-cost evidence and uncertainty. Rank local trajectories by progress toward the route/subgoal, clearance margin, smoothness and terrain cost. Explicitly select a policy and units before assigning weights; do not invent weights or alter current experiments here. Battery energy may become a criterion after validation; existing motor energy remains a proxy. If no feasible path exists, stop and replan/observe/request operator intervention. Never relax hard safety solely to get a winning candidate.

The global planner outputs a path. The local planner/controller produces forward and angular velocity commands; a safety supervisor gates those commands. Validate sensing, localization, watchdog, limits and emergency-stop behavior as well as path scores.

## Current evidence and immediate scope

The completed audit reports offline image-cost routing, candidate scoring and new software boundaries (results/20261012_software_safety_hardening/REPORT.md). It does not demonstrate an integrated live global/local navigation stack, reliable physical terrain safety, validated absolute energy or autonomous exploration. Prior test counts are historical evidence, not rerun in this planning session. Current DINO results do not establish model superiority or within-surface terrain prediction.

Next single implementation milestone: **registered image map + robot pose + multiple feasible global routes to one chosen target**, first as an offline replay. Close this gate before activating a velocity-control integration. Continue research reporting alongside this sequence; report completion is not a substitute for navigation validation.

Plans: docs/plans/. Future captures: experiments/. Datasets: datasets/. Evaluation/replay evidence: results/. Weights: models/. No new capture, dataset, model or evaluation was produced by this documentation session. No runtime dependencies, controller configuration, scientific formulas or code changed. No commit/push.
