import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    package_share = get_package_share_directory('resource_aware_bringup')
    rviz_config = os.path.join(package_share, 'rviz', 'real_jackal.rviz')

    return LaunchDescription([
        Node(
            package='rviz2',
            executable='rviz2',
            name='real_jackal_rviz',
            output='screen',
            arguments=['-d', rviz_config],
            parameters=[{'use_sim_time': False}],
            remappings=[
                ('/tf', '/j100_0751/tf'),
                ('/tf_static', '/j100_0751/tf_static'),
            ],
        )
    ])
