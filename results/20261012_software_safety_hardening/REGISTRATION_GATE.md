# Registration export gate — PASS; global registration remains UNVERIFIED

Supported statuses: local_verified, global_unverified, global_validated. Only global_validated may pass require_global_registration; route_record has no research override. Invalid WGS84 ranges and nonfinite coordinates are rejected.

Current real_costmap_routes always treats global registration as global_unverified. --export-global fails before model work; there is no command-line status override. Default routes contain local recorded-odometry waypoints only, local_verified plus global_unverified metadata, feasibility and navigation_authorized=false. Route sheets likewise remain relative/local diagnostics. The old GNSS fit remains a diagnostic, not a route-export permission; the saved example has 26.19 m RMS.

Evidence: ml/costmap/test_feasibility.py global-status/exact-endpoint fixtures; source real_costmap_routes.py. No navigation controller was enabled, no physical motion was issued, and no independently validated global registration was invented. A generic validated-status API requires external evidence; current production field caller cannot supply it.
