"""Mapper + RViz only. Input drivers/bridges are started separately."""
from pathlib import Path
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, ExecuteProcess
from launch.conditions import IfCondition
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    share = Path(get_package_share_directory('terrain_geometry'))
    return LaunchDescription([
        DeclareLaunchArgument('config',default_value=str(share/'config/terrain.yaml')),
        DeclareLaunchArgument('rviz',default_value='true'),
        DeclareLaunchArgument('simulator',default_value='false'),
        DeclareLaunchArgument('sim_python',default_value=str(Path.home()/'hercules_ws/herculesvenv/bin/python')),
        ExecuteProcess(cmd=[LaunchConfiguration('sim_python'),'-m','terrain_geometry.hercules_readonly'],
                       condition=IfCondition(LaunchConfiguration('simulator')),output='screen'),
        Node(package='terrain_geometry',executable='terrain_mapper',name='terrain_mapper',
             parameters=[LaunchConfiguration('config')],output='screen'),
        Node(package='rviz2',executable='rviz2',name='terrain_rviz',
             arguments=['-d',str(share/'rviz/terrain.rviz')],
             condition=IfCondition(LaunchConfiguration('rviz')),output='screen')])
