"""Simulation-only Clearpath wrapper for the controlled J100 motion profile.

The installed/generated Clearpath launch files remain read-only. Node-qualified
remaps quarantine every known competing command source while preserving the
single intended controller_server -> velocity_smoother -> twist_mux path.
"""

import os

from ament_index_python.packages import (
    get_package_prefix,
    get_package_share_directory,
)
from launch import LaunchDescription
from launch.actions import (
    GroupAction,
    IncludeLaunchDescription,
    OpaqueFunction,
    SetLaunchConfiguration,
)
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import FindExecutable, PathJoinSubstitution
from launch_ros.actions import SetRemap


NAMESPACE = 'j100_0000'
CLEARPATH_SETUP = '/etc/clearpath'


def validate_profile(context, *args, **kwargs):
    del context, args, kwargs
    if os.environ.get('ROS_LOCALHOST_ONLY') != '1':
        raise RuntimeError(
            'Set ROS_LOCALHOST_ONLY=1 before using the simulation-only '
            'first-motion profile'
        )

    clearpath_packages = (
        'clearpath_common',
        'clearpath_control',
        'clearpath_gz',
        'clearpath_generator_common',
        'clearpath_generator_gz',
        'clearpath_platform_description',
    )
    unexpected_prefixes = {
        package: get_package_prefix(package)
        for package in clearpath_packages
        if get_package_prefix(package) != '/opt/ros/humble'
    }
    if unexpected_prefixes:
        raise RuntimeError(
            'The first-motion profile requires the clean installed Humble '
            f'Clearpath stack; unexpected overlays: {unexpected_prefixes}'
        )

    required_files = (
        os.path.join(CLEARPATH_SETUP, 'robot.yaml'),
        os.path.join(CLEARPATH_SETUP, 'robot.urdf.xacro'),
        os.path.join(
            CLEARPATH_SETUP,
            'platform',
            'launch',
            'platform-service.launch.py',
        ),
    )
    missing = [path for path in required_files if not os.path.isfile(path)]
    if missing:
        raise RuntimeError(
            f'first-motion simulation prerequisites are missing: {missing}'
        )
    return []


def generate_launch_description():
    package_share = get_package_share_directory('resource_aware_bringup')
    controller_config = os.path.join(
        package_share,
        'config',
        'j100_first_motion_control.yaml',
    )
    clearpath_simulation = os.path.join(
        get_package_share_directory('clearpath_gz'),
        'launch',
        'simulation.launch.py',
    )

    # This launch configuration is consumed by the nested Clearpath robot
    # description launch. It replaces only the simulation controller parameter
    # file and never writes to the installed/generated Clearpath setup.
    robot_description_command = [
        PathJoinSubstitution([FindExecutable(name='xacro')]),
        ' ',
        os.path.join(CLEARPATH_SETUP, 'robot.urdf.xacro'),
        ' is_sim:=true',
        f' gazebo_controllers:={controller_config}',
        f' namespace:={NAMESPACE}',
        ' use_fake_hardware:=false',
        ' use_manipulation_controllers:=true',
        ' use_platform_controllers:=true',
    ]

    isolated_prefix = f'/{NAMESPACE}/first_motion/isolated'
    disabled_prefix = f'/{NAMESPACE}/first_motion/disabled'

    return LaunchDescription(
        [
            OpaqueFunction(function=validate_profile),
            GroupAction(
                actions=[
                    SetLaunchConfiguration(
                        name='robot_description_command',
                        value=robot_description_command,
                    ),
                    # Gazebo GUI Teleop may still emit on Gazebo Transport, but
                    # its bridge output is quarantined away from twist_mux.
                    SetRemap(
                        src='cmd_vel_bridge:j100_0000/cmd_vel',
                        dst=f'{isolated_prefix}/gazebo_teleop_cmd_vel',
                    ),
                    # Quarantine the bridge's reverse ROS-to-Gazebo direction;
                    # /platform/cmd_vel can no longer bypass ros2_control.
                    SetRemap(
                        src='cmd_vel_bridge:/model/j100_0000/robot/cmd_vel',
                        dst=f'{isolated_prefix}/direct_model_cmd_vel',
                    ),
                    # Isolate the command publishers themselves and separately
                    # disconnect the corresponding stock mux inputs.
                    SetRemap(
                        src='twist_server_node:cmd_vel',
                        dst=f'{isolated_prefix}/marker_source_cmd_vel',
                    ),
                    SetRemap(
                        src='teleop_twist_joy_node:cmd_vel',
                        dst=f'{isolated_prefix}/joy_source_cmd_vel',
                    ),
                    SetRemap(
                        src='twist_mux:twist_marker_server/cmd_vel',
                        dst=f'{disabled_prefix}/marker_mux_input',
                    ),
                    SetRemap(
                        src='twist_mux:joy_teleop/cmd_vel',
                        dst=f'{disabled_prefix}/joy_mux_input',
                    ),
                    SetRemap(
                        src='twist_mux:rc_teleop/cmd_vel',
                        dst=f'{disabled_prefix}/rc_mux_input',
                    ),
                    IncludeLaunchDescription(
                        PythonLaunchDescriptionSource(clearpath_simulation),
                        launch_arguments={
                            'rviz': 'false',
                            'world': 'warehouse',
                            'setup_path': f'{CLEARPATH_SETUP}/',
                            'use_sim_time': 'true',
                            # Never regenerate or mutate /etc/clearpath.
                            'generate': 'false',
                            'x': '0.0',
                            'y': '0.0',
                            'z': '0.3',
                            'yaw': '0.0',
                        }.items(),
                    ),
                ]
            ),
        ]
    )
