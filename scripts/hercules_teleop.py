#!/usr/bin/env python3
"""
hercules_teleop.py
Continuous keyboard teleop for the HERCULES Husky UGV + Drone UAV.

Unlike a tap-to-nudge console, this node republishes the current command at
20 Hz so the HERCULES bridge never times out mid-drive. Hold a key to move,
release it (no key for ~0.6 s) and the vehicle coasts to a stop.
"""

import sys
import select
import termios
import tty
import time

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from std_srvs.srv import Trigger, SetBool
from std_msgs.msg import String

HELP = """
============================================================
 HERCULES teleop  (hold a key to move, release to stop)
============================================================
  DRONE UAV  (this console)      HUSKY UGV
   t     : takeoff                Drive the Husky with W/A/S/D
   g     : land                   in the Unreal PIE window
   i / k : forward / back         (click the viewport first,
   j / l : yaw left / right        Shift+F1 frees the mouse).
   r / f : up / down
   y     : toggle follow-husky    If the bridge was launched with
   space : stop everything         husky_api_control:=true, then
   q     : quit                    w/a/s/d here drive it instead.
============================================================
"""

PUB_HZ = 20.0
HOLD_TIMEOUT = 0.6          # s since last keypress before a command decays
DRONE_SPEED = 2.0          # m/s for translation keys
DRONE_YAW = 0.8           # rad/s


class Teleop(Node):
    def __init__(self):
        super().__init__('hercules_teleop')
        self.pub_husky = self.create_publisher(Twist, '/cmd_vel', 10)
        self.pub_drone = self.create_publisher(Twist, '/drone/cmd_vel', 10)
        self.cli_takeoff = self.create_client(Trigger, '/drone/takeoff')
        self.cli_land = self.create_client(Trigger, '/drone/land')
        self.cli_follow = self.create_client(SetBool, '/drone/set_follow_husky')
        self.create_subscription(String, '/drone/status', self._status_cb, 10)

        self.husky_speed = 1.5
        self.h_lin = 0.0
        self.h_ang = 0.0
        self.d_vx = self.d_vy = self.d_vz = self.d_yaw = 0.0
        self.last_key_t = 0.0
        self.was_active = False
        self.follow = False
        self.status = '--'

    def _status_cb(self, msg):
        self.status = msg.data

    def set_from_key(self, k):
        self.last_key_t = time.time()
        if k in '12345':
            self.husky_speed = int(k) * 0.5
            return
        if k == ' ':
            self.h_lin = self.h_ang = 0.0
            self.d_vx = self.d_vy = self.d_vz = self.d_yaw = 0.0
            return
        # husky
        if k == 'w': self.h_lin = self.husky_speed
        elif k == 's': self.h_lin = -self.husky_speed
        elif k == 'a': self.h_ang = 1.0
        elif k == 'd': self.h_ang = -1.0
        # drone
        elif k == 'i': self.d_vx = DRONE_SPEED
        elif k == 'k': self.d_vx = -DRONE_SPEED
        elif k == 'j': self.d_yaw = DRONE_YAW
        elif k == 'l': self.d_yaw = -DRONE_YAW
        elif k == 'r': self.d_vz = DRONE_SPEED
        elif k == 'f': self.d_vz = -DRONE_SPEED
        elif k == 't': self._call(self.cli_takeoff, Trigger.Request())
        elif k == 'g': self._call(self.cli_land, Trigger.Request())
        elif k == 'y':
            self.follow = not self.follow
            req = SetBool.Request(); req.data = self.follow
            self._call(self.cli_follow, req)

    def _call(self, cli, req):
        if cli.service_is_ready():
            cli.call_async(req)
        else:
            print(f"\n[warn] service {cli.srv_name} not available yet")

    def tick(self):
        now = time.time()
        key_active = (now - self.last_key_t) <= HOLD_TIMEOUT
        if not key_active:
            self.h_lin = self.h_ang = 0.0
            self.d_vx = self.d_vy = self.d_vz = self.d_yaw = 0.0

        # Only publish while active, or once on release to halt
        if key_active:
            self.was_active = True
            h = Twist(); h.linear.x = float(self.h_lin); h.angular.z = float(self.h_ang)
            self.pub_husky.publish(h)
            d = Twist()
            d.linear.x = float(self.d_vx); d.linear.y = float(self.d_vy)
            d.linear.z = float(self.d_vz); d.angular.z = float(self.d_yaw)
            self.pub_drone.publish(d)
        elif self.was_active:
            self.was_active = False
            h = Twist()
            self.pub_husky.publish(h)
            d = Twist()
            self.pub_drone.publish(d)

        sys.stdout.write(
            f"\r husky[v={self.h_lin:+.1f} w={self.h_ang:+.1f} spd={self.husky_speed:.1f}]"
            f"  drone[vx={self.d_vx:+.1f} vz={self.d_vz:+.1f} yaw={self.d_yaw:+.1f}]"
            f"  follow={self.follow}  {self.status[:30]:<30}"
        )
        sys.stdout.flush()


def main():
    settings = termios.tcgetattr(sys.stdin)
    rclpy.init()
    node = Teleop()
    print(HELP)
    period = 1.0 / PUB_HZ
    try:
        tty.setcbreak(sys.stdin.fileno())
        while rclpy.ok():
            r, _, _ = select.select([sys.stdin], [], [], period)
            if r:
                k = sys.stdin.read(1)
                if k == 'q':
                    break
                node.set_from_key(k)
            rclpy.spin_once(node, timeout_sec=0.0)
            node.tick()
    except KeyboardInterrupt:
        pass
    finally:
        termios.tcsetattr(sys.stdin, termios.TCSADRAIN, settings)
        for _ in range(5):
            node.pub_husky.publish(Twist())
            node.pub_drone.publish(Twist())
            time.sleep(0.02)
        node.destroy_node()
        rclpy.shutdown()
        print("\nteleop stopped.")


if __name__ == '__main__':
    main()
