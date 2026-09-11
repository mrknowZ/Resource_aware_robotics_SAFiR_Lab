#!/usr/bin/env python3
"""
hercules_multi_robot.launch.py
Unified ROS 2 launch file for HERCULES Heterogeneous Team (Husky UGV + Drone UAV)
Integrated with resource_aware_exploration, OctoMap mapping, and RViz2 visualization.
"""

import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.conditions import IfCondition
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    pkg_bringup = get_package_share_directory('resource_aware_bringup')
    rviz_config_path = os.path.join(pkg_bringup, 'rviz', 'hercules_multi_robot.rviz')

    # Arguments
    launch_rviz = DeclareLaunchArgument('launch_rviz', default_value='true', description='Launch RViz2 GUI')
    drone_port = DeclareLaunchArgument('drone_port', default_value='41451')
    husky_port = DeclareLaunchArgument('husky_port', default_value='41452')
    husky_api_control = DeclareLaunchArgument(
        'husky_api_control', default_value='false',
        description='true: drive Husky via ROS /cmd_vel. false: drive it with W/A/S/D in the Unreal window.')

    # 1. Unified HERCULES ROS Bridge (Odometry, Cameras, LiDAR, TF, Control)
    bridge_node = Node(
        package='resource_aware_bringup',
        executable='hercules_ros_bridge.py',
        name='hercules_ros_bridge',
        output='screen',
        parameters=[{
            'husky_port': LaunchConfiguration('husky_port'),
            'drone_port': LaunchConfiguration('drone_port'),
            'follow_altitude': 8.0,
            'auto_follow': False,
            'husky_api_control': LaunchConfiguration('husky_api_control')
        }]
    )

    # 2. Real-Time 3D & 2D Map Generation via OctoMap
    octomap_server = Node(
        package='octomap_server',
        executable='octomap_server_node',
        name='octomap_server',
        output='screen',
        parameters=[{
            'resolution': 0.30,
            'frame_id': 'map',
            'sensor_model.max_range': 30.0,
            'sensor_model.hit': 0.7,
            'sensor_model.miss': 0.4,
            'sensor_model.min': 0.12,
            'sensor_model.max': 0.97,
            'latch': False
        }],
        remappings=[
            ('cloud_in', '/hercules/lidar/octomap_in'),
            ('projected_map', '/map')
        ]
    )

    # 3. Static TF: map -> world_ned
    static_tf_map = Node(
        package='tf2_ros',
        executable='static_transform_publisher',
        name='map_to_world_ned',
        arguments=['0', '0', '0', '0', '0', '0', 'map', 'world_ned']
    )

    # 4. RViz2 Visualization GUI
    rviz_node = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2_multi_robot',
        output='screen',
        arguments=['-d', rviz_config_path],
        condition=IfCondition(LaunchConfiguration('launch_rviz'))
    )

    ld = LaunchDescription()
    ld.add_action(launch_rviz)
    ld.add_action(drone_port)
    ld.add_action(husky_port)
    ld.add_action(husky_api_control)

    ld.add_action(bridge_node)
    ld.add_action(octomap_server)
    ld.add_action(static_tf_map)
    ld.add_action(rviz_node)

    return ld
