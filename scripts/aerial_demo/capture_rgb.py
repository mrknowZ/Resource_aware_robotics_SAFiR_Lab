#!/usr/bin/env python3
"""Capture exactly one ROS RGB frame; no control publishers or service calls."""
import argparse
import hashlib
import json
import time
from pathlib import Path

import numpy as np
from PIL import Image as PILImage


def decode_rgb(msg):
    channels = {'rgb8':3,'bgr8':3,'rgba8':4,'bgra8':4,'mono8':1}
    if msg.encoding not in channels: raise ValueError(f'Unsupported encoding: {msg.encoding}')
    c=channels[msg.encoding]
    if msg.width<=0 or msg.height<=0 or msg.step<msg.width*c: raise ValueError('Invalid dimensions/stride')
    raw=np.frombuffer(bytes(msg.data),dtype=np.uint8)
    if len(raw)!=msg.height*msg.step: raise ValueError('Invalid image payload length')
    a=raw.reshape(msg.height,msg.step)[:,:msg.width*c].reshape(msg.height,msg.width,c)
    if c==1:a=np.repeat(a,3,axis=2)
    elif msg.encoding.startswith('bgr'):a=a[:,:,:3][:,:,::-1]
    else:a=a[:,:,:3]
    return PILImage.fromarray(a.copy(),'RGB')


def main():
    import rclpy
    from sensor_msgs.msg import Image
    from rclpy.qos import qos_profile_sensor_data
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--topic',default='/drone/camera/downward/image_raw')
    p.add_argument('--output',type=Path,default=Path('experiments/aerial_demo/input'))
    p.add_argument('--timeout',type=float,default=60)
    args=p.parse_args();args.output.mkdir(parents=True,exist_ok=True)
    target=args.output/'uav_rgb.png';meta=args.output/'metadata.json'
    if target.exists() or meta.exists():raise SystemExit('Output exists; preserve it or choose a new directory.')
    rclpy.init();node=rclpy.create_node('aerial_demo_one_frame');frames=[]
    sub=node.create_subscription(Image,args.topic,lambda m:frames.append(m) if not frames else None,qos_profile_sensor_data)
    deadline=time.monotonic()+args.timeout
    try:
        while not frames and time.monotonic()<deadline:rclpy.spin_once(node,timeout_sec=0.2)
        if not frames:raise SystemExit('No camera frame received before timeout; simulation unchanged.')
        msg=frames[0];im=decode_rgb(msg);im.save(target)
        with PILImage.open(target) as check:check.verify()
        metadata={'topic':args.topic,'frame_id':msg.header.frame_id,'width':msg.width,'height':msg.height,
                  'encoding':msg.encoding,'stamp':{'sec':msg.header.stamp.sec,'nanosec':msg.header.stamp.nanosec},
                  'received_wall_ns':time.time_ns(),'sha256':hashlib.sha256(target.read_bytes()).hexdigest(),
                  'note':'Timestamp/frame reported by existing ROS bridge; no camera calibration or exposure-time synchronization claimed.'}
        meta.write_text(json.dumps(metadata,indent=2)+'\n');print(json.dumps(metadata))
    finally:
        node.destroy_node();rclpy.shutdown()


if __name__=='__main__':main()
