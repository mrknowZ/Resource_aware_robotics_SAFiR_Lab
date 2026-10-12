# Planner feasibility audit — PASS (software boundary)

What happened: scoring accepted empty/invalid routes, default missing physical layers, and an exact tip boundary. A separate simulation transit planner actively cleared obstacles around its endpoints.
Cause: safety was partly represented by soft objective penalties, permissive defaults and endpoint repair.
Found by source tracing and failing fixtures: planner_repro.log, unknown_geometry_repro.log, area_repro.log, sampled_line_repro.log, transit_repro.log.
Fixed in ml/costmap/feasibility.py: canonical validate_path_feasibility returns is_feasible, reasons, warnings, minimum clearance, maximum slope/tilt, unknown/invalid fractions, NaN/Inf, bounds, registration and stall flags. require_feasible raises InfeasiblePath carrying that record. Sampled survey polylines check intervening cells through the same gate.

Call sites: multiobjective plan/candidate_paths/score_path/rerank; costmap.dijkstra/path_profile; plan_drive_paths; real_costmap_routes; route_sheet; search_routes; plan_routes_from_topview; run_route_session.Planner. build_costmap uses dijkstra/path_profile. Unsafe diagnostic straight baselines are recorded as rejected and excluded from waypoint exports. Simulation transit no longer clears endpoint neighborhoods.

Gate ordering: grid path checks run before path integration/geometry scoring and before export. Geometry-produced area and optional minimum clearance are validated before objective/ranking. A nonzero area weight requires its predictor. Required map layers must exist and be finite. Zero/negative speed_ratio rejects predicted stall. Requested start/goal cells must be reached exactly; out-of-bounds coordinates are never relocated to a free cell. Grid discretization still represents coordinates by their containing cell; this is not continuous swept-volume collision certification.

Existing configured limits and objective formulas are unchanged. Slope/tilt/clearance limits without evidence are explicitly inactive in generic offline checks; multiobjective defaults require physical clearance and tilt. One cross-day offline comparison explicitly records research_fallback because those layers do not exist. All field/survey route exports remain unauthorized for navigation.

Evidence: final_verified.xml (321 passed), final_focused.log (90 passed), planner_final.log (saved real-map routes cell-identical). No simulator, ROS publisher or physical robot/UAV command was run. No physical tip angle, footprint or global safety certification is established.
