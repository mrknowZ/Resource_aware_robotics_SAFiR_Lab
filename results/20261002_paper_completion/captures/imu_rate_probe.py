#!/usr/bin/env python3
"""SIMULATION ONLY, getter calls only: genuine (value-changed) Husky1 IMU updates per second over 5 s.
The Husky IMU updates once per rendered frame, so this measures the simulator's render rate (GPU contention check).
Prints the rate; exit 0 if >= argv[1] (default 60), else 1."""
import sys, time
sys.path.insert(0, "/home/holetown/resource_aware_exploration/scripts")
import run_route_session as rrs
c = rrs.airsim.CarClient(port=41452, timeout_value=10); c.confirmConnection()
prev, n, t0 = None, 0, time.time()
while time.time() - t0 < 5:
    d = c.getImuData(vehicle_name="Husky1")
    v = (d.linear_acceleration.x_val, d.linear_acceleration.y_val, d.linear_acceleration.z_val,
         d.angular_velocity.x_val, d.angular_velocity.y_val, d.angular_velocity.z_val)
    if v != prev:
        n += 1; prev = v
r = n / (time.time() - t0)
print(f"parked genuine IMU updates/s {r:.1f}")
sys.exit(0 if r >= float(sys.argv[1] if len(sys.argv) > 1 else 60) else 1)
