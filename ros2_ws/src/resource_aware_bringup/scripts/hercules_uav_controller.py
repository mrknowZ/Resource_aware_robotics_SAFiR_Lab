#!/home/holetown/hercules_ws/herculesvenv/bin/python3
"""
hercules_uav_controller.py
ROS 2 Node controlling the UAV (Drone1) in HERCULES:
- Provides services and topics for Takeoff, Landing, Hover, and Teleoperation
- Coordinates autonomous aerial tracking above Husky1 to provide real-time aerial priors
- Subscribes to /drone/cmd_vel (Twist) for direct 3D flight teleop
"""

import math
import sys
import os
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry
from std_msgs.msg import String, Bool
from std_srvs.srv import Trigger, SetBool

# AirSim Python client for reliable multirotor flight commands
sys.path.append('/home/holetown/hercules_ws/HERCULES54/PythonClient')
import setup_path
import hercules_cosysairsim as airsim


class HerculesUAVController(Node):
    def __init__(self):
        super().__init__('hercules_uav_controller')

        self.declare_parameter('drone_host_port', 41451)
        self.declare_parameter('husky_host_port', 41452)
        self.declare_parameter('drone_name', 'Drone1')
        self.declare_parameter('husky_name', 'Husky1')
        self.declare_parameter('default_altitude', 8.0) # meters above ground (NED: -8.0)
        self.declare_parameter('auto_follow_husky', True)
        self.declare_parameter('follow_speed', 3.0)

        self.drone_port = self.get_parameter('drone_host_port').get_parameter_value().integer_value
        self.husky_port = self.get_parameter('husky_host_port').get_parameter_value().integer_value
        self.drone_name = self.get_parameter('drone_name').get_parameter_value().string_value
        self.husky_name = self.get_parameter('husky_name').get_parameter_value().string_value
        self.target_alt = -abs(self.get_parameter('default_altitude').get_parameter_value().double_value)
        self.auto_follow = self.get_parameter('auto_follow_husky').get_parameter_value().bool_value
        self.follow_speed = self.get_parameter('follow_speed').get_parameter_value().double_value

        self.drone_client = None
        self.husky_client = None
        self.is_airborne = False
        self.last_manual_cmd_time = 0.0
        self.manual_vel = [0.0, 0.0, 0.0, 0.0] # vx, vy, vz, yaw_rate

        # ROS 2 Subscriptions & Publishers
        self.sub_vel = self.create_subscription(
            Twist,
            '/drone/cmd_vel',
            self.cmd_vel_callback,
            10
        )

        self.pub_status = self.create_publisher(
            String,
            '/drone/status',
            10
        )

        # Services
        self.srv_takeoff = self.create_service(
            Trigger,
            '/drone/takeoff',
            self.takeoff_callback
        )
        self.srv_land = self.create_service(
            Trigger,
            '/drone/land',
            self.land_callback
        )
        self.srv_follow = self.create_service(
            SetBool,
            '/drone/set_follow_husky',
            self.set_follow_callback
        )

        # Connection setup
        self.connect_sim()

        # Control loop timer (10 Hz)
        self.timer = self.create_timer(0.1, self.control_loop)
        self.get_logger().info("Hercules UAV Controller initialized.")

    def connect_sim(self):
        try:
            self.drone_client = airsim.MultirotorClient(port=self.drone_port)
            self.drone_client.confirmConnection()
            self.husky_client = airsim.CarClient(port=self.husky_port)
            self.husky_client.confirmConnection()
            self.get_logger().info(f"Connected to AirSim RPC (Drone port {self.drone_port}, Husky port {self.husky_port})")
        except Exception as e:
            self.get_logger().warn(f"AirSim not yet reachable on ports {self.drone_port}/{self.husky_port}. Waiting for simulation Play...")

    def takeoff_callback(self, request, response):
        if not self.drone_client:
            self.connect_sim()
        if not self.drone_client:
            response.success = False
            response.message = "Could not connect to simulation."
            return response

        try:
            self.get_logger().info(f"Arming and taking off {self.drone_name}...")
            self.drone_client.enableApiControl(True, vehicle_name=self.drone_name)
            self.drone_client.armDisarm(True, vehicle_name=self.drone_name)
            self.drone_client.takeoffAsync(vehicle_name=self.drone_name).join()
            # Climb to default altitude
            self.drone_client.moveToZAsync(self.target_alt, 2.0, vehicle_name=self.drone_name).join()
            self.is_airborne = True
            response.success = True
            response.message = f"{self.drone_name} airborne at {-self.target_alt:.1f}m altitude."
        except Exception as e:
            response.success = False
            response.message = f"Takeoff failed: {str(e)}"
        return response

    def land_callback(self, request, response):
        if not self.drone_client:
            response.success = False
            response.message = "Not connected."
            return response

        try:
            self.get_logger().info(f"Landing {self.drone_name}...")
            self.auto_follow = False
            self.drone_client.landAsync(vehicle_name=self.drone_name).join()
            self.drone_client.armDisarm(False, vehicle_name=self.drone_name)
            self.is_airborne = False
            response.success = True
            response.message = f"{self.drone_name} landed safely."
        except Exception as e:
            response.success = False
            response.message = f"Landing failed: {str(e)}"
        return response

    def set_follow_callback(self, request, response):
        self.auto_follow = request.data
        response.success = True
        response.message = f"Auto-follow Husky set to {self.auto_follow}"
        self.get_logger().info(response.message)
        return response

    def cmd_vel_callback(self, msg: Twist):
        # Direct manual velocity override
        vx = msg.linear.x
        vy = msg.linear.y
        vz = -msg.linear.z  # NED: negative is up
        wz = msg.angular.z
        self.manual_vel = [vx, vy, vz, wz]
        self.last_manual_cmd_time = self.get_clock().now().nanoseconds / 1e9

    def control_loop(self):
        if not self.drone_client:
            self.connect_sim()
            return

        now = self.get_clock().now().nanoseconds / 1e9
        status_msg = String()

        try:
            state = self.drone_client.getMultirotorState(vehicle_name=self.drone_name)
            pos = state.kinematics_estimated.position
            landed = (state.landed_state == 1)

            if landed and not self.is_airborne:
                status_msg.data = f"Landed (x={pos.x_val:.1f}, y={pos.y_val:.1f}, z={-pos.z_val:.1f}m)"
                self.pub_status.publish(status_msg)
                return

            self.is_airborne = True

            # Check if recent manual velocity command was received (< 0.5s)
            if (now - self.last_manual_cmd_time) < 0.5:
                vx, vy, vz, wz = self.manual_vel
                self.drone_client.moveByVelocityAsync(
                    vx, vy, vz, 0.15,
                    drivetrain=airsim.DrivetrainType.MaxDegreeOfFreedom,
                    yaw_mode=airsim.YawMode(True, math.degrees(wz)),
                    vehicle_name=self.drone_name
                )
                status_msg.data = f"Manual Flying: vx={vx:.1f}, vy={vy:.1f}, vz={-vz:.1f}"
                self.pub_status.publish(status_msg)
                return

            # Autonomous Follow mode
            if self.auto_follow and self.husky_client:
                husky_pose = self.husky_client.simGetVehiclePose(vehicle_name=self.husky_name)
                hx = husky_pose.position.x_val
                hy = husky_pose.position.y_val

                dist = math.sqrt((hx - pos.x_val)**2 + (hy - pos.y_val)**2)
                # Fly overhead if distance > 0.5m
                if dist > 0.5:
                    self.drone_client.moveToPositionAsync(
                        hx, hy, self.target_alt,
                        self.follow_speed,
                        vehicle_name=self.drone_name
                    )
                status_msg.data = f"Tracking Husky1: dist={dist:.2f}m, alt={-pos.z_val:.1f}m"
            else:
                status_msg.data = f"Hovering at alt={-pos.z_val:.1f}m"

            self.pub_status.publish(status_msg)

        except Exception as e:
            pass


def main(args=None):
    rclpy.init(args=args)
    node = HerculesUAVController()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
