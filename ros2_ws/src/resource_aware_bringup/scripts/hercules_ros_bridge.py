#!/home/holetown/hercules_ws/herculesvenv/bin/python3
"""
hercules_ros_bridge.py
Turnkey High-Performance ROS 2 Bridge for HERCULES Multi-Robot Simulation.
Streams:
- Husky & Drone Odometry and TF transforms
- Husky Front Camera, Drone Front Camera, Drone Downward Camera
- Husky 3D LiDAR point cloud (feeding OctoMap for real-time map generation)
- Teleoperation: /cmd_vel -> Husky controls, /drone/cmd_vel -> Drone flight
- Drone flight services: /drone/takeoff, /drone/land, /drone/set_follow_husky
"""

import math
import sys
import os
import time
import numpy as np

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist, TransformStamped
from nav_msgs.msg import Odometry
from sensor_msgs.msg import Image, PointCloud2, NavSatFix
from sensor_msgs_py import point_cloud2
from std_msgs.msg import Header, String
from std_srvs.srv import Trigger, SetBool
import tf2_ros

sys.path.append('/home/holetown/hercules_ws/HERCULES54/PythonClient')
import setup_path
import hercules_cosysairsim as airsim


def quat_to_rot_matrix(q):
    qx, qy, qz, qw = q
    return np.array([
        [1.0 - 2.0*(qy*qy + qz*qz), 2.0*(qx*qy - qz*qw),       2.0*(qx*qz + qy*qw)],
        [2.0*(qx*qy + qz*qw),       1.0 - 2.0*(qx*qx + qz*qz), 2.0*(qy*qz - qx*qw)],
        [2.0*(qx*qz - qy*qw),       2.0*(qy*qz + qx*qw),       1.0 - 2.0*(qx*qx + qy*qy)]
    ], dtype=np.float32)


class HerculesROSBridge(Node):
    def __init__(self):
        super().__init__('hercules_ros_bridge')

        self.declare_parameter('husky_port', 41452)
        self.declare_parameter('drone_port', 41451)
        self.declare_parameter('follow_altitude', 10.0)
        self.declare_parameter('auto_follow', False)
        # When False, the bridge does NOT take API control of the Husky and does
        # NOT send it CarControls. The Husky is then driven with W/A/S/D directly
        # in the Unreal PIE viewport (it is the FPV vehicle). The bridge still
        # publishes its odometry, TF, LiDAR and camera. Set True for autonomous
        # /cmd_vel control (needed for the planner work).
        self.declare_parameter('husky_api_control', False)

        self.husky_port = self.get_parameter('husky_port').get_parameter_value().integer_value
        self.drone_port = self.get_parameter('drone_port').get_parameter_value().integer_value
        self.target_alt = -abs(self.get_parameter('follow_altitude').get_parameter_value().double_value)
        self.auto_follow = self.get_parameter('auto_follow').get_parameter_value().bool_value
        self.husky_api_control = self.get_parameter('husky_api_control').get_parameter_value().bool_value
        self.last_auto_follow_time = 0.0

        self.husky_pos = [0.0, 0.0, 0.0]
        self.husky_rot = [0.0, 0.0, 0.0, 1.0]
        self.drone_pos = [0.0, 0.0, 0.0]
        self.drone_rot = [0.0, 0.0, 0.0, 1.0]

        # Publishers
        self.pub_husky_odom = self.create_publisher(Odometry, '/hercules_husky_node/Husky1/ground_truth/odom_local_ned', 10)
        self.pub_drone_odom = self.create_publisher(Odometry, '/hercules_drone_node/Drone1/ground_truth/odom_local_ned', 10)
        self.pub_husky_lidar = self.create_publisher(PointCloud2, '/hercules_husky_node/Husky1/lidar/points/lidar', 10)
        self.pub_drone_lidar = self.create_publisher(PointCloud2, '/hercules_drone_node/Drone1/lidar/points/lidar', 10)
        self.pub_merged_lidar = self.create_publisher(PointCloud2, '/hercules/lidar/merged_points', 10)
        self.pub_octomap_in = self.create_publisher(PointCloud2, '/hercules/lidar/octomap_in', 10)

        self.pub_husky_cam = self.create_publisher(Image, '/husky/camera/front/image_raw', 10)
        self.pub_drone_cam_down = self.create_publisher(Image, '/drone/camera/downward/image_raw', 10)
        self.pub_husky_gps = self.create_publisher(NavSatFix, '/husky/gps/fix', 10)
        self.pub_drone_gps = self.create_publisher(NavSatFix, '/drone/gps/fix', 10)
        self.visual_mode_publishers = {
            'husky_depth': self.create_publisher(Image, '/husky/camera/front/depth', 10),
            'drone_depth': self.create_publisher(Image, '/drone/camera/downward/depth', 10),
        }
        self.pub_drone_status = self.create_publisher(String, '/drone/status', 10)

        # TF Broadcaster
        self.tf_broadcaster = tf2_ros.TransformBroadcaster(self)

        # Subscriptions
        self.sub_cmd_vel = self.create_subscription(Twist, '/cmd_vel', self.cmd_vel_cb, 10)
        self.sub_drone_vel = self.create_subscription(Twist, '/drone/cmd_vel', self.drone_vel_cb, 10)

        # Services
        self.srv_takeoff = self.create_service(Trigger, '/drone/takeoff', self.takeoff_cb)
        self.srv_land = self.create_service(Trigger, '/drone/land', self.land_cb)
        self.srv_follow = self.create_service(SetBool, '/drone/set_follow_husky', self.follow_cb)

        # Internal clients
        self.husky_client = None
        self.drone_client = None
        self.connected = False
        self.is_airborne = False
        self.takeoff_commanded = False
        self.ground_z = None

        self.target_linear = 0.0
        self.target_angular = 0.0
        self.last_cmd_vel_time = 0.0

        self.drone_manual_vel = [0.0, 0.0, 0.0, 0.0]
        self.last_drone_cmd_time = 0.0
        self.drone_was_moving = False

        # Non-blocking connection check timer (1 Hz)
        self.conn_timer = self.create_timer(1.0, self.check_connection)

        # Fast telemetry loop (20 Hz)
        self.telem_timer = self.create_timer(0.05, self.telemetry_loop)

        # Sensor & Camera loop (10 Hz)
        self.sensor_timer = self.create_timer(0.1, self.sensor_loop)

        self.get_logger().info("Hercules ROS Bridge ready. Waiting for Unreal Engine Play...")

    def check_connection(self):
        if self.connected:
            return

        try:
            h_client = airsim.CarClient(port=self.husky_port, timeout_value=2)
            h_client.confirmConnection()

            d_client = airsim.MultirotorClient(port=self.drone_port, timeout_value=2)
            d_client.confirmConnection()

            # The CPHusky ignores setCarControls unless API control is enabled.
            # With husky_api_control False we deliberately leave it under Unreal
            # keyboard control (W/A/S/D in the PIE viewport).
            if self.husky_api_control:
                try:
                    h_client.enableApiControl(True, "Husky1")
                    self.get_logger().info("Husky1 under ROS /cmd_vel API control.")
                except Exception as exc:
                    self.get_logger().warn(f"Husky1 enableApiControl failed: {exc}")
            else:
                self.get_logger().info(
                    "Husky1 left under Unreal keyboard control (W/A/S/D in the "
                    "PIE window). Bridge still publishes its odom / TF / LiDAR.")

            self.husky_client = h_client
            self.drone_client = d_client
            self.connected = True
            self.get_logger().info(">>> CONNECTED TO HERCULES SIMULATION! <<<")
            self.get_logger().info("Both Husky1 and Drone1 clients confirmed.")
        except Exception:
            self.husky_client = None
            self.drone_client = None
            self.connected = False

    def cmd_vel_cb(self, msg: Twist):
        self.target_linear = msg.linear.x
        self.target_angular = msg.angular.z
        self.last_cmd_vel_time = time.time()

    def drone_vel_cb(self, msg: Twist):
        self.drone_manual_vel = [msg.linear.x, msg.linear.y, -msg.linear.z, msg.angular.z]
        self.last_drone_cmd_time = time.time()

    def takeoff_cb(self, req, resp):
        if not self.connected or not self.drone_client:
            resp.success = False
            resp.message = "Simulation not connected."
            return resp
        try:
            self.get_logger().info("Executing Drone Takeoff...")
            self.drone_client.enableApiControl(True, vehicle_name="Drone1")
            self.drone_client.armDisarm(True, vehicle_name="Drone1")
            self.takeoff_commanded = True
            self.drone_client.takeoffAsync(vehicle_name="Drone1").join()
            self.drone_client.moveToZAsync(self.target_alt, 2.0, vehicle_name="Drone1").join()
            self.drone_client.hoverAsync(vehicle_name="Drone1").join()
            self.is_airborne = True
            resp.success = True
            resp.message = f"Drone1 airborne at {-self.target_alt:.1f}m."
        except Exception as e:
            resp.success = False
            resp.message = str(e)
        return resp

    def land_cb(self, req, resp):
        if not self.connected or not self.drone_client:
            resp.success = False
            resp.message = "Simulation not connected."
            return resp
        try:
            self.get_logger().info("Executing Drone Land...")
            self.auto_follow = False
            self.drone_client.landAsync(vehicle_name="Drone1").join()
            self.drone_client.armDisarm(False, vehicle_name="Drone1")
            self.drone_client.enableApiControl(False, vehicle_name="Drone1")
            self.is_airborne = False
            self.takeoff_commanded = False
            resp.success = True
            resp.message = "Drone1 landed safely."
        except Exception as e:
            resp.success = False
            resp.message = str(e)
        return resp

    def follow_cb(self, req, resp):
        self.auto_follow = req.data
        if self.auto_follow and self.connected and self.drone_client and not self.is_airborne:
            try:
                self.get_logger().info("Follow enabled: taking off Drone1 to 10.0 m above Husky1.")
                self.drone_client.enableApiControl(True, vehicle_name="Drone1")
                self.drone_client.armDisarm(True, vehicle_name="Drone1")
                self.takeoff_commanded = True
                self.drone_client.takeoffAsync(vehicle_name="Drone1").join()
                self.drone_client.moveToZAsync(self.target_alt, 2.0, vehicle_name="Drone1").join()
                self.drone_client.hoverAsync(vehicle_name="Drone1").join()
                self.is_airborne = True
            except Exception as exc:
                self.auto_follow = False
                resp.success = False
                resp.message = f"Follow takeoff failed: {exc}"
                return resp
        resp.success = True
        resp.message = f"Auto-follow set to {self.auto_follow} at {-self.target_alt:.1f} m"
        return resp

    def telemetry_loop(self):
        if not self.connected:
            return

        now = self.get_clock().now().to_msg()

        # 1. Husky Telemetry & TF
        try:
            h_pose = self.husky_client.simGetVehiclePose("Husky1")
            pos = h_pose.position
            ori = h_pose.orientation

            if self.ground_z is None:
                # If vehicle is falling (>0.2 m/s downward), wait for touchdown before latching ground_z
                # Otherwise latch ground elevation (Husky base_link sits ~0.144m above ground plane).
                car_state = self.husky_client.getCarState("Husky1")
                if abs(car_state.speed) < 0.2 and abs(pos.z_val) < 100.0:
                    self.ground_z = float(pos.z_val) + 0.144

            effective_ground = self.ground_z if self.ground_z is not None else float(pos.z_val)

            # Convert NED to ROS (NWU): x -> x, y -> -y, z -> -(z_ned - ground_z)
            ros_x = float(pos.x_val)
            ros_y = float(-pos.y_val)
            ros_z = float(-(pos.z_val - effective_ground))
            ros_qx = float(ori.x_val)
            ros_qy = float(-ori.y_val)
            ros_qz = float(-ori.z_val)
            ros_qw = float(ori.w_val)

            self.husky_pos = [ros_x, ros_y, ros_z]
            self.husky_rot = [ros_qx, ros_qy, ros_qz, ros_qw]

            odom_msg = Odometry()
            odom_msg.header.stamp = now
            odom_msg.header.frame_id = "map"
            odom_msg.child_frame_id = "Husky1"
            odom_msg.pose.pose.position.x = ros_x
            odom_msg.pose.pose.position.y = ros_y
            odom_msg.pose.pose.position.z = ros_z
            odom_msg.pose.pose.orientation.x = ros_qx
            odom_msg.pose.pose.orientation.y = ros_qy
            odom_msg.pose.pose.orientation.z = ros_qz
            odom_msg.pose.pose.orientation.w = ros_qw
            self.pub_husky_odom.publish(odom_msg)

            try:
                h_gps = self.husky_client.getGpsData(vehicle_name="Husky1")
                fix = NavSatFix()
                fix.header.stamp = now
                fix.header.frame_id = "Husky1"
                fix.status.status = 0 if h_gps.is_valid else -1
                fix.status.service = 1
                fix.latitude = float(h_gps.gnss.geo_point.latitude)
                fix.longitude = float(h_gps.gnss.geo_point.longitude)
                fix.altitude = float(h_gps.gnss.geo_point.altitude)
                self.pub_husky_gps.publish(fix)
            except Exception:
                pass

            # Broadcast Husky TF
            tf_h = TransformStamped()
            tf_h.header.stamp = now
            tf_h.header.frame_id = "map"
            tf_h.child_frame_id = "Husky1"
            tf_h.transform.translation.x = ros_x
            tf_h.transform.translation.y = ros_y
            tf_h.transform.translation.z = ros_z
            tf_h.transform.rotation.x = ros_qx
            tf_h.transform.rotation.y = ros_qy
            tf_h.transform.rotation.z = ros_qz
            tf_h.transform.rotation.w = ros_qw
            self.tf_broadcaster.sendTransform(tf_h)

            # Apply Husky controls only when the bridge owns API control.
            if self.husky_api_control:
                ctrl = airsim.CarControls()
                # AirSim steering: +ve is RIGHT, ROS angular.z +ve is LEFT
                ctrl.steering = float(max(-1.0, min(1.0, -self.target_angular / 1.5)))
                fresh = (time.time() - self.last_cmd_vel_time) < 0.5
                lin = self.target_linear if fresh else 0.0
                ang = self.target_angular if fresh else 0.0
                if lin > 0.05:
                    ctrl.throttle = 1.0
                elif lin < -0.05:
                    ctrl.throttle = 1.0
                    ctrl.is_manual_gear = True
                    ctrl.manual_gear = -1
                elif abs(ang) > 0.05:
                    ctrl.throttle = 0.8
                else:
                    ctrl.throttle = 0.0
                self.husky_client.setCarControls(ctrl, vehicle_name="Husky1")
        except Exception:
            self.connected = False
            self.husky_client = None
            self.drone_client = None
            return

        # 2. Drone Telemetry & TF
        try:
            d_state = self.drone_client.getMultirotorState("Drone1")
            d_pos = d_state.kinematics_estimated.position
            d_ori = d_state.kinematics_estimated.orientation
            # In AirSim: Landed=0, Flying=1
            # Only trust landed_state==Flying once a takeoff has actually been
            # commanded -- otherwise a drone that is merely freefalling after
            # spawn can be misread as "successfully flying" and trigger
            # uncommanded auto_follow movement mid-fall.
            if d_state.landed_state == 1 and self.takeoff_commanded:
                self.is_airborne = True

            d_ros_x = float(d_pos.x_val)
            d_ros_y = float(-d_pos.y_val)
            ground_ref = self.ground_z if self.ground_z is not None else float(d_pos.z_val)
            d_ros_z = float(-(d_pos.z_val - ground_ref))
            d_ros_qx = float(d_ori.x_val)
            d_ros_qy = float(-d_ori.y_val)
            d_ros_qz = float(-d_ori.z_val)
            d_ros_qw = float(d_ori.w_val)

            self.drone_pos = [d_ros_x, d_ros_y, d_ros_z]
            self.drone_rot = [d_ros_qx, d_ros_qy, d_ros_qz, d_ros_qw]

            d_odom = Odometry()
            d_odom.header.stamp = now
            d_odom.header.frame_id = "map"
            d_odom.child_frame_id = "Drone1"
            d_odom.pose.pose.position.x = d_ros_x
            d_odom.pose.pose.position.y = d_ros_y
            d_odom.pose.pose.position.z = d_ros_z
            d_odom.pose.pose.orientation.x = d_ros_qx
            d_odom.pose.pose.orientation.y = d_ros_qy
            d_odom.pose.pose.orientation.z = d_ros_qz
            d_odom.pose.pose.orientation.w = d_ros_qw
            self.pub_drone_odom.publish(d_odom)

            try:
                d_gps = self.drone_client.getGpsData(vehicle_name="Drone1")
                fix = NavSatFix()
                fix.header.stamp = now
                fix.header.frame_id = "Drone1"
                fix.status.status = 0 if d_gps.is_valid else -1
                fix.status.service = 1
                fix.latitude = float(d_gps.gnss.geo_point.latitude)
                fix.longitude = float(d_gps.gnss.geo_point.longitude)
                fix.altitude = float(d_gps.gnss.geo_point.altitude)
                self.pub_drone_gps.publish(fix)
            except Exception:
                pass

            tf_d = TransformStamped()
            tf_d.header.stamp = now
            tf_d.header.frame_id = "map"
            tf_d.child_frame_id = "Drone1"
            tf_d.transform.translation.x = d_ros_x
            tf_d.transform.translation.y = d_ros_y
            tf_d.transform.translation.z = d_ros_z
            tf_d.transform.rotation.x = d_ros_qx
            tf_d.transform.rotation.y = d_ros_qy
            tf_d.transform.rotation.z = d_ros_qz
            tf_d.transform.rotation.w = d_ros_qw
            self.tf_broadcaster.sendTransform(tf_d)

            # Drone flight control
            if self.is_airborne:
                vx, vy, vz, wz = self.drone_manual_vel
                is_manual_cmd = (time.time() - self.last_drone_cmd_time) < 0.5
                is_moving = is_manual_cmd and (abs(vx) > 0.05 or abs(vy) > 0.05 or abs(vz) > 0.05 or abs(wz) > 0.05)

                if is_moving:
                    self.drone_was_moving = True
                    self.drone_client.moveByVelocityAsync(
                        vx, vy, vz, 0.15,
                        drivetrain=airsim.DrivetrainType.MaxDegreeOfFreedom,
                        yaw_mode=airsim.YawMode(True, math.degrees(wz)),
                        vehicle_name="Drone1"
                    )
                elif self.drone_was_moving:
                    # Halt and lock into stable hover once
                    self.drone_was_moving = False
                    self.drone_client.hoverAsync(vehicle_name="Drone1")
                elif self.auto_follow:
                    now_time = time.time()
                    if (now_time - self.last_auto_follow_time) > 1.0:
                        try:
                            hp = self.husky_client.simGetVehiclePose("Husky1").position
                            dx = hp.x_val - d_pos.x_val
                            dy = hp.y_val - d_pos.y_val
                            dist = math.sqrt(dx**2 + dy**2)
                            if dist > 0.5:
                                self.drone_client.moveToPositionAsync(
                                    hp.x_val, hp.y_val, self.target_alt,
                                    3.0, vehicle_name="Drone1"
                                )
                                self.last_auto_follow_time = now_time
                        except Exception:
                            pass
        except Exception as e:
            pass

    def sensor_loop(self):
        if not self.connected:
            return

        now = self.get_clock().now().to_msg()

        visual_modes = [
            ('Scene', airsim.ImageType.Scene),
            ('DepthPerspective', airsim.ImageType.DepthPerspective),
        ]

        def publish_visual(response, publisher, frame_id):
            if response.width <= 0 or response.height <= 0:
                return
            message = Image()
            message.header.stamp = now
            message.header.frame_id = frame_id
            message.height = response.height
            message.width = response.width
            if response.image_data_float:
                values = np.asarray(response.image_data_float, dtype=np.float32)
                if values.size != response.width * response.height:
                    return
                message.encoding = '32FC1'
                message.step = response.width * 4
                message.data = values.tobytes()
            else:
                data = bytes(response.image_data_uint8)
                channels = 3 if len(data) == response.width * response.height * 3 else 1
                message.encoding = 'rgb8' if channels == 3 else 'mono8'
                message.step = response.width * channels
                message.data = data
            publisher.publish(message)

        # 1. Husky front camera
        try:
            h_imgs = self.husky_client.simGetImages([
                airsim.ImageRequest("front_center", image_type,
                                     image_type == airsim.ImageType.DepthPerspective, False)
                for _, image_type in visual_modes
            ], vehicle_name="Husky1")
            for (mode, _), response in zip(visual_modes, h_imgs):
                if mode == 'Scene':
                    publish_visual(response, self.pub_husky_cam, 'Husky1')
                else:
                    publisher = self.visual_mode_publishers[f"husky_{mode.lower().replace('depthperspective', 'depth').replace('surfacenormals', 'normals').replace('disparitynormalized', 'disparity')}"]
                    publish_visual(response, publisher, 'Husky1')
        except Exception:
            pass

        # 2. Drone downward (nadir) camera -- AirSim camera "3" is bottom_center
        try:
            d_imgs_aux = self.drone_client.simGetImages([
                airsim.ImageRequest("3", image_type,
                                     image_type == airsim.ImageType.DepthPerspective, False)
                for _, image_type in visual_modes
            ], vehicle_name="Drone1")
            for (mode, _), response in zip(visual_modes, d_imgs_aux):
                if mode == 'Scene':
                    publish_visual(response, self.pub_drone_cam_down, 'Drone1')
                else:
                    publisher = self.visual_mode_publishers[f"drone_{mode.lower().replace('depthperspective', 'depth').replace('surfacenormals', 'normals').replace('disparitynormalized', 'disparity')}"]
                    publish_visual(response, publisher, 'Drone1')
        except Exception:
            pass

        merged_clouds = []

        # 3. Husky LiDAR data (Fixed coordinate frame: Z down -> Z up)
        try:
            lidar_data = self.husky_client.getLidarData(lidar_name="lidar", vehicle_name="Husky1")
            if len(lidar_data.point_cloud) >= 3:
                raw_pts = np.array(lidar_data.point_cloud, dtype=np.float32).reshape(-1, 3)
                mask = (raw_pts[:, 0] != 0.0) | (raw_pts[:, 1] != 0.0) | (raw_pts[:, 2] != 0.0)
                valid = raw_pts[mask]
                if len(valid) > 0:
                    # Convert NED vehicle frame to ROS vehicle frame:
                    # x_ros = x_ned, y_ros = -y_ned, z_ros = -z_ned
                    ros_pts = np.empty_like(valid)
                    ros_pts[:, 0] = valid[:, 0]
                    ros_pts[:, 1] = -valid[:, 1]
                    ros_pts[:, 2] = -valid[:, 2]

                    header = Header()
                    header.stamp = now
                    header.frame_id = "Husky1"
                    cloud_msg = point_cloud2.create_cloud_xyz32(header, ros_pts)
                    self.pub_husky_lidar.publish(cloud_msg)
                    self.pub_octomap_in.publish(cloud_msg)

                    # Transform to map frame for merged OctoMap
                    R_h = quat_to_rot_matrix(self.husky_rot)
                    map_pts_h = ros_pts @ R_h.T + np.array(self.husky_pos, dtype=np.float32)
                    merged_clouds.append(map_pts_h)
        except Exception:
            pass

        # 5. (removed) Drone/UAV LiDAR is not part of the current sensor contract --
        # HUSKY: RGB + depth + LiDAR + GPS, UAV: nadir RGB + nadir depth + GPS only.
        # Publishing (self.pub_drone_lidar) and the AirSim-side sensor are left in
        # place elsewhere; only this ROS publish path was removed here since it can
        # take effect without a simulator restart. See simulation/hercules/uav_husky/
        # config/pilot_leader_follower.json's Drone1.Sensors.lidar for the deeper,
        # sim-restart-required removal.

        # 6. Publish merged PointCloud to feed OctoMap
        if merged_clouds:
            try:
                merged_pts = np.vstack(merged_clouds)
                m_hdr = Header()
                m_hdr.stamp = now
                m_hdr.frame_id = "map"
                m_cloud = point_cloud2.create_cloud_xyz32(m_hdr, merged_pts)
                self.pub_merged_lidar.publish(m_cloud)
            except Exception:
                pass


def main(args=None):
    rclpy.init(args=args)
    node = HerculesROSBridge()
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
