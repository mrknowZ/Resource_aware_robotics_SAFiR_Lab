"""Read-only adapter for this HERCULES fork's sensor-local LiDAR returns.

Only getLidarData/simGetVehiclePose RPCs. No control, arming, reset or services.
Also draws the vehicles (/sim/vehicles, MarkerArray, terrain_map frame): the Husky as the Clearpath A200 meshes
(clearpath_platform_description, base_link + top chassis + 4 wheels), resting on the LiDAR ground under it, and the
drone as the Gazebo Fuel X3 UAV mesh (local file, parameter drone_mesh; a sphere if missing). Drone poses are per
vehicle origin, so the spawn offset from ~/Documents/AirSim/settings.json is added (as scripts/drone_follow.py).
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
from visualization_msgs.msg import Marker, MarkerArray
import json
import urllib.parse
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
        self.declare_parameter('drone','Drone1')
        self.declare_parameter('drone_port',41451)
        self.declare_parameter('drone_mesh',str(Path.home()/'.gz/fuel/fuel.ignitionrobotics.org/openrobotics/models/x3 uav/4/meshes/x3.dae'))
        self.declare_parameter('drone_scale',1.0)
        self.drone_name = self.get_parameter('drone').value
        try:
            self.drone_client = airsim.MultirotorClient(ip='127.0.0.1',port=self.get_parameter('drone_port').value,timeout_value=2)
        except Exception as exc:
            self.drone_client = None; self.get_logger().warning(f'No drone client: {exc}')
        self.spawn_off = np.zeros(3)
        try:
            veh = json.loads((Path.home()/'Documents/AirSim/settings.json').read_text()).get('Vehicles',{})
            sp = {n:np.array([float(veh.get(n,{}).get(a,0.0)) for a in 'XYZ']) for n in (self.vehicle,self.drone_name)}
            self.spawn_off = sp[self.drone_name]-sp[self.vehicle]
        except Exception as exc:
            self.get_logger().warning(f'Spawn offsets not read ({exc}); assuming 0')
        mesh = Path(self.get_parameter('drone_mesh').value)
        self.drone_uri = 'file://'+urllib.parse.quote(str(mesh)) if mesh.exists() else None
        self.veh_pub = self.create_publisher(MarkerArray,'/sim/vehicles',2)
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
            self.vehicles(t.header,a,position,pose.orientation)
            self.last=scan.time_stamp
        except Exception as exc:
            self.get_logger().warning(f'No simulator cloud: {exc}',throttle_duration_sec=5.0)

    A200 = 'package://clearpath_platform_description/meshes/a200/'
    WHEELS = [(.256,.2775),(.256,-.2775),(-.256,.2775),(-.256,-.2775)]   # wheelbase/2, track/2 (a200.urdf.xacro)
    BASE_ABOVE_GROUND = .1651-.03282                                      # wheel_radius - wheel_vertical_offset

    @staticmethod
    def nwu_quat(q):
        """NED quaternion -> the same rotation seen in NWU (x, -y, -z)."""
        return [q.x_val,-q.y_val,-q.z_val,q.w_val]

    @staticmethod
    def rotate(q,v):
        x,y,z,w = q; u = np.array([x,y,z]); v = np.asarray(v,float)
        return v+2*np.cross(u,np.cross(u,v)+w*v)

    def mesh(self,header,mid,uri,pos,q,scale=1.0,colour=None):
        m = Marker(); m.header = header; m.ns = 'vehicles'; m.id = mid
        m.type = Marker.MESH_RESOURCE; m.action = Marker.ADD; m.mesh_resource = uri
        m.mesh_use_embedded_materials = colour is None
        m.pose.position.x,m.pose.position.y,m.pose.position.z = map(float,pos)
        m.pose.orientation.x,m.pose.orientation.y,m.pose.orientation.z,m.pose.orientation.w = map(float,q)
        m.scale.x = m.scale.y = m.scale.z = float(scale)
        m.color.r,m.color.g,m.color.b,m.color.a = colour or (0.,0.,0.,0.)
        m.lifetime.sec = 2
        return m

    def vehicles(self,header,cloud,position,q_ned):
        arr = MarkerArray(); q = self.nwu_quat(q_ned)
        r = np.hypot(*(cloud[:,:2]-position[:2]).T)
        near = cloud[(r > .8) & (r < 3.)]
        ground = float(np.median(near[:,2])) if len(near) > 20 else position[2]-.4
        base = np.array([position[0],position[1],ground+self.BASE_ABOVE_GROUND])
        arr.markers.append(self.mesh(header,0,self.A200+'base_link.dae',base,q))
        arr.markers.append(self.mesh(header,1,self.A200+'top_chassis.dae',base,q,colour=(.95,.75,.05,1.)))
        for k,(x,y) in enumerate(self.WHEELS):
            arr.markers.append(self.mesh(header,2+k,self.A200+'wheel.dae',base+self.rotate(q,[x,y,.03282]),q))
        if self.drone_client is not None:
            try:
                d = self.drone_client.simGetVehiclePose(vehicle_name=self.drone_name)
                dp = (np.array(self.vec(d.position))+self.spawn_off-self.origin)*[1,-1,-1]
                dq = self.nwu_quat(d.orientation)
                if self.drone_uri:
                    arr.markers.append(self.mesh(header,10,self.drone_uri,dp,dq,self.get_parameter('drone_scale').value))
                else:
                    m = self.mesh(header,10,'',dp,dq,.6,(.2,.6,1.,1.)); m.type = Marker.SPHERE; arr.markers.append(m)
                tx = Marker(); tx.header = header; tx.ns = 'labels'; tx.id = 11; tx.type = Marker.TEXT_VIEW_FACING
                tx.pose.position.x,tx.pose.position.y,tx.pose.position.z = float(dp[0]),float(dp[1]),float(dp[2]+.8)
                tx.pose.orientation.w = 1.; tx.scale.z = .5; tx.color.r = tx.color.g = tx.color.b = tx.color.a = 1.
                tx.text = f'Drone1 {dp[2]-ground:.1f} m above ground'; tx.lifetime.sec = 2
                arr.markers.append(tx)
            except Exception as exc:
                self.get_logger().warning(f'No drone pose: {exc}',throttle_duration_sec=5.0)
        self.veh_pub.publish(arr)


def main():
    rclpy.init(); node=ReadOnlyLidar()
    try: rclpy.spin(node)
    except KeyboardInterrupt: pass
    finally: node.destroy_node(); rclpy.try_shutdown()


if __name__ == '__main__':
    main()
