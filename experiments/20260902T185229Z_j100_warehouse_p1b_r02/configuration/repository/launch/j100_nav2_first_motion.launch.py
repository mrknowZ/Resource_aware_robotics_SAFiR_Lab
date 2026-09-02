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
from nav2_common.launch import RewrittenYaml


def launch_setup(context, *args, **kwargs):
    namespace = LaunchConfiguration('namespace').perform(context).strip('/')
    if namespace != 'j100_0000':
        raise RuntimeError(
            'The first-motion profile is approved only for namespace j100_0000'
        )
    if os.environ.get('ROS_LOCALHOST_ONLY') != '1':
        raise RuntimeError(
            'Set ROS_LOCALHOST_ONLY=1 before using the simulation-only '
            'first-motion profile'
        )

    namespace_prefix = f'/{namespace}'
    package_share = get_package_share_directory('resource_aware_bringup')
    params_file = os.path.join(
        package_share,
        'config',
        'j100_nav2_first_motion.yaml',
    )
    behavior_tree = os.path.join(
        package_share,
        'behavior_trees',
        'j100_first_motion_no_recovery.xml',
    )
    through_poses_behavior_tree = os.path.join(
        package_share,
        'behavior_trees',
        'j100_first_motion_through_poses_no_recovery.xml',
    )
    nav2_launch = os.path.join(
        get_package_share_directory('nav2_bringup'),
        'launch',
        'navigation_launch.py',
    )

    configured_params = RewrittenYaml(
        source_file=params_file,
        param_rewrites={
            'default_nav_to_pose_bt_xml': behavior_tree,
            'default_nav_through_poses_bt_xml': through_poses_behavior_tree,
        },
        convert_types=True,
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
                # behavior_server creates a cmd_vel publisher even though this
                # profile exposes only the non-motion Wait behavior. Keep that
                # output disconnected so it cannot bypass velocity_smoother.
                SetRemap(
                    src='behavior_server:cmd_vel',
                    dst=(
                        f'{namespace_prefix}/first_motion/isolated/'
                        'behavior_cmd_vel'
                    ),
                ),
                IncludeLaunchDescription(
                    PythonLaunchDescriptionSource(nav2_launch),
                    launch_arguments={
                        'namespace': namespace,
                        'use_sim_time': 'true',
                        'params_file': configured_params,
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
                description=(
                    'Fixed simulated J100 namespace; other values are rejected'
                ),
            ),
            OpaqueFunction(function=launch_setup),
        ]
    )
