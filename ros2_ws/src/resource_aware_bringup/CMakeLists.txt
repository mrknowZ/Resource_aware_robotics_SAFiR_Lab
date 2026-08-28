cmake_minimum_required(VERSION 3.8)
project(resource_aware_bringup)

find_package(ament_cmake REQUIRED)

install(
  DIRECTORY behavior_trees config launch rviz
  DESTINATION share/${PROJECT_NAME}
)

install(
  PROGRAMS scripts/j100_first_motion_watchdog.py
  DESTINATION lib/${PROJECT_NAME}
)

ament_package()
