#!/usr/bin/env python3
"""
hercules_twist_to_car_cmd.py
Translates ROS 2 geometry_msgs/msg/Twist (standard cmd_vel) into
airsim_interfaces/msg/CarControls for HERCULES / AirSim Husky UGV.
"""

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from airsim_interfaces.msg import CarControls


class HerculesTwistToCarCmd(Node):
    def __init__(self):
        super().__init__('hercules_twist_to_car_cmd')

        self.declare_parameter('cmd_vel_topic', 'cmd_vel')
        self.declare_parameter('car_cmd_topic', '/hercules_husky_node/Husky1/car_cmd')
        self.declare_parameter('max_linear_speed', 2.0)
        self.declare_parameter('max_angular_speed', 1.5)
        self.declare_parameter('command_timeout_sec', 0.5)
        self.declare_parameter('publish_rate_hz', 20.0)

        cmd_vel_topic = self.get_parameter('cmd_vel_topic').get_parameter_value().string_value
        car_cmd_topic = self.get_parameter('car_cmd_topic').get_parameter_value().string_value
        self.max_lin_speed = self.get_parameter('max_linear_speed').get_parameter_value().double_value
        self.max_ang_speed = self.get_parameter('max_angular_speed').get_parameter_value().double_value
        self.cmd_timeout = self.get_parameter('command_timeout_sec').get_parameter_value().double_value
        publish_rate = self.get_parameter('publish_rate_hz').get_parameter_value().double_value

        self.sub_cmd_vel = self.create_subscription(
            Twist,
            cmd_vel_topic,
            self.cmd_vel_callback,
            10
        )

        self.pub_car_cmd = self.create_publisher(
            CarControls,
            car_cmd_topic,
            10
        )

        self.current_twist = Twist()
        self.last_cmd_time = self.get_clock().now()

        timer_period = 1.0 / max(1.0, publish_rate)
        self.timer = self.create_timer(timer_period, self.timer_callback)

        self.get_logger().info(
            f"Initialized HerculesTwistToCarCmd bridge: {cmd_vel_topic} -> {car_cmd_topic}"
        )

    def cmd_vel_callback(self, msg: Twist):
        self.current_twist = msg
        self.last_cmd_time = self.get_clock().now()

    def timer_callback(self):
        time_since_last_cmd = (self.get_clock().now() - self.last_cmd_time).nanoseconds / 1e9

        ctrl = CarControls()
        ctrl.header.stamp = self.get_clock().now().to_msg()
        ctrl.header.frame_id = 'Husky1'

        if time_since_last_cmd > self.cmd_timeout:
            # Safe stop
            ctrl.throttle = 0.0
            ctrl.steering = 0.0
            ctrl.brake = 1.0
            ctrl.handbrake = False
            ctrl.manual = False
            self.pub_car_cmd.publish(ctrl)
            return

        vx = self.current_twist.linear.x
        wz = self.current_twist.angular.z

        # Steering: [-1.0, 1.0]
        steering = max(-1.0, min(1.0, wz / self.max_ang_speed))
        ctrl.steering = float(steering)

        if vx > 0.02:
            # Forward motion
            ctrl.throttle = float(min(1.0, vx / self.max_lin_speed))
            ctrl.brake = 0.0
            ctrl.manual = False
            ctrl.manual_gear = 1
        elif vx < -0.02:
            # Reverse motion
            ctrl.throttle = float(min(1.0, abs(vx) / self.max_lin_speed))
            ctrl.brake = 0.0
            ctrl.manual = True
            ctrl.manual_gear = -1
            ctrl.gear_immediate = True
        elif abs(wz) > 0.02:
            # In-place or low-speed turn
            ctrl.throttle = float(min(0.6, abs(wz) / self.max_ang_speed * 0.5))
            ctrl.brake = 0.0
            ctrl.manual = False
        else:
            # Neutral / stopped
            ctrl.throttle = 0.0
            ctrl.brake = 0.5
            ctrl.manual = False

        self.pub_car_cmd.publish(ctrl)


def main(args=None):
    rclpy.init(args=args)
    node = HerculesTwistToCarCmd()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
