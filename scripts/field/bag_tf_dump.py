"""Read-only dump of every distinct TF edge (tf and tf_static) in a rosbag2. Usage: python3 scripts/field/bag_tf_dump.py <bag_dir>"""
import sys, math, rosbag2_py
from rclpy.serialization import deserialize_message
from rosidl_runtime_py.utilities import get_message
r = rosbag2_py.SequentialReader(); r.open(rosbag2_py.StorageOptions(uri=sys.argv[1], storage_id='sqlite3'), rosbag2_py.ConverterOptions('cdr','cdr'))
seen=set()
while r.has_next():
    t, raw, _ = r.read_next()
    if not t.endswith('tf_static') and not t.endswith('/tf'): continue
    m = deserialize_message(raw, get_message('tf2_msgs/msg/TFMessage'))
    for tr in m.transforms:
        k=(t.split('/')[-1], tr.header.frame_id, tr.child_frame_id)
        if k in seen: continue
        seen.add(k); p=tr.transform.translation; q=tr.transform.rotation
        print(f"{k[0]:10s} {tr.header.frame_id:>20s} -> {tr.child_frame_id:22s} xyz=({p.x:.3f},{p.y:.3f},{p.z:.3f}) q=({q.x:.3f},{q.y:.3f},{q.z:.3f},{q.w:.3f})")
