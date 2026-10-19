"""Mapper + RViz only. Input drivers/bridges are started separately."""
from pathlib import Path
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, ExecuteProcess
from launch.conditions import IfCondition
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description():
    share = Path(get_package_share_directory('terrain_geometry'))
    return LaunchDescription([
        DeclareLaunchArgument('config',default_value=str(share/'config/terrain.yaml')),
        DeclareLaunchArgument('rviz',default_value='true'),
        DeclareLaunchArgument('simulator',default_value='false'),
        DeclareLaunchArgument('mesh_colour',default_value='slope',description='slope or height'),
        DeclareLaunchArgument('mesh_subdiv',default_value='1',description='display quads per cell side (smoothing)'),
        DeclareLaunchArgument('rviz_config',default_value='terrain.rviz',description='file in share/terrain_geometry/rviz'),
        DeclareLaunchArgument('sim_python',default_value=str(Path.home()/'hercules_ws/herculesvenv/bin/python')),
        ExecuteProcess(cmd=[LaunchConfiguration('sim_python'),'-m','terrain_geometry.hercules_readonly'],
                       condition=IfCondition(LaunchConfiguration('simulator')),output='screen'),
        Node(package='terrain_geometry',executable='terrain_mapper',name='terrain_mapper',
             parameters=[LaunchConfiguration('config'),{'mesh_colour':LaunchConfiguration('mesh_colour'),
                                                      'mesh_subdiv':ParameterValue(LaunchConfiguration('mesh_subdiv'),value_type=int)}],output='screen'),
        Node(package='rviz2',executable='rviz2',name='terrain_rviz',
             arguments=['-d',PathJoinSubstitution([str(share/'rviz'),LaunchConfiguration('rviz_config')])],
             condition=IfCondition(LaunchConfiguration('rviz')),output='screen')])
