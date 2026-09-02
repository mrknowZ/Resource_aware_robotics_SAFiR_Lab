# Post-run validation

- Classification: `aborted_for_safety` by registered precedence because a watchdog `ABORT` occurred.
- One-goal invariant: PASS. The failed-closed record has `send_goal_calls=0`; the accepted result has `send_goal_calls=1`; the atomic guard exists.
- Action result: `SUCCEEDED`, status 4.
- Bag readability: PASS. Sequential ROS deserialization completed, SQLite `PRAGMA quick_check` returned `ok`, and the database contains 654,372 messages.
- Required core topics: present, including clock, raw/filtered odometry, lidar, TF/static TF, map/metadata, costmaps, plan, command stages, action status/feedback, watchdog events, and lifecycle events.
- Path reproduction: PASS. The versioned analysis yields 0.7355654574410653 m using the registered ≥0.001 m increment filter from acceptance through the supervisor's 10-second post-terminal observation. Unfiltered sampled path is 0.7462136140181184 m.
- Map-growth reproduction: PASS. Acceptance and final analysis snapshots have identical geometry and byte-identical 301,297-cell data; changed cells and unknown-to-known cells are both zero.
- Stop observation: PASS independently. The 2.982-second post-abort bag window has 143 raw-odometry samples with zero displacement and 150 filtered samples with 1.0746e-6 m maximum displacement. This does not replace the missing watchdog `ABORT_STOP_CONFIRMED` event.
- Final cleanup: all task processes absent and domain-105 graph empty.
- Clean shutdown: FAIL because watchdog automatic stop confirmation/exit did not occur and the Gazebo GUI faulted during teardown.
- Architecture comparison: the observed controller-server → velocity-smoother → twist-mux → platform-controller path matched the Mermaid baseline; no architecture document was changed.

## Missing or limited evidence

- Exact full shell launch command lines and parent launch PIDs were not persisted.
- Configuration snapshots were not copied before execution; repository paths and SHA-256 hashes are preserved, but the dirty source state is not fully reconstructible from Git alone.
- The exact TF timestamp and individual local/global costmap timestamps used at goal selection were not written. The selector did persist current unique-stamp counts, and the send supervisor revalidated freshness.
- Minimum obstacle clearance along the *executed* trajectory is `not_available`: no versioned scan/TF/footprint derivation was preregistered or preserved. The goal-selection gate proves only mapped clearance ≥0.8 m for the selected swept route.
- Visual frame capture was inspected live but not retained as a versioned result artifact.
- No resource or GPU metrics were collected; GPU approval was absent.

