#!/usr/bin/env python3
"""Select a conservative P1-B goal from the live map without publishing.

This run-scoped helper has subscriptions only.  It reads the current map,
global costmap, and map->base_link transform, then evaluates a short ordered
set of forward candidates.  A candidate is accepted only when its swept
0.36 m robot-footprint corridor is mapped free, occupied map cells stay at
least 0.8 m from the centerline, and the global-costmap centerline is zero.
"""

import argparse
from datetime import datetime, timezone
import json
import math
import sys
import time

import rclpy
from nav_msgs.msg import OccupancyGrid
from rclpy.duration import Duration
from rclpy.node import Node
from rclpy.qos import DurabilityPolicy, HistoryPolicy, QoSProfile, ReliabilityPolicy
from rclpy.time import Time
from rclpy.utilities import remove_ros_args
from tf2_ros import Buffer, TransformListener


MAP_QOS = QoSProfile(
    history=HistoryPolicy.KEEP_LAST,
    depth=1,
    reliability=ReliabilityPolicy.RELIABLE,
    durability=DurabilityPolicy.TRANSIENT_LOCAL,
)


def yaw_from_quaternion(quaternion):
    return math.atan2(
        2.0 * (quaternion.w * quaternion.z + quaternion.x * quaternion.y),
        1.0 - 2.0 * (quaternion.y * quaternion.y + quaternion.z * quaternion.z),
    )


def world_to_cell(grid, x_world, y_world):
    origin = grid.info.origin
    origin_yaw = yaw_from_quaternion(origin.orientation)
    dx = x_world - origin.position.x
    dy = y_world - origin.position.y
    cosine = math.cos(origin_yaw)
    sine = math.sin(origin_yaw)
    x_local = cosine * dx + sine * dy
    y_local = -sine * dx + cosine * dy
    column = int(math.floor(x_local / grid.info.resolution))
    row = int(math.floor(y_local / grid.info.resolution))
    if not (0 <= column < grid.info.width and 0 <= row < grid.info.height):
        return None
    return row, column


def value_at(grid, x_world, y_world):
    cell = world_to_cell(grid, x_world, y_world)
    if cell is None:
        return None
    row, column = cell
    return int(grid.data[row * grid.info.width + column])


def corridor_is_safe(
    grid,
    start_x,
    start_y,
    yaw,
    distance,
    clearance_radius,
    footprint_radius,
):
    resolution = float(grid.info.resolution)
    along_step = min(0.05, resolution)
    radial_step = min(0.05, resolution)
    samples = max(1, int(math.ceil(distance / along_step)))
    radial_samples = max(1, int(math.ceil(clearance_radius / radial_step)))
    for sample in range(samples + 1):
        along = distance * sample / samples
        center_x = start_x + along * math.cos(yaw)
        center_y = start_y + along * math.sin(yaw)
        for row_offset in range(-radial_samples, radial_samples + 1):
            for column_offset in range(-radial_samples, radial_samples + 1):
                offset_x = column_offset * radial_step
                offset_y = row_offset * radial_step
                radius = math.hypot(offset_x, offset_y)
                if radius > clearance_radius:
                    continue
                value = value_at(grid, center_x + offset_x, center_y + offset_y)
                # The full swept robot footprint must be mapped and free.
                if radius <= footprint_radius and value != 0:
                    return False, False
                # Unknown cells beyond the swept footprint are not obstacles;
                # occupied cells still must remain at least 0.8 m away.
                if value is not None and value >= 50:
                    return True, False
    return True, True


def costmap_footprint_corridor_is_clear(
    grid,
    start_x,
    start_y,
    yaw,
    distance,
    footprint_radius,
):
    samples = max(1, int(math.ceil(distance / 0.05)))
    radial_step = min(0.05, float(grid.info.resolution))
    radial_samples = max(1, int(math.ceil(footprint_radius / radial_step)))
    observed = []
    centerline_zero = True
    for sample in range(samples + 1):
        along = distance * sample / samples
        center_x = start_x + along * math.cos(yaw)
        center_y = start_y + along * math.sin(yaw)
        center_value = value_at(grid, center_x, center_y)
        if center_value != 0:
            centerline_zero = False
        for row_offset in range(-radial_samples, radial_samples + 1):
            for column_offset in range(-radial_samples, radial_samples + 1):
                offset_x = column_offset * radial_step
                offset_y = row_offset * radial_step
                if math.hypot(offset_x, offset_y) > footprint_radius:
                    continue
                value = value_at(grid, center_x + offset_x, center_y + offset_y)
                if value is None or value < 0:
                    return False, centerline_zero, observed
                observed.append(value)
                # Nav2 OccupancyGrid conversion uses 99 for inscribed and 100
                # for lethal cells; lower positive values are ordinary
                # inflation costs and are allowed away from the centerline.
                if value >= 99:
                    return False, centerline_zero, observed
    return True, centerline_zero, observed


class Selector(Node):
    def __init__(self):
        super().__init__('p1b_live_goal_selector')
        if not self.get_parameter('use_sim_time').value:
            raise RuntimeError('live goal selection requires use_sim_time:=true')
        self.map_message = None
        self.global_costmap = None
        self.local_costmap = None
        self.map_received_monotonic = None
        self.costmap_received_monotonic = None
        self.local_costmap_received_monotonic = None
        self.map_stamps = set()
        self.costmap_stamps = set()
        self.local_costmap_stamps = set()
        self.create_subscription(OccupancyGrid, '/map', self._on_map, MAP_QOS)
        self.create_subscription(
            OccupancyGrid,
            '/j100_0000/global_costmap/costmap',
            self._on_global_costmap,
            MAP_QOS,
        )
        self.create_subscription(
            OccupancyGrid,
            '/j100_0000/local_costmap/costmap',
            self._on_local_costmap,
            MAP_QOS,
        )
        self.tf_buffer = Buffer()
        self.tf_listener = TransformListener(self.tf_buffer, self)

    def _on_map(self, message):
        self.map_message = message
        self.map_received_monotonic = time.monotonic()
        self.map_stamps.add((message.header.stamp.sec, message.header.stamp.nanosec))

    def _on_global_costmap(self, message):
        self.global_costmap = message
        self.costmap_received_monotonic = time.monotonic()
        self.costmap_stamps.add((message.header.stamp.sec, message.header.stamp.nanosec))

    def _on_local_costmap(self, message):
        self.local_costmap = message
        self.local_costmap_received_monotonic = time.monotonic()
        self.local_costmap_stamps.add(
            (message.header.stamp.sec, message.header.stamp.nanosec)
        )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', required=True)
    parser.add_argument('--timeout-sec', type=float, default=15.0)
    parser.add_argument('--clearance-m', type=float, default=0.8)
    args = parser.parse_args(remove_ros_args(args=sys.argv)[1:])

    rclpy.init()
    node = Selector()
    deadline = time.monotonic() + args.timeout_sec
    transform = None
    local_transform = None
    selection_inputs_ready = False
    while time.monotonic() < deadline:
        rclpy.spin_once(node, timeout_sec=0.1)
        try:
            transform = node.tf_buffer.lookup_transform(
                'map',
                'base_link',
                Time(),
                timeout=Duration(seconds=0.05),
            )
            local_transform = node.tf_buffer.lookup_transform(
                'odom',
                'base_link',
                Time(),
                timeout=Duration(seconds=0.05),
            )
        except Exception:
            transform = None
            local_transform = None
        now = time.monotonic()
        streams_fresh = (
            node.map_received_monotonic is not None
            and now - node.map_received_monotonic <= 5.0
            and node.costmap_received_monotonic is not None
            and now - node.costmap_received_monotonic <= 2.0
            and node.local_costmap_received_monotonic is not None
            and now - node.local_costmap_received_monotonic <= 2.0
        )
        repeated_current_samples = (
            len(node.map_stamps) >= 2
            and len(node.costmap_stamps) >= 2
            and len(node.local_costmap_stamps) >= 2
        )
        if (
            node.map_message is not None
            and node.global_costmap is not None
            and node.local_costmap is not None
            and transform
            and local_transform
            and streams_fresh
            and repeated_current_samples
        ):
            selection_inputs_ready = True
            break

    result = {
        'selector': 'live occupancy map and global costmap',
        'clearance_requirement_m': args.clearance_m,
        'candidate_order_m': [1.0, 1.25, 1.5, 1.75, 2.0],
        'known_free_footprint_radius_m': 0.36,
        'selected': False,
    }
    if (
        node.map_message is None
        or node.global_costmap is None
        or node.local_costmap is None
        or transform is None
        or local_transform is None
        or len(node.map_stamps) < 2
        or len(node.costmap_stamps) < 2
        or len(node.local_costmap_stamps) < 2
        or not selection_inputs_ready
    ):
        missing = []
        if node.map_message is None:
            missing.append('/map')
        if node.global_costmap is None:
            missing.append('/j100_0000/global_costmap/costmap')
        if node.local_costmap is None:
            missing.append('/j100_0000/local_costmap/costmap')
        if len(node.map_stamps) < 2:
            missing.append('repeated/current /map samples')
        if len(node.costmap_stamps) < 2:
            missing.append('repeated/current global-costmap samples')
        if len(node.local_costmap_stamps) < 2:
            missing.append('repeated/current local-costmap samples')
        if transform is None:
            missing.append('map->base_link TF')
        if local_transform is None:
            missing.append('odom->base_link TF')
        if not selection_inputs_ready:
            missing.append('simultaneously fresh selection inputs')
        result['error'] = f'missing live inputs: {missing}'
    else:
        translation = transform.transform.translation
        start_yaw = yaw_from_quaternion(transform.transform.rotation)
        start_x = float(translation.x)
        start_y = float(translation.y)
        local_translation = local_transform.transform.translation
        local_start_x = float(local_translation.x)
        local_start_y = float(local_translation.y)
        local_start_yaw = yaw_from_quaternion(local_transform.transform.rotation)
        map_message = node.map_message
        known_count = sum(1 for value in map_message.data if value >= 0)
        free_count = sum(1 for value in map_message.data if value == 0)
        result.update(
            {
                'selection_wall_utc': datetime.now(timezone.utc).isoformat(),
                'selection_wall_monotonic_sec': time.monotonic(),
                'start_pose': {'x': start_x, 'y': start_y, 'yaw': start_yaw},
                'local_start_pose': {
                    'x': local_start_x,
                    'y': local_start_y,
                    'yaw': local_start_yaw,
                },
                'map_to_base_link_tf_stamp': {
                    'sec': transform.header.stamp.sec,
                    'nanosec': transform.header.stamp.nanosec,
                },
                'odom_to_base_link_tf_stamp': {
                    'sec': local_transform.header.stamp.sec,
                    'nanosec': local_transform.header.stamp.nanosec,
                },
                'map_stamp': {
                    'sec': map_message.header.stamp.sec,
                    'nanosec': map_message.header.stamp.nanosec,
                },
                'global_costmap_stamp': {
                    'sec': node.global_costmap.header.stamp.sec,
                    'nanosec': node.global_costmap.header.stamp.nanosec,
                },
                'local_costmap_stamp': {
                    'sec': node.local_costmap.header.stamp.sec,
                    'nanosec': node.local_costmap.header.stamp.nanosec,
                },
                'map_frame': map_message.header.frame_id,
                'map_resolution_m': float(map_message.info.resolution),
                'map_width_cells': int(map_message.info.width),
                'map_height_cells': int(map_message.info.height),
                'map_known_cells': known_count,
                'map_known_area_m2': known_count * map_message.info.resolution**2,
                'map_free_cells': free_count,
                'map_unique_stamps': len(node.map_stamps),
                'global_costmap_unique_stamps': len(node.costmap_stamps),
                'local_costmap_unique_stamps': len(node.local_costmap_stamps),
                'candidates': [],
            }
        )
        for distance in result['candidate_order_m']:
            footprint_free, obstacle_clear = corridor_is_safe(
                map_message,
                start_x,
                start_y,
                start_yaw,
                distance,
                args.clearance_m,
                result['known_free_footprint_radius_m'],
            )
            (
                global_costmap_clear,
                global_centerline_zero,
                global_cost_values,
            ) = (
                costmap_footprint_corridor_is_clear(
                    node.global_costmap,
                    start_x,
                    start_y,
                    start_yaw,
                    distance,
                    result['known_free_footprint_radius_m'],
                )
            )
            (
                local_costmap_clear,
                local_centerline_zero,
                local_cost_values,
            ) = (
                costmap_footprint_corridor_is_clear(
                    node.local_costmap,
                    local_start_x,
                    local_start_y,
                    local_start_yaw,
                    distance,
                    result['known_free_footprint_radius_m'],
                )
            )
            candidate = {
                'distance_m': distance,
                'map_footprint_corridor_known_free': footprint_free,
                'map_occupied_clearance_at_least_0_8m': obstacle_clear,
                'global_costmap_footprint_corridor_clear': global_costmap_clear,
                'global_costmap_centerline_zero': global_centerline_zero,
                'global_costmap_corridor_max': (
                    max(global_cost_values) if global_cost_values else None
                ),
                'local_costmap_footprint_corridor_clear': local_costmap_clear,
                'local_costmap_centerline_zero': local_centerline_zero,
                'local_costmap_corridor_max': (
                    max(local_cost_values) if local_cost_values else None
                ),
            }
            result['candidates'].append(candidate)
            if (
                footprint_free
                and obstacle_clear
                and global_costmap_clear
                and global_centerline_zero
                and local_costmap_clear
                and local_centerline_zero
                and not result['selected']
            ):
                goal_x = start_x + distance * math.cos(start_yaw)
                goal_y = start_y + distance * math.sin(start_yaw)
                result.update(
                    {
                        'selected': True,
                        'goal_pose': {'x': goal_x, 'y': goal_y, 'yaw': start_yaw},
                        'goal_distance_m': distance,
                        'final_yaw_change_rad': 0.0,
                        'reason': (
                            'Mostly-forward live-map candidate on known free warehouse floor; '
                            'the swept 0.36 m robot-footprint corridor is mapped free, '
                            'occupied map cells remain at least 0.8 m from the centerline, '
                            'both costmap centerlines are zero-valued, and neither '
                            'swept costmap footprint contains unknown, inscribed, or '
                            'lethal cells.'
                        ),
                    }
                )

    with open(args.output, 'w', encoding='utf-8') as output:
        json.dump(result, output, indent=2, sort_keys=True)
        output.write('\n')
    print(json.dumps(result, indent=2, sort_keys=True), flush=True)
    node.destroy_node()
    rclpy.shutdown()
    raise SystemExit(0 if result.get('selected') else 2)


if __name__ == '__main__':
    main()
