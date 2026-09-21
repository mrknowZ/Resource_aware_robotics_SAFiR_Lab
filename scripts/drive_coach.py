#!/usr/bin/env python3
"""Live driving feedback: tells you whether the robot's motion is producing
usable training samples, while you drive.

The label pipeline accepts a sample only if, across the WHOLE label window
(+-patch_size/(2*speed), about +-1.25 s at 0.8 m/s), every pose interval has:
    speed  between 0.3 and 1.5 m/s
    |yaw rate| below 0.2 rad/s  (11.5 deg/s)
    pose gap under 0.3 s
One bad instant anywhere in that window discards the sample, which is why
stop-start driving and sharp turns produce nothing.

Read only: never takes control of the vehicle.
"""
import sys
import time

sys.path.append("/home/holetown/hercules_ws/HERCULES/PythonClient")
import hercules_cosysairsim as airsim

MIN_SPEED, MAX_SPEED = 0.3, 1.5
MAX_YAW = 0.2
WINDOW_S = 2.5          # must stay good for this long to yield a sample


def main():
    car = airsim.CarClient(port=41452)
    car.confirmConnection()
    print("speed target 0.6-1.2 m/s | steer gently | keep it steady\n")
    good_since = None
    samples = 0
    while True:
        st = car.getCarState("Husky1")
        speed = abs(st.speed)
        try:
            gz = abs(car.getImuData(imu_name="imu", vehicle_name="Husky1")
                     .angular_velocity.z_val)
        except Exception:
            gz = 0.0

        ok_speed = MIN_SPEED <= speed <= MAX_SPEED
        ok_yaw = gz <= MAX_YAW
        ok = ok_speed and ok_yaw

        now = time.time()
        if ok:
            good_since = good_since or now
            held = now - good_since
            if held >= WINDOW_S:
                samples += 1
                good_since = now      # count another window
        else:
            good_since = None
            held = 0.0

        if not ok_speed:
            why = "TOO SLOW - speed up" if speed < MIN_SPEED else "TOO FAST - ease off"
        elif not ok_yaw:
            why = "TURNING TOO HARD - straighten up"
        else:
            why = f"GOOD ({held:3.1f}s held)"

        bar = "#" * int(min(speed, 2.0) * 20)
        print(f"\rspeed {speed:4.2f} m/s |{bar:<40}| yaw {gz:4.2f}  {why:<32} "
              f"windows:{samples}", end="", flush=True)
        time.sleep(0.15)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nstopped")
