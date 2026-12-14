cmake_minimum_required(VERSION 3.8)
project(franka_teleop_ros2)

if(CMAKE_COMPILER_IS_GNUCXX OR CMAKE_CXX_COMPILER_ID MATCHES "Clang")
  add_compile_options(-Wall -Wextra -Wpedantic)
endif()

find_package(ament_cmake REQUIRED)
find_package(rclcpp REQUIRED)
find_package(std_msgs REQUIRED)
find_package(geometry_msgs REQUIRED)
find_package(sensor_msgs REQUIRED)
find_package(controller_interface REQUIRED)
find_package(hardware_interface REQUIRED)
find_package(pluginlib REQUIRED)
find_package(realtime_tools REQUIRED)
find_package(Eigen3 REQUIRED)

set(LIBNIFALCON_ROOT "${CMAKE_CURRENT_SOURCE_DIR}/../../../../RaspberryPi/libnifalcon")
include_directories(
  /usr/local/include
  "${LIBNIFALCON_ROOT}/include"
  "${LIBNIFALCON_ROOT}/build/include"
)
link_directories(
  /usr/local/lib
  "${LIBNIFALCON_ROOT}/build/lib"
)

# Leader Falcon Node
add_executable(leader_falcon_node src/leader_falcon.cpp)
target_link_libraries(leader_falcon_node
  rclcpp::rclcpp
  ${std_msgs_TARGETS}
  nifalcon
  usb-1.0
)

# Falcon Joint Impedance Controller
add_library(franka_teleop_ros2_controllers SHARED
  src/falcon_joint_impedance_controller.cpp
)
target_include_directories(franka_teleop_ros2_controllers PRIVATE
  $<BUILD_INTERFACE:${CMAKE_CURRENT_SOURCE_DIR}/include>
  $<INSTALL_INTERFACE:include>
)
target_link_libraries(franka_teleop_ros2_controllers
  rclcpp::rclcpp
  ${std_msgs_TARGETS}
  controller_interface::controller_interface
  hardware_interface::hardware_interface
  pluginlib::pluginlib
  realtime_tools::realtime_tools
  Eigen3::Eigen
)

pluginlib_export_plugin_description_file(controller_interface franka_teleop_controllers.xml)

install(TARGETS leader_falcon_node
  DESTINATION lib/${PROJECT_NAME}
)

install(TARGETS franka_teleop_ros2_controllers
  ARCHIVE DESTINATION lib
  LIBRARY DESTINATION lib
  RUNTIME DESTINATION bin
)

install(DIRECTORY include/
  DESTINATION include
)

install(DIRECTORY launch config
  DESTINATION share/${PROJECT_NAME}
)

install(FILES franka_teleop_controllers.xml
  DESTINATION share/${PROJECT_NAME}
)

ament_export_include_directories(include)
ament_export_libraries(franka_teleop_ros2_controllers)
ament_export_dependencies(
  rclcpp
  std_msgs
  controller_interface
  hardware_interface
  pluginlib
  realtime_tools
)

ament_package()
