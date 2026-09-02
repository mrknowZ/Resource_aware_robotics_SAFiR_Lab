#!/usr/bin/env python3
"""Reproduce the principal P1-B r01 metrics from its immutable ROS bag."""

import argparse
import json
import math
from pathlib import Path

import rosbag2_py
from rclpy.serialization import deserialize_message
from rosidl_runtime_py.utilities import get_message


STATUS_TOPIC = "/j100_0000/navigate_to_pose/_action/status"
FEEDBACK_TOPIC = "/j100_0000/navigate_to_pose/_action/feedback"
PLAN_TOPIC = "/j100_0000/plan"
WATCHDOG_TOPIC = "/j100_0000/first_motion_watchdog/event"
MAP_TOPIC = "/map"
RAW_ODOM_TOPIC = "/j100_0000/platform/odom"
FILTERED_ODOM_TOPIC = "/j100_0000/platform/odom/filtered"
COMMAND_TOPICS = {
    "/j100_0000/cmd_vel_nav": "twist",
    "/j100_0000/cmd_vel": "twist",
    "/j100_0000/platform/cmd_vel_unstamped": "twist",
    "/j100_0000/platform_velocity_controller/cmd_vel_out": "twist_stamped",
}


def stamp_seconds(stamp):
    return stamp.sec + stamp.nanosec * 1e-9


def yaw_from_quaternion(q):
    return math.atan2(
        2.0 * (q.w * q.z + q.x * q.y),
        1.0 - 2.0 * (q.y * q.y + q.z * q.z),
    )


def acceleration_metrics(rows):
    max_linear = 0.0
    max_angular = 0.0
    for previous, current in zip(rows, rows[1:]):
        delta = current[0] - previous[0]
        if delta < 0.001 or delta > 0.25:
            continue
        max_linear = max(max_linear, abs(current[1] - previous[1]) / delta)
        max_angular = max(max_angular, abs(current[2] - previous[2]) / delta)
    return {
        "max_abs_linear_mps": max((abs(row[1]) for row in rows), default=0.0),
        "max_abs_angular_radps": max((abs(row[2]) for row in rows), default=0.0),
        "max_finite_difference_linear_accel_mps2": max_linear,
        "max_finite_difference_angular_accel_radps2": max_angular,
    }


def odometry_stop_metrics(rows, start_ns, duration_ns):
    selected = [row for row in rows if start_ns <= row[0] <= start_ns + duration_ns]
    if not selected:
        return {"samples": 0}
    first = selected[0]
    return {
        "samples": len(selected),
        "span_sec": (selected[-1][0] - first[0]) * 1e-9,
        "max_displacement_m": max(
            math.hypot(row[1] - first[1], row[2] - first[2]) for row in selected
        ),
        "max_yaw_change_rad": max(
            abs(math.atan2(math.sin(row[3] - first[3]), math.cos(row[3] - first[3])))
            for row in selected
        ),
        "max_abs_linear_mps": max(abs(row[4]) for row in selected),
        "max_abs_angular_radps": max(abs(row[5]) for row in selected),
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("bag", type=Path)
    parser.add_argument("result", type=Path)
    args = parser.parse_args()

    reader = rosbag2_py.SequentialReader()
    reader.open(
        rosbag2_py.StorageOptions(uri=str(args.bag), storage_id="sqlite3"),
        rosbag2_py.ConverterOptions("", ""),
    )
    topic_types = {entry.name: entry.type for entry in reader.get_all_topics_and_types()}
    tracked = {
        STATUS_TOPIC,
        FEEDBACK_TOPIC,
        PLAN_TOPIC,
        WATCHDOG_TOPIC,
        MAP_TOPIC,
        RAW_ODOM_TOPIC,
        FILTERED_ODOM_TOPIC,
        *COMMAND_TOPICS,
    }
    message_classes = {
        topic: get_message(topic_types[topic]) for topic in tracked
    }

    message_count = 0
    active_ns = None
    terminal_ns = None
    terminal_status = None
    goal_uuid = None
    abort_ns = None
    feedback_recoveries = []
    plan_messages = 0
    watchdog_events = []
    raw_odom = []
    filtered_odom = []
    command_rows = {topic: [] for topic in COMMAND_TOPICS}
    current_map = None
    map_at_acceptance = None
    maps_after_terminal = []

    while reader.has_next():
        topic, serialized, bag_ns = reader.read_next()
        message_count += 1
        if topic not in tracked:
            continue
        message = deserialize_message(serialized, message_classes[topic])

        if topic == STATUS_TOPIC:
            for status in message.status_list:
                identifier = bytes(status.goal_info.goal_id.uuid).hex()
                if not identifier or set(identifier) == {"0"}:
                    continue
                if status.status in (1, 2, 3) and active_ns is None:
                    active_ns = bag_ns
                    goal_uuid = identifier
                    map_at_acceptance = current_map
                if identifier == goal_uuid and status.status in (4, 5, 6):
                    terminal_ns = bag_ns
                    terminal_status = status.status
            continue

        if topic == FEEDBACK_TOPIC:
            feedback_recoveries.append(int(message.feedback.number_of_recoveries))
            continue

        if topic == PLAN_TOPIC:
            if active_ns is not None and (terminal_ns is None or bag_ns <= terminal_ns):
                plan_messages += 1
            continue

        if topic == WATCHDOG_TOPIC:
            try:
                event = json.loads(message.data)
            except json.JSONDecodeError:
                event = {"state": "MALFORMED", "raw": message.data}
            watchdog_events.append(event)
            if event.get("state") == "ABORT" and abort_ns is None:
                abort_ns = bag_ns
            continue

        if topic == MAP_TOPIC:
            snapshot = {
                "bag_ns": bag_ns,
                "resolution": float(message.info.resolution),
                "width": int(message.info.width),
                "height": int(message.info.height),
                "origin": (
                    float(message.info.origin.position.x),
                    float(message.info.origin.position.y),
                ),
                "data": bytes((value + 256) % 256 for value in message.data),
                "known": sum(1 for value in message.data if value >= 0),
            }
            current_map = snapshot
            if terminal_ns is not None:
                maps_after_terminal.append(snapshot)
            continue

        if topic in (RAW_ODOM_TOPIC, FILTERED_ODOM_TOPIC):
            position = message.pose.pose.position
            row = (
                bag_ns,
                float(position.x),
                float(position.y),
                yaw_from_quaternion(message.pose.pose.orientation),
                float(message.twist.twist.linear.x),
                float(message.twist.twist.angular.z),
            )
            (raw_odom if topic == RAW_ODOM_TOPIC else filtered_odom).append(row)
            continue

        if topic in COMMAND_TOPICS:
            if COMMAND_TOPICS[topic] == "twist_stamped":
                command = message.twist
                time_sec = stamp_seconds(message.header.stamp)
            else:
                command = message
                time_sec = bag_ns * 1e-9
            command_rows[topic].append(
                (time_sec, float(command.linear.x), float(command.angular.z))
            )

    if active_ns is None or terminal_ns is None or abort_ns is None:
        raise RuntimeError("required goal/terminal/abort evidence is missing")

    analysis_end_ns = terminal_ns + 10_000_000_000
    path_rows = [row for row in filtered_odom if active_ns <= row[0] <= analysis_end_ns]
    threshold_path = 0.0
    unfiltered_path = 0.0
    for previous, current in zip(path_rows, path_rows[1:]):
        increment = math.hypot(current[1] - previous[1], current[2] - previous[2])
        unfiltered_path += increment
        if increment >= 0.001:
            threshold_path += increment

    final_maps = [entry for entry in maps_after_terminal if entry["bag_ns"] <= analysis_end_ns]
    final_map = final_maps[-1] if final_maps else None
    map_comparison = {"available": map_at_acceptance is not None and final_map is not None}
    if map_comparison["available"]:
        same_geometry = all(
            map_at_acceptance[key] == final_map[key]
            for key in ("resolution", "width", "height", "origin")
        )
        changed = None
        unknown_to_known = None
        if same_geometry:
            changed = sum(
                first != second
                for first, second in zip(map_at_acceptance["data"], final_map["data"])
            )
            unknown_to_known = sum(
                first == 255 and second != 255
                for first, second in zip(map_at_acceptance["data"], final_map["data"])
            )
        map_comparison.update(
            {
                "same_geometry": same_geometry,
                "byte_identical": same_geometry and map_at_acceptance["data"] == final_map["data"],
                "known_start": map_at_acceptance["known"],
                "known_final": final_map["known"],
                "changed_cells": changed,
                "unknown_to_known_cells": unknown_to_known,
            }
        )

    live_result = json.loads(args.result.read_text(encoding="utf-8"))
    goal = live_result["goal_pose"]
    final_pose = live_result["final_pose"]
    position_error = math.hypot(goal["x"] - final_pose["x"], goal["y"] - final_pose["y"])
    yaw_error = abs(
        math.atan2(
            math.sin(final_pose["yaw"] - goal["yaw"]),
            math.cos(final_pose["yaw"] - goal["yaw"]),
        )
    )

    output = {
        "bag_message_count": message_count,
        "goal_uuid": goal_uuid,
        "active_bag_timestamp_ns": active_ns,
        "terminal_bag_timestamp_ns": terminal_ns,
        "terminal_status": terminal_status,
        "analysis_cutoff": "10.0 simulation seconds after terminal status",
        "filtered_odom_path_m_increment_ge_0_001": threshold_path,
        "filtered_odom_unfiltered_sample_path_m": unfiltered_path,
        "completion_time_monotonic_wall_sec": live_result["completion_time_wall_sec"],
        "final_position_error_m": position_error,
        "final_yaw_error_rad": yaw_error,
        "plans": plan_messages,
        "replans": max(0, plan_messages - 1),
        "recoveries": max(feedback_recoveries, default=0),
        "commands": {
            topic: acceleration_metrics(rows) for topic, rows in command_rows.items()
        },
        "watchdog_event_states": [event.get("state") for event in watchdog_events],
        "watchdog_abort_reason": next(
            (event.get("reason") for event in watchdog_events if event.get("state") == "ABORT"),
            None,
        ),
        "post_abort_raw_odom": odometry_stop_metrics(raw_odom, abort_ns, 3_000_000_000),
        "post_abort_filtered_odom": odometry_stop_metrics(
            filtered_odom, abort_ns, 3_000_000_000
        ),
        "map_comparison": map_comparison,
    }
    print(json.dumps(output, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
