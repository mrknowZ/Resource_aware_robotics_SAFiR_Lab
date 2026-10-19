"""Passive PointCloud2 -> geometric layers. Never publishes control commands."""
from collections import deque
import json
import time

import numpy as np
import rclpy
from rclpy.node import Node
from rclpy.time import Time
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import PointCloud2, PointField
from sensor_msgs_py import point_cloud2
from nav_msgs.msg import OccupancyGrid
from std_msgs.msg import Header, String, ColorRGBA
from geometry_msgs.msg import Point
from visualization_msgs.msg import Marker
from .visualization import surface_mesh
from tf2_ros import Buffer, TransformListener, TransformException

from .core import Parameters, estimate, transform


class TerrainMapper(Node):
    def __init__(self):
        super().__init__('terrain_mapper')
        defaults = dict(input_topic='/terrain/input_points', fixed_frame='terrain_map',
                        tracking_frame='terrain_sensor', max_age_s=2.0, update_hz=2.0,
                        max_points=100000, max_frames=20, mesh_colour='slope', mesh_subdiv=1)
        defaults.update(vars(Parameters()))
        for key, value in defaults.items():
            self.declare_parameter(key, value)
        self.cfg = {k: self.get_parameter(k).value for k in defaults}
        self.geometry = Parameters(**{k: self.cfg[k] for k in vars(Parameters())})
        if (self.cfg['max_age_s'] <= 0 or self.cfg['update_hz'] <= 0
                or self.cfg['max_points'] < 1 or self.cfg['max_frames'] < 1):
            raise ValueError('invalid buffering parameters')
        self.frame = self.cfg['fixed_frame']
        self.tf = Buffer(); self.listener = TransformListener(self.tf, self)
        self.frames = deque(maxlen=self.cfg['max_frames'])
        self.center = np.zeros(2); self.dropped = 0; self.received = 0
        self.last_header_ns = None
        self.create_subscription(PointCloud2, self.cfg['input_topic'], self.receive, qos_profile_sensor_data)
        self.mesh_pub = self.create_publisher(Marker, '/terrain/surface_mesh', 2)
        self.surface_pub = self.create_publisher(PointCloud2, '/terrain/surface', 2)
        self.cost_pub = self.create_publisher(OccupancyGrid, '/terrain/costmap', 2)
        self.obstacle_pub = self.create_publisher(PointCloud2, '/terrain/obstacles', 2)
        self.status_pub = self.create_publisher(String, '/terrain/status', 2)
        self.create_timer(1.0/self.cfg['update_hz'], self.publish)
        self.get_logger().info('Passive terrain mapper ready; unobserved/stale cells stay unknown')

    def receive(self, msg):
        try:
            stamp = Time.from_msg(msg.header.stamp)
            age = (self.get_clock().now()-stamp).nanoseconds/1e9
            if stamp.nanoseconds <= 0 or age < -.1 or age > self.cfg['max_age_s']:
                raise ValueError('stale/future/zero cloud stamp')
            if self.last_header_ns is not None and stamp.nanoseconds <= self.last_header_ns:
                if stamp.nanoseconds < self.last_header_ns:
                    self.frames.clear()  # clock reset must not mix old and new epochs
                    self.last_header_ns = None
                raise ValueError('duplicate or out-of-order cloud')
            values = point_cloud2.read_points(msg, field_names=('x','y','z'), skip_nans=True)
            if isinstance(values, np.ndarray) and values.dtype.names:
                a = np.column_stack([values[k].ravel() for k in ('x','y','z')]).astype(float)
            else:
                a = np.asarray(list(values), dtype=float).reshape(-1,3)
            a = a[np.isfinite(a).all(axis=1)]
            if len(a) > self.cfg['max_points']:
                a = a[::int(np.ceil(len(a)/self.cfg['max_points']))]
            if msg.header.frame_id != self.frame:
                t = self.tf.lookup_transform(self.frame, msg.header.frame_id, stamp).transform
                a = transform(a, [t.translation.x,t.translation.y,t.translation.z],
                              [t.rotation.x,t.rotation.y,t.rotation.z,t.rotation.w])
            # Latest robot transform only centers the rolling window. Cloud points
            # above use the transform at acquisition time, never the latest pose.
            t = self.tf.lookup_transform(self.frame, self.cfg['tracking_frame'], Time())
            tf_age = (self.get_clock().now()-Time.from_msg(t.header.stamp)).nanoseconds/1e9
            if t.header.stamp.sec != 0 and not -.1 <= tf_age <= self.cfg['max_age_s']:
                raise ValueError('stale tracking transform')
            self.center = np.array([t.transform.translation.x,t.transform.translation.y])
            self.frames.append((time.monotonic(), a))
            self.last_header_ns = stamp.nanoseconds
            self.received += 1
        except (ValueError, TypeError, TransformException, AssertionError) as exc:
            self.dropped += 1
            self.get_logger().warning(f'Cloud rejected: {exc}', throttle_duration_sec=5.0)

    def publish(self):
        now = time.monotonic()
        while self.frames and now-self.frames[0][0] > self.cfg['max_age_s']:
            self.frames.popleft()
        a = np.concatenate([f[1] for f in self.frames]) if self.frames else np.empty((0,3))
        if len(a) > self.cfg['max_points']:
            a = a[::int(np.ceil(len(a)/self.cfg['max_points']))]
        g = estimate(a, self.center, self.geometry)
        header = Header(stamp=self.get_clock().now().to_msg(), frame_id=self.frame)
        m = OccupancyGrid(); m.header = header
        m.info.resolution = float(g['resolution']); m.info.width = g['cost'].shape[1]; m.info.height = g['cost'].shape[0]
        m.info.origin.position.x = float(g['origin'][0]); m.info.origin.position.y = float(g['origin'][1]); m.info.origin.orientation.w = 1.0
        m.data = g['cost'].ravel().tolist(); self.cost_pub.publish(m)
        vertices, colors = surface_mesh(g, self.geometry.slope_limit_deg, self.geometry.step_height_m,
                                        self.cfg['mesh_colour'], self.cfg['mesh_subdiv'])
        mesh = Marker(); mesh.header = header; mesh.ns = 'observed_terrain'; mesh.id = 0
        mesh.type = Marker.TRIANGLE_LIST; mesh.action = Marker.ADD if len(vertices) else Marker.DELETE
        mesh.pose.orientation.w = 1.0
        mesh.scale.x = mesh.scale.y = mesh.scale.z = 1.0
        mesh.color.a = 1.0
        mesh.lifetime.sec = int(np.ceil(self.cfg['max_age_s']))
        mesh.points = [Point(x=float(x),y=float(y),z=float(z)) for x,y,z in vertices]
        mesh.colors = [ColorRGBA(r=float(r),g=float(g),b=float(b),a=float(a)) for r,g,b,a in colors]
        self.mesh_pub.publish(mesh)
        yy, xx = np.where(g['cost'] >= 0)
        xyz = np.column_stack((g['origin'][0]+(xx+.5)*g['resolution'],
                               g['origin'][1]+(yy+.5)*g['resolution'], g['elevation'][yy,xx]))
        rows = np.column_stack((xyz, g['slope_deg'][yy,xx], g['obstacle_height'][yy,xx],
                                g['step_height'][yy,xx], g['cost'][yy,xx]))
        names = ['x','y','z','slope_deg','obstacle_height','step_height','cost']
        fields = [PointField(name=k,offset=4*i,datatype=PointField.FLOAT32,count=1) for i,k in enumerate(names)]
        self.surface_pub.publish(point_cloud2.create_cloud(header, fields, rows.astype(np.float32)))
        # Only returns in known hazardous cells, keeping true 3D structure visible.
        cells = np.floor((a[:,:2]-g['origin'])/g['resolution']).astype(int)
        inside = ((cells >= 0) & (cells < g['cost'].shape[0])).all(axis=1)
        c = cells[inside]; observed = a[inside]
        hazard = observed[g['cost'][c[:,1],c[:,0]] == 100]
        self.obstacle_pub.publish(point_cloud2.create_cloud_xyz32(header,hazard.astype(np.float32)))
        status = dict(domain='geometry_only', navigation_approved=False,
                      state='mapping' if len(a) else 'no_fresh_data', input_points=len(a),
                      known_cells=int((g['cost']>=0).sum()), hazard_cells=int((g['cost']==100).sum()),
                      received_clouds=self.received, rejected_clouds=self.dropped,
                      note='2.5D surface; no free-space ray tracing, negative-obstacle guarantee or overhang clearance')
        self.status_pub.publish(String(data=json.dumps(status)))


def main():
    rclpy.init(); node = TerrainMapper()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node(); rclpy.try_shutdown()
