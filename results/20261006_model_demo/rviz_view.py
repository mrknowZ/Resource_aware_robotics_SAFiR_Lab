#!/usr/bin/env python3
"""SIMULATION VIEW ONLY. Publish the demo's drone cost map and planned paths to RViz (frame 'map', x = East, y = North).

Reads files only; never talks to the simulator or any robot. Topics (latched):
  /demo/costmap      nav_msgs/OccupancyGrid  predicted Mz from the ResNet18 drone cost map (0..100 = Mz 0..1.6)
  /demo/obstacles    nav_msgs/OccupancyGrid  cells the planner refused (obstacles + 2.5 m inflation, fence, unknown)
  /demo/path_straight, /demo/path_planned  nav_msgs/Path
  /demo/markers      visualization_msgs/MarkerArray  start / goal
Run: source /opt/ros/humble/setup.bash; python3 rviz_view.py   (then rviz2 -d demo.rviz)
"""
import json
from pathlib import Path

import numpy as np
import rclpy
from geometry_msgs.msg import PoseStamped
from nav_msgs.msg import OccupancyGrid, Path as PathMsg
from rclpy.node import Node
from rclpy.qos import DurabilityPolicy, QoSProfile
from visualization_msgs.msg import Marker, MarkerArray

ROOT = Path(__file__).resolve().parents[2]
PLAN = ROOT / 'results/20261006_planner_models/plan_resnet18_s0_inflate2p5'
VMAX = 1.6  # same colour scale as drive_plan.png


def grid_msg(arr, grid, stamp):
    x0, y0, cell, rows, cols = grid
    m = OccupancyGrid()
    m.header.frame_id, m.header.stamp = 'map', stamp
    m.info.resolution, m.info.width, m.info.height = float(cell), int(cols), int(rows)
    m.info.origin.position.x, m.info.origin.position.y = float(x0), float(y0)
    m.info.origin.orientation.w = 1.0
    m.data = arr.astype(np.int8).ravel().tolist()  # row 0 = southmost (origin='lower' in drive_plan.png)
    return m


def path_msg(wps_en, stamp):
    p = PathMsg()
    p.header.frame_id, p.header.stamp = 'map', stamp
    for e, n in wps_en:
        ps = PoseStamped()
        ps.header = p.header
        ps.pose.position.x, ps.pose.position.y, ps.pose.position.z = float(e), float(n), 0.05
        ps.pose.orientation.w = 1.0
        p.poses.append(ps)
    return p


class View(Node):
    def __init__(self):
        super().__init__('demo_costmap_view')
        qos = QoSProfile(depth=1, durability=DurabilityPolicy.TRANSIENT_LOCAL)
        plan = json.loads((PLAN / 'drive_plan.json').read_text())
        cm = np.load(ROOT / plan['costmap_dir'] / 'costmap.npz')
        ob = np.load(PLAN / 'obstacles.npz')
        now = self.get_clock().now().to_msg()

        mean = cm['mean']
        cost = np.where(np.isfinite(mean), np.clip(mean / VMAX, 0, 1) * 100, -1)
        blocked = np.zeros(ob['obstacles'].shape, bool)
        for k in ('obstacles', 'fence', 'unknown'):
            blocked |= ob[k].astype(bool)
        self.msgs = [
            (self.create_publisher(OccupancyGrid, '/demo/costmap', qos), grid_msg(cost, cm['grid'], now)),
            (self.create_publisher(OccupancyGrid, '/demo/obstacles', qos),
             grid_msg(np.where(blocked, 100, 0), ob['grid'], now)),
        ]
        for name in ('straight', 'planned'):
            self.msgs.append((self.create_publisher(PathMsg, f'/demo/path_{name}', qos),
                              path_msg(plan['paths'][name]['waypoints_en'], now)))
        ma = MarkerArray()
        for i, (key, rgb) in enumerate((('start', (0.1, 0.9, 0.1)), ('goal', (0.9, 0.1, 0.1)))):
            mk = Marker()
            mk.header.frame_id, mk.header.stamp = 'map', now
            mk.ns, mk.id, mk.type, mk.action = 'demo', i, Marker.SPHERE, Marker.ADD
            mk.pose.position.x, mk.pose.position.y = map(float, plan['settings'][key])
            mk.pose.orientation.w = 1.0
            mk.scale.x = mk.scale.y = mk.scale.z = 1.0
            mk.color.r, mk.color.g, mk.color.b, mk.color.a = (*rgb, 1.0)
            ma.markers.append(mk)
        self.msgs.append((self.create_publisher(MarkerArray, '/demo/markers', qos), ma))
        for pub, msg in self.msgs:
            pub.publish(msg)
        self.get_logger().info(f"published cost map {mean.shape}, straight "
                               f"{plan['paths']['straight']['length_m']} m, planned {plan['paths']['planned']['length_m']} m")


def main():
    rclpy.init()
    node = View()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass


if __name__ == '__main__':
    main()
