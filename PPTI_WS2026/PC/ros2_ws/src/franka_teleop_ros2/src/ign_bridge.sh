#!/bin/bash


while true; do
    ros2 topic echo /model/panda_left/cmd_vel -n 1 2>/dev/null | \
    ign transport pub /model/panda_left/cmd_vel ignition.msgs.Twist
done
