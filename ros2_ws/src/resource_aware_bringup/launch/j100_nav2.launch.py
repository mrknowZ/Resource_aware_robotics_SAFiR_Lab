import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import (
    DeclareLaunchArgument,
    GroupAction,
    IncludeLaunchDescription,
    OpaqueFunction,
)
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import PushRosNamespace, SetRemap


def launch_setup(context, *args, **kwargs):
    namespace = LaunchConfiguration('namespace').perform(context).strip('/')
    if not namespace:
        raise RuntimeError('namespace must not be empty')

    use_sim_time = LaunchConfiguration('use_sim_time')
    namespace_prefix = f'/{namespace}'

    package_share = get_package_share_directory('resource_aware_bringup')
    params_file = os.path.join(package_share, 'config', 'j100_nav2.yaml')
    nav2_launch = os.path.join(
        get_package_share_directory('nav2_bringup'),
        'launch',
        'navigation_launch.py',
    )

    return [
        GroupAction(
            actions=[
                PushRosNamespace(namespace),
                SetRemap(
                    src=(
                        f'{namespace_prefix}/local_costmap/'
                        'sensors/lidar3d_0/scan'
                    ),
                    dst=f'{namespace_prefix}/sensors/lidar3d_0/scan',
                ),
                SetRemap(
                    src=(
                        f'{namespace_prefix}/global_costmap/'
                        'sensors/lidar3d_0/scan'
                    ),
                    dst=f'{namespace_prefix}/sensors/lidar3d_0/scan',
                ),
                SetRemap(
                    src=f'{namespace_prefix}/map',
                    dst='/map',
                ),
                IncludeLaunchDescription(
                    PythonLaunchDescriptionSource(nav2_launch),
                    launch_arguments={
                        'namespace': namespace,
                        'use_sim_time': use_sim_time,
                        'params_file': params_file,
                        'use_composition': 'False',
                    }.items(),
                ),
            ]
        )
    ]


def generate_launch_description():
    return LaunchDescription(
        [
            DeclareLaunchArgument(
                'namespace',
                default_value='j100_0000',
                description='ROS namespace for the selected J100',
            ),
            DeclareLaunchArgument(
                'use_sim_time',
                default_value='true',
                choices=['true', 'false'],
                description='Use simulation time',
            ),
            OpaqueFunction(function=launch_setup),
        ]
    )
