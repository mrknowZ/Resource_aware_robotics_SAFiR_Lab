cmake_minimum_required(VERSION 3.8)
project(resource_aware_bringup)

find_package(ament_cmake REQUIRED)

install(
  DIRECTORY behavior_trees config launch rviz
  DESTINATION share/${PROJECT_NAME}
  PATTERN "__pycache__" EXCLUDE
  PATTERN "*.pyc" EXCLUDE
)

install(
  PROGRAMS scripts/j100_first_motion_watchdog.py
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
