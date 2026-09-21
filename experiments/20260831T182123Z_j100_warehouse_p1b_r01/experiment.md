# P1-B r01

This run executed the first controlled short-motion J100 simulation test. Every pre-motion gate passed, and exactly one live-map-selected 1.0 m NavigateToPose goal was accepted. Nav2 returned `SUCCEEDED`, but the watchdog subsequently latched `COMMAND_STOP_TIMEOUT`; classification is therefore `aborted_for_safety`, and P1-B did not pass.

The persisted selector proves an exactly free 0.36 m swept map-footprint corridor, clear local/global costmap footprints, and at least 0.8 m mapped-obstacle clearance at selection. The selection map stamp was 1866.402 simulation seconds and action acceptance was at bag time 2128.662 seconds. Although this was not immediate, the send gate revalidated map/costmap/TF/pose freshness, and offline comparison found the selection and last pre-acceptance maps byte-identical.

The complete human-readable record is the matching entry in `docs/status/EXPERIMENT_LOG.md`. Derived values are in `results/20260831T182123Z_j100_warehouse_p1b_r01/`.

Known acquisition limitations are recorded in `manifest.yaml` and `validation.md`; they must not be retroactively filled with guessed values.

