"""Offline timing/bias evidence; no ROS node, replay, or data correction."""
import argparse
import bisect
import json
import sqlite3
from pathlib import Path

import numpy as np
from rclpy.serialization import deserialize_message
from rosidl_runtime_py.utilities import get_message


def stamp(h):
    return h.stamp.sec*10**9+h.stamp.nanosec


def analyze(path):
    scans, odom_tf, imus, sensor_tf = [], [], [], []
    static_arrivals=[]
    with sqlite3.connect(Path(path).resolve().as_uri()+'?mode=ro',uri=True) as db:
        kinds={i:(n,t) for i,n,t in db.execute('SELECT id,name,type FROM topics')}
        for tid,arrival,data in db.execute('SELECT topic_id,timestamp,data FROM messages ORDER BY timestamp'):
            name,kind=kinds[tid]
            if kind not in ['sensor_msgs/msg/Imu','sensor_msgs/msg/LaserScan','tf2_msgs/msg/TFMessage']:continue
            msg=deserialize_message(data,get_message(kind))
            if kind=='sensor_msgs/msg/LaserScan':scans.append((stamp(msg.header),arrival))
            elif kind=='sensor_msgs/msg/Imu':
                g=msg.angular_velocity
                imus.append((stamp(msg.header),g.x,g.y,g.z))
            else:
                if name.endswith('/tf_static'):static_arrivals.append(arrival)
                for tf in msg.transforms:
                    if tf.header.frame_id=='odom' and tf.child_frame_id=='base_link':
                        odom_tf.append((stamp(tf.header),arrival))
                    if tf.header.frame_id=='odom' and tf.child_frame_id=='imu_0_link':
                        tr=tf.transform.translation
                        sensor_tf.append([tr.x,tr.y,tr.z])
    odom_tf.sort(); times=[x[0] for x in odom_tf]; waits=[]; outside=0
    for t,arrival in scans:
        j=bisect.bisect_left(times,t)
        if j==len(times) or j==0 and times[j]!=t:
            outside+=1;continue
        required=[odom_tf[j][1]]
        if times[j]!=t:required.append(odom_tf[j-1][1])
        if static_arrivals:required.append(min(static_arrivals))
        waits.append(max(0,(max(required)-arrival)/1e6))
    a=np.array(imus); thirds=[]
    for part in np.array_split(a,3):
        thirds.append({'samples':len(part),'mean_rad_s':part[:,1:].mean(axis=0).tolist(),
                       'std_rad_s':part[:,1:].std(axis=0).tolist()})
    return {'scans':len(scans),'scan_times_outside_recorded_odom_tf_range':outside,
            'bracketing_tf_arrival_wait_ms':{'max':max(waits),'p95':float(np.percentile(waits,95))},
            'timing_limit':'Offline storage-order estimate; not the live RViz callback queue or tf2 buffer.',
            'gyro_by_time_third':thirds,'odom_to_imu_max_translation_m':float(np.linalg.norm(sensor_tf,axis=1).max()),
            'interpretation':'No correction applied; source publisher, sensor model and clock services require live inspection.'}


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('bag');p.add_argument('output',type=Path)
    a=p.parse_args()
    with a.output.open('x') as f:json.dump(analyze(a.bag),f,indent=2);f.write('\n')
