"""ROS message fixtures only; no hardware interfaces or robot motion."""
import time
from types import SimpleNamespace
import numpy as np
import pytest
import rclpy
from sensor_msgs_py import point_cloud2
from geometry_msgs.msg import TransformStamped
from std_msgs.msg import Header
from terrain_geometry.node import TerrainMapper


@pytest.fixture
def mapper():
    rclpy.init()
    node = TerrainMapper()
    t = TransformStamped(); t.transform.rotation.w = 1.0
    node.tf = SimpleNamespace(lookup_transform=lambda *args: t)
    yield node
    node.destroy_node(); rclpy.shutdown()


def message(node):
    return point_cloud2.create_cloud_xyz32(
        Header(stamp=node.get_clock().now().to_msg(),frame_id=node.frame),
        np.array([[1,2,0],[1,2,.1],[1.1,2,.1]],dtype=np.float32))


def test_actual_ros_cloud_decode_and_duplicates(mapper):
    msg = message(mapper); mapper.receive(msg)
    assert mapper.received == 1 and len(mapper.frames[0][1]) == 3
    mapper.receive(msg)
    assert mapper.received == 1 and mapper.dropped == 1


def test_stale_cloud_rejected(mapper):
    msg = message(mapper); msg.header.stamp.sec -= 10
    mapper.receive(msg)
    assert not mapper.frames and mapper.dropped == 1


def test_stale_buffer_publishes_unknown_not_old_free_space(mapper):
    mapper.frames.append((time.monotonic()-10,np.array([[1,2,0]])))
    sent=[]
    mapper.cost_pub = SimpleNamespace(publish=sent.append)
    mapper.publish()
    assert not mapper.frames and set(sent[0].data) == {-1}


def test_clock_rewind_can_recover(mapper):
    mapper.last_header_ns=mapper.get_clock().now().nanoseconds+10**9
    mapper.receive(message(mapper))
    assert mapper.last_header_ns is None
    mapper.receive(message(mapper))
    assert mapper.received == 1
