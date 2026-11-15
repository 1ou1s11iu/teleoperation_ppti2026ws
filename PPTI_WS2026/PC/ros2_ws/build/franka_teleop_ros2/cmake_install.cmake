# Install script for directory: /home/par1adux/Downloads/Teleoperation_with_robot_arm/PPTI_WS2025/PC/ros2_ws/src/franka_teleop_ros2

# Set the install prefix
if(NOT DEFINED CMAKE_INSTALL_PREFIX)
  set(CMAKE_INSTALL_PREFIX "/home/par1adux/Downloads/Teleoperation_with_robot_arm/PPTI_WS2025/PC/ros2_ws/install/franka_teleop_ros2")
endif()
string(REGEX REPLACE "/$" "" CMAKE_INSTALL_PREFIX "${CMAKE_INSTALL_PREFIX}")

# Set the install configuration name.
if(NOT DEFINED CMAKE_INSTALL_CONFIG_NAME)
  if(BUILD_TYPE)
    string(REGEX REPLACE "^[^A-Za-z0-9_]+" ""
           CMAKE_INSTALL_CONFIG_NAME "${BUILD_TYPE}")
  else()
    set(CMAKE_INSTALL_CONFIG_NAME "")
  endif()
  message(STATUS "Install configuration: \"${CMAKE_INSTALL_CONFIG_NAME}\"")
endif()

# Set the component getting installed.
if(NOT CMAKE_INSTALL_COMPONENT)
  if(COMPONENT)
    message(STATUS "Install component: \"${COMPONENT}\"")
    set(CMAKE_INSTALL_COMPONENT "${COMPONENT}")
  else()
    set(CMAKE_INSTALL_COMPONENT)
  endif()
endif()

# Install shared libraries without execute permission?
if(NOT DEFINED CMAKE_INSTALL_SO_NO_EXE)
  set(CMAKE_INSTALL_SO_NO_EXE "1")
endif()

# Is this installation the result of a crosscompile?
if(NOT DEFINED CMAKE_CROSSCOMPILING)
  set(CMAKE_CROSSCOMPILING "FALSE")
endif()

# Set default install directory permissions.
if(NOT DEFINED CMAKE_OBJDUMP)
  set(CMAKE_OBJDUMP "/usr/bin/objdump")
endif()

if(CMAKE_INSTALL_COMPONENT STREQUAL "Unspecified" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/franka_teleop_ros2" TYPE FILE FILES "/home/par1adux/Downloads/Teleoperation_with_robot_arm/PPTI_WS2025/PC/ros2_ws/src/franka_teleop_ros2/franka_teleop_controllers.xml")
endif()

if(CMAKE_INSTALL_COMPONENT STREQUAL "Unspecified" OR NOT CMAKE_INSTALL_COMPONENT)
  if(EXISTS "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/lib/franka_teleop_ros2/leader_falcon_node" AND
     NOT IS_SYMLINK "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/lib/franka_teleop_ros2/leader_falcon_node")
    file(RPATH_CHECK
         FILE "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/lib/franka_teleop_ros2/leader_falcon_node"
         RPATH "")
  endif()
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/lib/franka_teleop_ros2" TYPE EXECUTABLE FILES "/home/par1adux/Downloads/Teleoperation_with_robot_arm/PPTI_WS2025/PC/ros2_ws/build/franka_teleop_ros2/leader_falcon_node")
  if(EXISTS "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/lib/franka_teleop_ros2/leader_falcon_node" AND
     NOT IS_SYMLINK "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/lib/franka_teleop_ros2/leader_falcon_node")
    file(RPATH_CHANGE
         FILE "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/lib/franka_teleop_ros2/leader_falcon_node"
         OLD_RPATH "/usr/local/lib:/home/par1adux/Downloads/Teleoperation_with_robot_arm/PPTI_WS2025/PC/ros2_ws/src/franka_teleop_ros2/../../../../RaspberryPi/libnifalcon/build/lib:/opt/ros/jazzy/lib:"
         NEW_RPATH "")
    if(CMAKE_INSTALL_DO_STRIP)
      execute_process(COMMAND "/usr/bin/strip" "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/lib/franka_teleop_ros2/leader_falcon_node")
    endif()
  endif()
endif()

if(CMAKE_INSTALL_COMPONENT STREQUAL "Unspecified" OR NOT CMAKE_INSTALL_COMPONENT)
  include("/home/par1adux/Downloads/Teleoperation_with_robot_arm/PPTI_WS2025/PC/ros2_ws/build/franka_teleop_ros2/CMakeFiles/leader_falcon_node.dir/install-cxx-module-bmi-noconfig.cmake" OPTIONAL)
endif()

if(CMAKE_INSTALL_COMPONENT STREQUAL "Unspecified" OR NOT CMAKE_INSTALL_COMPONENT)
  if(EXISTS "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/lib/libfranka_teleop_ros2_controllers.so" AND
     NOT IS_SYMLINK "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/lib/libfranka_teleop_ros2_controllers.so")
    file(RPATH_CHECK
         FILE "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/lib/libfranka_teleop_ros2_controllers.so"
         RPATH "")
  endif()
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/lib" TYPE SHARED_LIBRARY FILES "/home/par1adux/Downloads/Teleoperation_with_robot_arm/PPTI_WS2025/PC/ros2_ws/build/franka_teleop_ros2/libfranka_teleop_ros2_controllers.so")
  if(EXISTS "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/lib/libfranka_teleop_ros2_controllers.so" AND
     NOT IS_SYMLINK "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/lib/libfranka_teleop_ros2_controllers.so")
    file(RPATH_CHANGE
         FILE "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/lib/libfranka_teleop_ros2_controllers.so"
         OLD_RPATH "/usr/local/lib:/home/par1adux/Downloads/Teleoperation_with_robot_arm/PPTI_WS2025/PC/ros2_ws/src/franka_teleop_ros2/../../../../RaspberryPi/libnifalcon/build/lib:/opt/ros/jazzy/lib:/opt/ros/jazzy/lib/x86_64-linux-gnu:"
         NEW_RPATH "")
    if(CMAKE_INSTALL_DO_STRIP)
      execute_process(COMMAND "/usr/bin/strip" "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/lib/libfranka_teleop_ros2_controllers.so")
    endif()
  endif()
endif()

if(CMAKE_INSTALL_COMPONENT STREQUAL "Unspecified" OR NOT CMAKE_INSTALL_COMPONENT)
endif()

if(CMAKE_INSTALL_COMPONENT STREQUAL "Unspecified" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/include" TYPE DIRECTORY FILES "/home/par1adux/Downloads/Teleoperation_with_robot_arm/PPTI_WS2025/PC/ros2_ws/src/franka_teleop_ros2/include/")
endif()

if(CMAKE_INSTALL_COMPONENT STREQUAL "Unspecified" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/franka_teleop_ros2" TYPE DIRECTORY FILES
    "/home/par1adux/Downloads/Teleoperation_with_robot_arm/PPTI_WS2025/PC/ros2_ws/src/franka_teleop_ros2/launch"
    "/home/par1adux/Downloads/Teleoperation_with_robot_arm/PPTI_WS2025/PC/ros2_ws/src/franka_teleop_ros2/config"
    )
endif()

if(CMAKE_INSTALL_COMPONENT STREQUAL "Unspecified" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/franka_teleop_ros2" TYPE FILE FILES "/home/par1adux/Downloads/Teleoperation_with_robot_arm/PPTI_WS2025/PC/ros2_ws/src/franka_teleop_ros2/franka_teleop_controllers.xml")
endif()

if(CMAKE_INSTALL_COMPONENT STREQUAL "Unspecified" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/franka_teleop_ros2/environment" TYPE FILE FILES "/opt/ros/jazzy/lib/python3.12/site-packages/ament_package/template/environment_hook/library_path.sh")
endif()

if(CMAKE_INSTALL_COMPONENT STREQUAL "Unspecified" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/franka_teleop_ros2/environment" TYPE FILE FILES "/home/par1adux/Downloads/Teleoperation_with_robot_arm/PPTI_WS2025/PC/ros2_ws/build/franka_teleop_ros2/ament_cmake_environment_hooks/library_path.dsv")
endif()

if(CMAKE_INSTALL_COMPONENT STREQUAL "Unspecified" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/ament_index/resource_index/package_run_dependencies" TYPE FILE FILES "/home/par1adux/Downloads/Teleoperation_with_robot_arm/PPTI_WS2025/PC/ros2_ws/build/franka_teleop_ros2/ament_cmake_index/share/ament_index/resource_index/package_run_dependencies/franka_teleop_ros2")
endif()

if(CMAKE_INSTALL_COMPONENT STREQUAL "Unspecified" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/ament_index/resource_index/parent_prefix_path" TYPE FILE FILES "/home/par1adux/Downloads/Teleoperation_with_robot_arm/PPTI_WS2025/PC/ros2_ws/build/franka_teleop_ros2/ament_cmake_index/share/ament_index/resource_index/parent_prefix_path/franka_teleop_ros2")
endif()

if(CMAKE_INSTALL_COMPONENT STREQUAL "Unspecified" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/franka_teleop_ros2/environment" TYPE FILE FILES "/opt/ros/jazzy/share/ament_cmake_core/cmake/environment_hooks/environment/ament_prefix_path.sh")
endif()

if(CMAKE_INSTALL_COMPONENT STREQUAL "Unspecified" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/franka_teleop_ros2/environment" TYPE FILE FILES "/home/par1adux/Downloads/Teleoperation_with_robot_arm/PPTI_WS2025/PC/ros2_ws/build/franka_teleop_ros2/ament_cmake_environment_hooks/ament_prefix_path.dsv")
endif()

if(CMAKE_INSTALL_COMPONENT STREQUAL "Unspecified" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/franka_teleop_ros2/environment" TYPE FILE FILES "/opt/ros/jazzy/share/ament_cmake_core/cmake/environment_hooks/environment/path.sh")
endif()

if(CMAKE_INSTALL_COMPONENT STREQUAL "Unspecified" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/franka_teleop_ros2/environment" TYPE FILE FILES "/home/par1adux/Downloads/Teleoperation_with_robot_arm/PPTI_WS2025/PC/ros2_ws/build/franka_teleop_ros2/ament_cmake_environment_hooks/path.dsv")
endif()

if(CMAKE_INSTALL_COMPONENT STREQUAL "Unspecified" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/franka_teleop_ros2" TYPE FILE FILES "/home/par1adux/Downloads/Teleoperation_with_robot_arm/PPTI_WS2025/PC/ros2_ws/build/franka_teleop_ros2/ament_cmake_environment_hooks/local_setup.bash")
endif()

if(CMAKE_INSTALL_COMPONENT STREQUAL "Unspecified" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/franka_teleop_ros2" TYPE FILE FILES "/home/par1adux/Downloads/Teleoperation_with_robot_arm/PPTI_WS2025/PC/ros2_ws/build/franka_teleop_ros2/ament_cmake_environment_hooks/local_setup.sh")
endif()

if(CMAKE_INSTALL_COMPONENT STREQUAL "Unspecified" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/franka_teleop_ros2" TYPE FILE FILES "/home/par1adux/Downloads/Teleoperation_with_robot_arm/PPTI_WS2025/PC/ros2_ws/build/franka_teleop_ros2/ament_cmake_environment_hooks/local_setup.zsh")
endif()

if(CMAKE_INSTALL_COMPONENT STREQUAL "Unspecified" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/franka_teleop_ros2" TYPE FILE FILES "/home/par1adux/Downloads/Teleoperation_with_robot_arm/PPTI_WS2025/PC/ros2_ws/build/franka_teleop_ros2/ament_cmake_environment_hooks/local_setup.dsv")
endif()

if(CMAKE_INSTALL_COMPONENT STREQUAL "Unspecified" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/franka_teleop_ros2" TYPE FILE FILES "/home/par1adux/Downloads/Teleoperation_with_robot_arm/PPTI_WS2025/PC/ros2_ws/build/franka_teleop_ros2/ament_cmake_environment_hooks/package.dsv")
endif()

if(CMAKE_INSTALL_COMPONENT STREQUAL "Unspecified" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/ament_index/resource_index/packages" TYPE FILE FILES "/home/par1adux/Downloads/Teleoperation_with_robot_arm/PPTI_WS2025/PC/ros2_ws/build/franka_teleop_ros2/ament_cmake_index/share/ament_index/resource_index/packages/franka_teleop_ros2")
endif()

if(CMAKE_INSTALL_COMPONENT STREQUAL "Unspecified" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/ament_index/resource_index/controller_interface__pluginlib__plugin" TYPE FILE FILES "/home/par1adux/Downloads/Teleoperation_with_robot_arm/PPTI_WS2025/PC/ros2_ws/build/franka_teleop_ros2/ament_cmake_index/share/ament_index/resource_index/controller_interface__pluginlib__plugin/franka_teleop_ros2")
endif()

if(CMAKE_INSTALL_COMPONENT STREQUAL "Unspecified" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/franka_teleop_ros2/cmake" TYPE FILE FILES "/home/par1adux/Downloads/Teleoperation_with_robot_arm/PPTI_WS2025/PC/ros2_ws/build/franka_teleop_ros2/ament_cmake_export_include_directories/ament_cmake_export_include_directories-extras.cmake")
endif()

if(CMAKE_INSTALL_COMPONENT STREQUAL "Unspecified" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/franka_teleop_ros2/cmake" TYPE FILE FILES "/home/par1adux/Downloads/Teleoperation_with_robot_arm/PPTI_WS2025/PC/ros2_ws/build/franka_teleop_ros2/ament_cmake_export_libraries/ament_cmake_export_libraries-extras.cmake")
endif()

if(CMAKE_INSTALL_COMPONENT STREQUAL "Unspecified" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/franka_teleop_ros2/cmake" TYPE FILE FILES "/home/par1adux/Downloads/Teleoperation_with_robot_arm/PPTI_WS2025/PC/ros2_ws/build/franka_teleop_ros2/ament_cmake_export_dependencies/ament_cmake_export_dependencies-extras.cmake")
endif()

if(CMAKE_INSTALL_COMPONENT STREQUAL "Unspecified" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/franka_teleop_ros2/cmake" TYPE FILE FILES
    "/home/par1adux/Downloads/Teleoperation_with_robot_arm/PPTI_WS2025/PC/ros2_ws/build/franka_teleop_ros2/ament_cmake_core/franka_teleop_ros2Config.cmake"
    "/home/par1adux/Downloads/Teleoperation_with_robot_arm/PPTI_WS2025/PC/ros2_ws/build/franka_teleop_ros2/ament_cmake_core/franka_teleop_ros2Config-version.cmake"
    )
endif()

if(CMAKE_INSTALL_COMPONENT STREQUAL "Unspecified" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/franka_teleop_ros2" TYPE FILE FILES "/home/par1adux/Downloads/Teleoperation_with_robot_arm/PPTI_WS2025/PC/ros2_ws/src/franka_teleop_ros2/package.xml")
endif()

if(CMAKE_INSTALL_COMPONENT)
  set(CMAKE_INSTALL_MANIFEST "install_manifest_${CMAKE_INSTALL_COMPONENT}.txt")
else()
  set(CMAKE_INSTALL_MANIFEST "install_manifest.txt")
endif()

string(REPLACE ";" "\n" CMAKE_INSTALL_MANIFEST_CONTENT
       "${CMAKE_INSTALL_MANIFEST_FILES}")
file(WRITE "/home/par1adux/Downloads/Teleoperation_with_robot_arm/PPTI_WS2025/PC/ros2_ws/build/franka_teleop_ros2/${CMAKE_INSTALL_MANIFEST}"
     "${CMAKE_INSTALL_MANIFEST_CONTENT}")
