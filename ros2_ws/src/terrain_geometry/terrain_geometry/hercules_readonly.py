"""Read-only adapter for this HERCULES fork's sensor-local LiDAR returns.

Only getLidarData/simGetVehiclePose RPCs. No control, arming, reset or services.
Local source: UnrealLidarSensor.cpp shootLaser transforms hits to lidar body;
LidarSimple.hpp returns sensor-relative pose for non-external sensors.
Pose is queried near the scan receipt, not hardware synchronized or deskewed.
For visualization only. This adapter is not a research recording clock source.
"""
import sys
from pathlib import Path
import numpy as np
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import PointCloud2
from sensor_msgs_py import point_cloud2
from geometry_msgs.msg import TransformStamped
from std_msgs.msg import Header
from tf2_ros import TransformBroadcaster
from .core import transform


class ReadOnlyLidar(Node):
    def __init__(self):
        super().__init__('hercules_lidar_readonly')
        self.declare_parameter('python_client_path', str(Path.home()/'hercules_ws/HERCULES54/PythonClient'))
        self.declare_parameter('port',41452)
        self.declare_parameter('vehicle','Husky1')
        self.declare_parameter('lidar','lidar')
        sys.path.insert(0,self.get_parameter('python_client_path').value)
        import hercules_cosysairsim as airsim
        self.client = airsim.CarClient(ip='127.0.0.1',port=self.get_parameter('port').value,timeout_value=2)
        self.vehicle = self.get_parameter('vehicle').value; self.sensor = self.get_parameter('lidar').value
        self.pub = self.create_publisher(PointCloud2,'/terrain/input_points',2)
        self.tf = TransformBroadcaster(self); self.origin = None; self.last = None
        self.create_timer(.2,self.poll)
        self.get_logger().info('Read-only local simulator LiDAR; map origin is initial vehicle pose, Z up')

    @staticmethod
    def vec(v): return [v.x_val,v.y_val,v.z_val]

    @staticmethod
    def quat(q): return [q.x_val,q.y_val,q.z_val,q.w_val]

    def poll(self):
        try:
            scan = self.client.getLidarData(lidar_name=self.sensor,vehicle_name=self.vehicle)
            if not scan.time_stamp or scan.time_stamp == self.last:
                return
            pose = self.client.simGetVehiclePose(vehicle_name=self.vehicle)
            a = np.asarray(scan.point_cloud,dtype=float).reshape(-1,3)
            a = a[np.isfinite(a).all(axis=1) & (np.linalg.norm(a,axis=1) > .3)]
            if not len(a): return
            # Sensor FRD -> vehicle NED -> vehicle-origin NED -> local NWU.
            a = transform(a,self.vec(scan.pose.position),self.quat(scan.pose.orientation))
            a = transform(a,self.vec(pose.position),self.quat(pose.orientation))
            if self.origin is None: self.origin = np.array(self.vec(pose.position))
            a = (a-self.origin)*[1,-1,-1]
            position = (np.array(self.vec(pose.position))-self.origin)*[1,-1,-1]
            stamp = self.get_clock().now().to_msg()
            t = TransformStamped(); t.header = Header(stamp=stamp,frame_id='terrain_map'); t.child_frame_id='terrain_sensor'
            t.transform.translation.x,t.transform.translation.y,t.transform.translation.z = map(float,position)
            t.transform.rotation.w=1.0  # tracking position only; cloud is already transformed
            self.tf.sendTransform(t)
            self.pub.publish(point_cloud2.create_cloud_xyz32(t.header,a.astype(np.float32)))
            self.last=scan.time_stamp
        except Exception as exc:
            self.get_logger().warning(f'No simulator cloud: {exc}',throttle_duration_sec=5.0)


def main():
    rclpy.init(); node=ReadOnlyLidar()
    try: rclpy.spin(node)
    except KeyboardInterrupt: pass
    finally: node.destroy_node(); rclpy.try_shutdown()


if __name__ == '__main__':
    main()
