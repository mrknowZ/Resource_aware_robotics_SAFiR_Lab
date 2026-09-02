# P1-B r02 stationary preflight

Result: PASS. Status: awaiting exact user approval.

- Gazebo Fortress warehouse GUI: open, mapped, and visually confirmed with the
  J100 visible.
- RViz2: open and visually confirmed with Global Status OK, RobotModel, TF,
  LiDAR3D LaserScan, SLAM map, local costmap, global costmap, and plan display.
- Robot stationarity: an independent six-second passive observer measured raw
  odometry displacement `1.31e-17 m`, filtered displacement `3.90e-08 m`, and
  zero nonzero command samples. The final controller output supplied 240 zero
  samples; silent upstream stages supplied no command.
- Watchdog: retained state `READY`; five stationary seconds observed; limits
  are 0.25 m/s, 0.40 rad/s, and 60 seconds.
- SLAM/map: transient-local freshness probe received the retained map and a
  strictly newer map from the sole publisher `slam_toolbox`.
- TF: repeated current `map -> base_link` transforms succeeded.
- LiDAR: 100 LaserScan samples arrived during the six-second passive probe.
- Nav2: controller, smoother, planner, behavior, BT navigator, waypoint
  follower, velocity smoother, local costmap, and global costmap are all
  independently `active [3]`.
- Costmaps: both delivered repeated current samples to the live selector.
- Runtime parameters: DWB, velocity_smoother, and platform controller all
  expose the registered 0.25/0.40 velocity and +/-0.50 acceleration limits;
  controller-side limit flags are true. Behavior plugins contain only `wait`.
- Command chain: the sole autonomous path is controller_server ->
  velocity_smoother -> twist_mux -> platform_velocity_controller. The direct
  platform topic has zero publishers; teleop, marker, joystick, direct-model,
  and behavior outputs are quarantined or disconnected. All requested bag
  topics are subscribed.
- Proposed goal: 1.0 m straight forward, map-frame x `1.000003687101208`, y
  approximately zero, yaw approximately zero. Its complete 0.36 m swept robot
  footprint is known free; both costmap centerlines are zero; occupied map
  cells remain at least 0.8 m away.

No navigation goal or velocity command has been sent. The supervisor has not
been started and the atomic send-guard file does not exist.
