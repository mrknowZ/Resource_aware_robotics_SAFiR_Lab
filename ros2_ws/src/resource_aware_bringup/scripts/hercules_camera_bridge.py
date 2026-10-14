#!/home/holetown/hercules_ws/herculesvenv/bin/python3
"""
hercules_camera_bridge.py
Direct, reliable camera bridge for HERCULES multi-robot simulation:
- Streams Husky1 front_center camera
- Streams Drone1 forward camera (0) and downward camera (3)
- Publishes standard ROS 2 sensor_msgs/msg/Image for RViz2 and perception pipelines
"""

import sys
import os
import time
import numpy as np
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image

sys.path.append('/home/holetown/hercules_ws/HERCULES54/PythonClient')
import setup_path
import hercules_cosysairsim as airsim


class HerculesCameraBridge(Node):
    def __init__(self):
        super().__init__('hercules_camera_bridge')

        self.declare_parameter('husky_port', 41452)
        self.declare_parameter('drone_port', 41451)
        self.declare_parameter('rate_hz', 15.0)

        self.husky_port = self.get_parameter('husky_port').get_parameter_value().integer_value
        self.drone_port = self.get_parameter('drone_port').get_parameter_value().integer_value
        rate = self.get_parameter('rate_hz').get_parameter_value().double_value

        self.pub_husky_cam = self.create_publisher(
            Image,
            '/husky/camera/front/image_raw',
            10
        )
        self.pub_drone_fwd = self.create_publisher(
            Image,
            '/drone/camera/front/image_raw',
            10
        )
        self.pub_drone_down = self.create_publisher(
            Image,
            '/drone/camera/downward/image_raw',
            10
        )

        self.husky_client = None
        self.drone_client = None

        timer_period = 1.0 / max(1.0, rate)
        self.timer = self.create_timer(timer_period, self.capture_and_publish)
        self.get_logger().info("Hercules Camera Bridge initialized.")

    def ensure_connected(self):
        if self.husky_client is None:
            try:
                client = airsim.CarClient(port=self.husky_port)
                client.confirmConnection()
                self.husky_client = client
                self.get_logger().info("Connected to Husky1 camera client.")
            except Exception:
                self.husky_client = None

        if self.drone_client is None:
            try:
                client = airsim.MultirotorClient(port=self.drone_port)
                client.confirmConnection()
                self.drone_client = client
                self.get_logger().info("Connected to Drone1 camera client.")
            except Exception:
                self.drone_client = None

    def capture_and_publish(self):
        self.ensure_connected()
        now = self.get_clock().now().to_msg()

        # 1. Husky Front Camera
        if self.husky_client:
            try:
                responses = self.husky_client.simGetImages([
                    airsim.ImageRequest("front_center", airsim.ImageType.Scene, False, False)
                ], vehicle_name="Husky1")

                if responses and len(responses) > 0:
                    resp = responses[0]
                    if resp.width > 0 and resp.height > 0:
                        msg = Image()
                        msg.header.stamp = now
                        msg.header.frame_id = "Husky1/front_center_optical"
                        msg.height = resp.height
                        msg.width = resp.width
                        msg.encoding = "rgb8"
                        msg.is_bigendian = 0
                        msg.step = resp.width * 3
                        # In Cosys-AirSim image_data_uint8 contains raw uncompressed bytes or png
                        img_1d = np.frombuffer(resp.image_data_uint8, dtype=np.uint8)
                        if img_1d.size == resp.width * resp.height * 3:
                            msg.data = img_1d.tobytes()
                            self.pub_husky_cam.publish(msg)
            except Exception:
                self.husky_client = None

        # 2. Drone Cameras (Forward '0' and Downward '3')
        if self.drone_client:
            try:
                responses = self.drone_client.simGetImages([
                    airsim.ImageRequest("0", airsim.ImageType.Scene, False, False),
                    airsim.ImageRequest("3", airsim.ImageType.Scene, False, False)
                ], vehicle_name="Drone1")

                if responses and len(responses) >= 1:
                    # Forward
                    resp0 = responses[0]
                    if resp0.width > 0 and resp0.height > 0:
                        msg0 = Image()
                        msg0.header.stamp = now
                        msg0.header.frame_id = "Drone1/0_optical"
                        msg0.height = resp0.height
                        msg0.width = resp0.width
                        msg0.encoding = "rgb8"
                        msg0.is_bigendian = 0
                        msg0.step = resp0.width * 3
                        img0 = np.frombuffer(resp0.image_data_uint8, dtype=np.uint8)
                        if img0.size == resp0.width * resp0.height * 3:
                            msg0.data = img0.tobytes()
                            self.pub_drone_fwd.publish(msg0)

                    # Downward
                    if len(responses) >= 2:
                        resp3 = responses[1]
                        if resp3.width > 0 and resp3.height > 0:
                            msg3 = Image()
                            msg3.header.stamp = now
                            msg3.header.frame_id = "Drone1/3_optical"
                            msg3.height = resp3.height
                            msg3.width = resp3.width
                            msg3.encoding = "rgb8"
                            msg3.is_bigendian = 0
                            msg3.step = resp3.width * 3
                            img3 = np.frombuffer(resp3.image_data_uint8, dtype=np.uint8)
                            if img3.size == resp3.width * resp3.height * 3:
                                msg3.data = img3.tobytes()
                                self.pub_drone_down.publish(msg3)
            except Exception:
                self.drone_client = None


def main(args=None):
    rclpy.init(args=args)
    node = HerculesCameraBridge()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()
