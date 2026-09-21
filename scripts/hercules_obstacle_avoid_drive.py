#!/usr/bin/env python3
"""Drive Husky1 forward while steering around obstacles detected by its own LiDAR.

Built 2026-09-17 after two blind straight-line captures each drove into an
unseen obstacle within ~35-90s (real HERCULES campus terrain has real
buildings/geometry in the way). Replaces a constant `ros2 topic pub` cmd_vel
with a simple reactive controller: read Husky1's LiDAR each cycle, and if
anything is closer than --safety-dist in the forward corridor, slow down and
steer toward whichever side (left/right) has more clearance.

Connects directly to the Car RPC server (port 41452) via CarClient -- the
"Hero" SimMode runs a separate MultirotorRpcLibServer (41451, for Drone1) and
CarRpcLibServer (41452, for Husky1); Car-specific calls like setCarControls
only exist on the latter (see scripts/capture_recorder.py's fix for the same
two-server issue). LiDAR/pose are common VehicleClient APIs present on both,
but CarControls needs the vehicle's own server.

Steering sign calibrated empirically 2026-09-17: positive steering -> yaw
increases -> turns right (AirSim NED body frame: x=forward, y=right), so to
avoid an obstacle clustered on the right (mean y > 0) steer left (negative),
and vice versa.
"""
import argparse
import sys
import time

sys.path.append('/home/holetown/hercules_ws/HERCULES/PythonClient')
import hercules_cosysairsim as airsim


def forward_clearance(points, corridor_half_width, min_valid_range,
                      min_obstacle_height=0.25):
    """Split LiDAR points (already filtered to points ahead) into left/right
    halves by body-frame y, and return (min_forward_dist, mean_y_of_closest_cluster).
    Points closer than min_valid_range are dropped -- guards against the
    self-collision / self-hit signature (near-zero-range returns) seen
    earlier this project on the drone's LiDAR."""
    # AirSim body frame is NED: +z is DOWN, so a point ABOVE the sensor has
    # NEGATIVE z and its height is -z. Without this height filter the flat ground
    # ahead is itself detected as an obstacle -- measured 2026-09-19: 1513 of 1917
    # forward points lay in z[-0.1,0.1) spanning x 0.20..7.26 m (the floor),
    # which pinned the controller in permanent braking. Real structure that run
    # sat at z < -0.3, x 6.5..10.9 m.
    ahead = [(x, y, z) for x, y, z in points
             if x > 0.2 and abs(y) < corridor_half_width
             and (x * x + y * y) ** 0.5 > min_valid_range
             and (-z) > min_obstacle_height]
    if not ahead:
        return None, 0.0
    # Rank by true euclidean range, not by x alone. Ranking by x reported a point
    # that is barely ahead but metres off to the SIDE (x~0.2, |y| up to the
    # corridor width) as "obstacle at 0.2 m", which pinned the vehicle in
    # permanent emergency braking -- observed 2026-09-19: 424/424 control ticks
    # stuck in STOP+TURN, 0.11 m travelled in 120 s.
    ahead.sort(key=lambda p: (p[0] * p[0] + p[1] * p[1]) ** 0.5)
    closest = ahead[0]
    min_dist = (closest[0] * closest[0] + closest[1] * closest[1]) ** 0.5
    # Mean y across the nearest cluster (first few points) tells us which side
    # the obstacle mostly sits on, so we know which way to steer away from it.
    cluster = ahead[:max(1, len(ahead) // 10)]
    mean_y = sum(p[1] for p in cluster) / len(cluster)
    return min_dist, mean_y


def main():
    ap = argparse.ArgumentParser(description="Reactive LiDAR-based obstacle avoidance drive for Husky1")
    ap.add_argument("--duration", type=float, default=90.0)
    ap.add_argument("--hz", type=float, default=10.0)
    ap.add_argument("--safety-dist", type=float, default=5.0, help="meters; start avoiding below this")
    ap.add_argument("--stop-dist", type=float, default=2.0, help="meters; brake if closer than this")
    ap.add_argument("--corridor-half-width", type=float, default=1.0, help="meters, body-frame y")
    ap.add_argument("--min-valid-range", type=float, default=0.3, help="meters; drop closer self-hits")
    ap.add_argument("--throttle", type=float, default=0.6)
    ap.add_argument("--turn-strength", type=float, default=0.6)
    args = ap.parse_args()

    c = airsim.CarClient(port=41452)
    c.confirmConnection()

    dt = 1.0 / args.hz
    start = time.time()
    ctrl = airsim.CarControls()

    print(f"Driving Husky1 for {args.duration}s with LiDAR obstacle avoidance "
          f"(safety={args.safety_dist}m, stop={args.stop_dist}m)...")

    while (time.time() - start) < args.duration:
        loop_start = time.time()

        lidar = c.getLidarData(lidar_name="lidar", vehicle_name="Husky1")
        pc = lidar.point_cloud
        points = list(zip(pc[0::3], pc[1::3], pc[2::3])) if len(pc) >= 3 else []

        min_dist, mean_y = forward_clearance(points, args.corridor_half_width, args.min_valid_range)

        t = time.time() - start
        if min_dist is None:
            ctrl.throttle = args.throttle
            ctrl.steering = 0.0
            ctrl.brake = 0.0
            status = "clear"
        elif min_dist < args.stop_dist:
            ctrl.throttle = 0.0
            ctrl.steering = -0.8 if mean_y > 0 else 0.8
            ctrl.brake = 0.3
            status = f"STOP+TURN obstacle at {min_dist:.2f}m (mean_y={mean_y:.2f})"
        elif min_dist < args.safety_dist:
            # Obstacle mostly on the right (mean_y > 0) -> steer left (negative).
            ctrl.throttle = args.throttle * 0.5
            ctrl.steering = -args.turn_strength if mean_y > 0 else args.turn_strength
            ctrl.brake = 0.0
            status = f"avoiding obstacle at {min_dist:.2f}m (mean_y={mean_y:.2f})"
        else:
            ctrl.throttle = args.throttle
            ctrl.steering = 0.0
            ctrl.brake = 0.0
            status = f"clear (nearest {min_dist:.2f}m)"

        c.setCarControls(ctrl, vehicle_name="Husky1")
        print(f"t={t:6.1f}s throttle={ctrl.throttle:.2f} steering={ctrl.steering:+.2f} -- {status}", flush=True)

        elapsed = time.time() - loop_start
        sleep_time = dt - elapsed
        if sleep_time > 0:
            time.sleep(sleep_time)

    ctrl.throttle = 0.0
    ctrl.steering = 0.0
    ctrl.brake = 1.0
    c.setCarControls(ctrl, vehicle_name="Husky1")
    print("Done.")


if __name__ == "__main__":
    main()
