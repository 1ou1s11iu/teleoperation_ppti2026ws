#!/bin/bash

# 简单的 ROS2 -> Ignition 桥接脚本
# 订阅 ROS2 话题并转发到 Gazebo

while true; do
    ros2 topic echo /model/panda_left/cmd_vel -n 1 2>/dev/null | \
    ign transport pub /model/panda_left/cmd_vel ignition.msgs.Twist
done
