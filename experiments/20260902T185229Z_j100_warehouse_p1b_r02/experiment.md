# P1-B r02

Immutable experiment ID: `20260902T185229Z_j100_warehouse_p1b_r02`.

This record is preregistered for exactly one controlled 1–2 m J100 warehouse
simulation navigation attempt at commit `095f4c5`. The r01 directory and bag
are immutable and are not inputs to this runtime except as reviewed protocol
history.

No goal may be sent until the stationary preflight passes, a live-map goal is
shown to the user, and the user replies with the exact phrase
`SEND ONE SIMULATION GOAL`. Before that phrase, NavigateToPose sends, teleop,
manual velocity publication, and intentional movement remain prohibited.

The registered limits are 0.25 m/s linear, 0.40 rad/s angular, 60 seconds for
the goal, 1 second for downstream command stop, 2 seconds for odometry settle,
and a 2-second continuous stationary hold. Motion recovery actions remain
disabled. The watchdog must reach `READY` before approval and must provide a
formal `POST_GOAL_STOP_CONFIRMED` event plus normal exit for a valid success.

The stationary preflight passed and the main bag recorder is active. Gazebo and
RViz are open and were visually inspected; the robot, live map, scan, and both
costmaps are visible. The watchdog is `READY`, all nine required lifecycle
nodes are active, the map and TF are current, and an independent six-second
probe observed no active goal, no nonzero command, and negligible stationary
odometry drift.

The shortest qualifying live-map candidate is 1.0 m straight forward in the
`map` frame, from approximately `(0.000004, 0.000000, 0.000000)` to
`(1.000004, 0.000000, 0.000000)`. The 0.36 m swept footprint is known free in
the map and both costmaps, and mapped occupied cells remain at least 0.8 m from
the route centerline. No goal has been sent. The run is paused awaiting the
exact user approval phrase.
