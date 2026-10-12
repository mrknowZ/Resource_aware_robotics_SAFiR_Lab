# Exact tip and missing-layer reproduction — PASS

Before: cell_cost used tilt_fraction <= hard_tilt_fraction. With the existing placeholder theta_tip_deg=30 and hard_tilt_fraction=1, a cell at exactly 30 degrees was passable. Default absent clearance/tilt became infinity/zero, permitting ranking without physical evidence.
After: absolute tilt at or beyond the configured boundary is rejected; supplied NaN/Inf clearance/tilt is rejected. The configured numeric limits were not changed. Default missing physical layers raise an error. An explicit reason-bearing offline research fallback may omit unavailable layers but cannot excuse invalid values, collisions or a failed exact endpoint.

Tests: ml/costmap/test_feasibility.py::test_exact_tip_angle_rejected and test_missing_default_safety_layers_rejected. planner_repro.log records 17 failures/1 pass before repair; gate_after.log records 18 passing. Existing algorithm fixtures now explicitly supply synthetic finite clearance/zero tilt; that data is confined to tests and labelled fixture. Real data was never filled to make a test pass.

Additional endpoint defect: run_route_session.Planner cleared a 7x7 neighborhood at both ends. transit_repro.log demonstrates unsafe endpoint acceptance and unknown-cell acceptance. transit_after.log demonstrates rejection. The search algorithm itself was retained.
