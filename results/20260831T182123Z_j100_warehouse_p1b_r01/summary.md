# P1-B r01 summary

Exactly one 1.0 m forward NavigateToPose goal was selected from the live map, revalidated at the send gate, accepted, and returned `SUCCEEDED` in 3.361 seconds. Velocity maxima were 0.250000 m/s and 0.147368 rad/s; final platform-controller acceleration finite differences were 0.500000 m/s² and 0.500000 rad/s². There were three replans, no recovery, no TF/lifecycle failure before the safety pause, and no unexpected-motion event.

The watchdog then latched `COMMAND_STOP_TIMEOUT` because upstream `/cmd_vel_nav` did not emit a new post-terminal zero. Downstream command stages were fresh zero, and visual plus raw/filtered odometry evidence independently showed the robot stopped. Formal watchdog `ABORT_STOP_CONFIRMED` and automatic exit did not occur. The run is therefore `aborted_for_safety`; P1-B did not pass.

The map was byte-identical between acceptance and the final analysis snapshot, with zero changed or newly known cells. Minimum obstacle clearance along the executed trajectory is not available; only the live selection gate's ≥0.8 m mapped-clearance proof is persisted.

