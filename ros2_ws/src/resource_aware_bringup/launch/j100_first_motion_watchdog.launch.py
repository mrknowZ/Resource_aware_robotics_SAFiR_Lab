import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    watchdog_config = os.path.join(
        get_package_share_directory('resource_aware_bringup'),
        'config',
        'j100_first_motion_watchdog.yaml',
    )

    return LaunchDescription(
        [
            Node(
                package='resource_aware_bringup',
                executable='j100_first_motion_watchdog.py',
                namespace='j100_0000',
                name='first_motion_watchdog',
                output='screen',
                parameters=[watchdog_config],
            )
        ]
    )
