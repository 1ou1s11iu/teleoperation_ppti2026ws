# Install script for directory: /home/par1adux/Downloads/Teleoperation_with_robot_arm/PPTI_WS2025/RaspberryPi/libnifalcon/include

# Set the install prefix
if(NOT DEFINED CMAKE_INSTALL_PREFIX)
  set(CMAKE_INSTALL_PREFIX "/usr/local")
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
  list(APPEND CMAKE_ABSOLUTE_DESTINATION_FILES
   "/usr/local/include/falcon/gmtl;/usr/local/include/falcon/cpp-optparse;/usr/local/include/falcon/core;/usr/local/include/falcon/firmware;/usr/local/include/falcon/kinematic;/usr/local/include/falcon/grip")
  if(CMAKE_WARN_ON_ABSOLUTE_INSTALL_DESTINATION)
    message(WARNING "ABSOLUTE path INSTALL DESTINATION : ${CMAKE_ABSOLUTE_DESTINATION_FILES}")
  endif()
  if(CMAKE_ERROR_ON_ABSOLUTE_INSTALL_DESTINATION)
    message(FATAL_ERROR "ABSOLUTE path INSTALL DESTINATION forbidden (by caller): ${CMAKE_ABSOLUTE_DESTINATION_FILES}")
  endif()
  file(INSTALL DESTINATION "/usr/local/include/falcon" TYPE DIRECTORY FILES
    "/home/par1adux/Downloads/Teleoperation_with_robot_arm/PPTI_WS2025/RaspberryPi/libnifalcon/include/falcon/gmtl"
    "/home/par1adux/Downloads/Teleoperation_with_robot_arm/PPTI_WS2025/RaspberryPi/libnifalcon/include/falcon/cpp-optparse"
    "/home/par1adux/Downloads/Teleoperation_with_robot_arm/PPTI_WS2025/RaspberryPi/libnifalcon/include/falcon/core"
    "/home/par1adux/Downloads/Teleoperation_with_robot_arm/PPTI_WS2025/RaspberryPi/libnifalcon/include/falcon/firmware"
    "/home/par1adux/Downloads/Teleoperation_with_robot_arm/PPTI_WS2025/RaspberryPi/libnifalcon/include/falcon/kinematic"
    "/home/par1adux/Downloads/Teleoperation_with_robot_arm/PPTI_WS2025/RaspberryPi/libnifalcon/include/falcon/grip"
    )
endif()

if(CMAKE_INSTALL_COMPONENT STREQUAL "Unspecified" OR NOT CMAKE_INSTALL_COMPONENT)
  list(APPEND CMAKE_ABSOLUTE_DESTINATION_FILES
   "/usr/local/include/falcon/util/FalconFirmwareBinaryTest.h;/usr/local/include/falcon/util/FalconFirmwareBinaryNvent.h;/usr/local/include/falcon/util/FalconDeviceThread.h")
  if(CMAKE_WARN_ON_ABSOLUTE_INSTALL_DESTINATION)
    message(WARNING "ABSOLUTE path INSTALL DESTINATION : ${CMAKE_ABSOLUTE_DESTINATION_FILES}")
  endif()
  if(CMAKE_ERROR_ON_ABSOLUTE_INSTALL_DESTINATION)
    message(FATAL_ERROR "ABSOLUTE path INSTALL DESTINATION forbidden (by caller): ${CMAKE_ABSOLUTE_DESTINATION_FILES}")
  endif()
  file(INSTALL DESTINATION "/usr/local/include/falcon/util" TYPE FILE FILES
    "/home/par1adux/Downloads/Teleoperation_with_robot_arm/PPTI_WS2025/RaspberryPi/libnifalcon/include/falcon/util/FalconFirmwareBinaryTest.h"
    "/home/par1adux/Downloads/Teleoperation_with_robot_arm/PPTI_WS2025/RaspberryPi/libnifalcon/include/falcon/util/FalconFirmwareBinaryNvent.h"
    "/home/par1adux/Downloads/Teleoperation_with_robot_arm/PPTI_WS2025/RaspberryPi/libnifalcon/include/falcon/util/FalconDeviceThread.h"
    )
endif()

if(CMAKE_INSTALL_COMPONENT STREQUAL "Unspecified" OR NOT CMAKE_INSTALL_COMPONENT)
  list(APPEND CMAKE_ABSOLUTE_DESTINATION_FILES
   "/usr/local/include/falcon/comm/FalconCommLibUSB.h")
  if(CMAKE_WARN_ON_ABSOLUTE_INSTALL_DESTINATION)
    message(WARNING "ABSOLUTE path INSTALL DESTINATION : ${CMAKE_ABSOLUTE_DESTINATION_FILES}")
  endif()
  if(CMAKE_ERROR_ON_ABSOLUTE_INSTALL_DESTINATION)
    message(FATAL_ERROR "ABSOLUTE path INSTALL DESTINATION forbidden (by caller): ${CMAKE_ABSOLUTE_DESTINATION_FILES}")
  endif()
  file(INSTALL DESTINATION "/usr/local/include/falcon/comm" TYPE FILE FILES "/home/par1adux/Downloads/Teleoperation_with_robot_arm/PPTI_WS2025/RaspberryPi/libnifalcon/include/falcon/comm/FalconCommLibUSB.h")
endif()

if(CMAKE_INSTALL_COMPONENT STREQUAL "Unspecified" OR NOT CMAKE_INSTALL_COMPONENT)
  list(APPEND CMAKE_ABSOLUTE_DESTINATION_FILES
   "/usr/local/include/falcon/util/FalconCLIBase.h")
  if(CMAKE_WARN_ON_ABSOLUTE_INSTALL_DESTINATION)
    message(WARNING "ABSOLUTE path INSTALL DESTINATION : ${CMAKE_ABSOLUTE_DESTINATION_FILES}")
  endif()
  if(CMAKE_ERROR_ON_ABSOLUTE_INSTALL_DESTINATION)
    message(FATAL_ERROR "ABSOLUTE path INSTALL DESTINATION forbidden (by caller): ${CMAKE_ABSOLUTE_DESTINATION_FILES}")
  endif()
  file(INSTALL DESTINATION "/usr/local/include/falcon/util" TYPE FILE FILES "/home/par1adux/Downloads/Teleoperation_with_robot_arm/PPTI_WS2025/RaspberryPi/libnifalcon/include/falcon/util/FalconCLIBase.h")
endif()

