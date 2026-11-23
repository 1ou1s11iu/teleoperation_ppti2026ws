cmake_minimum_required(VERSION 3.10)
project(ppti_teleop)

if(CMAKE_COMPILER_IS_GNUCXX OR CMAKE_CXX_COMPILER_ID MATCHES "Clang")
  add_compile_options(-Wall -Wextra -Wpedantic)
endif()

find_package(ament_cmake REQUIRED)

# Install launch, config, and world files
install(DIRECTORY
  launch
  config
  worlds
  DESTINATION share/${PROJECT_NAME}
)

# Install Python starter scripts as executables (runnable via `ros2 run ppti_teleop <script>`)
install(PROGRAMS
  scripts/mock_falcon.py
  scripts/teleop_controller.py
  DESTINATION lib/${PROJECT_NAME}
)

# When you are ready to add a C++ impedance controller or node in src/, add it here:
# find_package(rclcpp REQUIRED)
# add_executable(my_cpp_node src/my_cpp_node.cpp)
# target_link_libraries(my_cpp_node rclcpp::rclcpp)
# install(TARGETS my_cpp_node DESTINATION lib/${PROJECT_NAME})

ament_package()
