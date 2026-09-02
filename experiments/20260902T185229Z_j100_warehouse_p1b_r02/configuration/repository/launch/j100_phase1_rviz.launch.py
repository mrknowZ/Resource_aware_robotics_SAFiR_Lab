import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    rviz_config = os.path.join(
        get_package_share_directory('resource_aware_bringup'),
        'rviz',
        'j100_nav2_phase1.rviz',
    )

    return LaunchDescription(
        [
            Node(
                package='rviz2',
                executable='rviz2',
                name='j100_nav2_phase1_rviz',
                output='screen',
                arguments=['-d', rviz_config],
                parameters=[{'use_sim_time': True}],
                remappings=[
                    ('/tf', '/j100_0000/tf'),
                    ('/tf_static', '/j100_0000/tf_static'),
                ],
            )
        ]
    )
