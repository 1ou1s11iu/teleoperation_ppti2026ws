cmake_minimum_required(VERSION 3.8)
project(dual_franka_gazebo)

# 依赖
find_package(ament_cmake REQUIRED)
find_package(ament_cmake_python REQUIRED)

# 安装Python脚本
install(PROGRAMS
  scripts/falcon_trajectory_control.py
  scripts/falcon_simple_control.py
  DESTINATION lib/${PROJECT_NAME}
)

# 安装launch文件
install(DIRECTORY
  launch
  DESTINATION share/${PROJECT_NAME}
)

# 安装config文件
install(DIRECTORY
  config
  DESTINATION share/${PROJECT_NAME}
)

ament_package()