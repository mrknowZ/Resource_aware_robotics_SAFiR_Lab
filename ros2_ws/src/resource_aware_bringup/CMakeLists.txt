cmake_minimum_required(VERSION 3.8)
project(resource_aware_bringup)

find_package(ament_cmake REQUIRED)
find_package(nav_msgs REQUIRED)
find_package(rclcpp REQUIRED)
find_package(rosgraph_msgs REQUIRED)

add_executable(
  j100_map_freshness_probe
  src/j100_map_freshness_probe.cpp
)
target_compile_features(j100_map_freshness_probe PUBLIC cxx_std_17)
ament_target_dependencies(
  j100_map_freshness_probe
  nav_msgs
  rclcpp
  rosgraph_msgs
)

install(
  DIRECTORY behavior_trees config launch rviz urdf
  DESTINATION share/${PROJECT_NAME}
  PATTERN "__pycache__" EXCLUDE
  PATTERN "*.pyc" EXCLUDE
)

install(
  PROGRAMS
    scripts/j100_first_motion_watchdog.py
    scripts/hercules_twist_to_car_cmd.py
    scripts/hercules_uav_controller.py
    scripts/hercules_camera_bridge.py
    scripts/hercules_ros_bridge.py
  DESTINATION lib/${PROJECT_NAME}
)

install(
  TARGETS j100_map_freshness_probe
  DESTINATION lib/${PROJECT_NAME}
)

if(BUILD_TESTING)
  find_package(ament_cmake_pytest REQUIRED)
  ament_add_pytest_test(
    test_watchdog_cleanup
    test/test_watchdog_cleanup.py
    TIMEOUT 30
  )
  ament_add_pytest_test(
    test_watchdog_lifecycle
    test/test_watchdog_lifecycle.py
    TIMEOUT 30
  )
  ament_add_pytest_test(
    test_watchdog_stop_confirmation
    test/test_watchdog_stop_confirmation.py
    TIMEOUT 30
  )
endif()

ament_package()
