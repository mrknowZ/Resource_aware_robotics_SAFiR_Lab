# Energy status boundary — PASS; scientific energy readiness PARTIAL

ml/energy/status.py defines validated_measurement, terminal_VI_estimate, motor_proxy, unavailable. Records require finite joules for available energy; validated_measurement requires evidence. Unavailable has no numeric measurement. This schema labels validity; it cannot independently verify a caller's evidence.

Current field E_batt_J = terminal_VI_estimate; E_batt_drive_J = terminal_VI_estimate with idle_subtracted=true; E_motor_J = motor_proxy, not validated battery energy. Metadata explicitly sets overall_status=PARTIAL and absolute_scale_validated=false. build_trajectory_labels emits this metadata and uses subtract_idle for E_batt_drive_J. subtract_idle preserves E - P_idle*t exactly and rejects a second subtraction; it does not rescale or clamp negative driving-energy estimates. Route sheets label motor energy as a proxy in joules. The multiobjective uniform energy stand-in retains its explicit PLACEHOLDER source label; it is not a measured battery result.

Evidence: test_energy_status_and_idle_once; final_labels.xml (42 existing energy/terrain-label tests); golden raw-label checks unchanged. No current scale, efficiency, idle power, energy model or scientific target was calibrated or altered. Absolute energy remains PARTIAL, requiring independent measurement evidence.
