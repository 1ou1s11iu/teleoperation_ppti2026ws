cmake_minimum_required(VERSION 3.8)
project(falcon_ros2_cpp)

if(CMAKE_COMPILER_IS_GNUCXX OR CMAKE_CXX_COMPILER_ID MATCHES "Clang")
  add_compile_options(-Wall -Wextra -Wpedantic)
endif()

# find dependencies
find_package(ament_cmake REQUIRED)
find_package(rclcpp REQUIRED)
find_package(std_msgs REQUIRED)
find_package(geometry_msgs REQUIRED)

# find libnifalcon
set(LIBNIFALCON_ROOT "${CMAKE_CURRENT_SOURCE_DIR}/../../../libnifalcon")
find_library(NIFALCON_LIBRARY nifalcon PATHS /usr/local/lib "${LIBNIFALCON_ROOT}/build/lib")
include_directories(
  /usr/local/include
  "${LIBNIFALCON_ROOT}/include"
  "${LIBNIFALCON_ROOT}/build/include"
)

# 
add_executable(falcon_publisher src/falcon_publisher.cpp)
target_link_libraries(falcon_publisher
  rclcpp::rclcpp
  ${std_msgs_TARGETS}
  ${geometry_msgs_TARGETS}
  ${NIFALCON_LIBRARY}
  usb-1.0
)

# install
install(TARGETS
  falcon_publisher
  DESTINATION lib/${PROJECT_NAME})

if(BUILD_TESTING)
  find_package(ament_lint_auto REQUIRED)
  # the following line skips the linter which checks for copyrights
  # comment the line when a copyright and license is added to all source files
  set(ament_cmake_copyright_FOUND TRUE)
  # the following line skips cpplint (only works in a git repo)
  # comment the line when this package is in a git repo and when
  # a copyright and license is added to all source files
  set(ament_cmake_cpplint_FOUND TRUE)
  ament_lint_auto_find_test_dependencies()
endif()

ament_package()
