# Unknown-cell audit — PASS (audited active readers)

- ml/costmap/costmap.py: finite nonnegative costs, contiguous path, valid bounds/resolution; unknown cells stay impassable.
- ml/costmap/multiobjective.py: no implicit missing physical evidence; supplied layers finite; abs tilt boundary; stalled speed rejected. Missing area predictor with active area weight rejected.
- ml/trajectory/geometry.py: unknown sampled surface remains NaN. ground_attitude no longer returns flat (0,0) for outside-map or fewer than six known ground cells; it raises. The existing explicit flat-attitude diagnostic mode remains labelled by its attitude field. No measured-label formulas changed.
- scripts/plan_multiobjective.py: removed replacement of unknown tilt with zero. plan_drive_paths preserves prediction/seen/obstacle masks and excludes infeasible baselines from waypoint exports.
- scripts/field/real_costmap_routes.py and route_sheet.py: removed nearest-valid endpoint relocation. Exact requested cells must pass; exports explicitly remain local/offline. Finite roughness is not proof of physical safety.
- scripts/plan_routes_from_topview.py: unknown/outside depth projections become blocked, with NaN clearance; clipped sampling is never sufficient to mark an outside route valid. Robot and drone traces go through the canonical sampled-line validator.
- scripts/search_routes.py: height/clearance known masks plus canonical intervening-cell validation before clearance ranking. Outputs carry feasibility and navigation_authorized=false.
- scripts/run_route_session.py: nonfinite clearance blocked; endpoint clearing removed; canonical gate before path shortening. Tests load its pure Planner AST, never the simulator client.
- scripts/build_costmap.py: uses the checked Dijkstra/profile functions. Grid.cell_of rejects OOB; nonfinite conversions fail rather than clamp. Legacy telemetry_dashboard is a documented CODEBASE_MAP trap, not an active planner.

Evidence: unknown_geometry_repro.log (5 failing boundary cases), area_repro.log, sampled_line_repro.log, transit_repro.log; final_focused.log (90 passing). The explicit cross-day fallback is in planner_eval_cross_day.py and is recorded as offline/non-navigation. No hidden fallback enables global navigation.
