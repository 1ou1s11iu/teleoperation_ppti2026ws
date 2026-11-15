# Quick Run Guide: Novint Falcon + Franka Gazebo

All commands below are kept short so they can be copied and pasted cleanly without line-wrapping.

---

## 0. One-Time USB Permission (After Plugging In Falcon)
Run once on your host or inside the container so you don't need `sudo`:
```bash
sudo chmod -R a+rw /dev/bus/usb
```

---

## 1. Test Falcon Hardware Directly (CHAI3D 3D Viewer)
```bash
cd ~/Downloads/chai3d*/chai3d*/bin/lin-x86_64
./01-mydevice
```
*(Push the Falcon grip all the way in and pull it out until the LED turns green to calibrate).*

---

## 2. Build Everything in `ros2_jazzy` (Only Needed Once)
```bash
distrobox enter ros2_jazzy
conda deactivate
source /opt/ros/jazzy/setup.bash

# Build Falcon ROS 2 node
cd ~/Downloads/Teleoperation*/PPTI*/RaspberryPi/falcon_ws
rm -rf build install log
colcon build --symlink-install

# Build PC Gazebo & Teleop workspace
cd ../../PC/ros2_ws
rm -rf build install log
colcon build --symlink-install
```

---

## 3. Run Falcon + Franka in Gazebo (Daily Run Commands)

### Mode A: Trajectory Teleop (2 Terminals)

**Terminal 1 — Falcon USB Node:**
```bash
distrobox enter ros2_jazzy
conda deactivate
cd ~/Downloads/Teleoperation*/PPTI*/RaspberryPi/falcon_ws
source /opt/ros/jazzy/setup.bash
source install/setup.bash
ros2 run falcon_ros2_cpp falcon_publisher
```

**Terminal 2 — Gazebo Simulation + Controller:**
```bash
distrobox enter ros2_jazzy
conda deactivate
cd ~/Downloads/Teleoperation*/PPTI*/PC/ros2_ws
source /opt/ros/jazzy/setup.bash
source install/setup.bash
L=single_franka_trajectory.launch.py
ros2 launch dual_franka_gazebo $L
```

---

### Mode B: Direct 1 kHz Impedance + Force Feedback (1 Terminal)
```bash
distrobox enter ros2_jazzy
conda deactivate
cd ~/Downloads/Teleoperation*/PPTI*/PC/ros2_ws
source /opt/ros/jazzy/setup.bash
source install/setup.bash
ros2 launch ./single_franka_falcon_teleop.launch.py
```

---

## 4. Standalone Gazebo Scene (`ppti.sdf`)
If you just want to open your standalone Panda SDF world in Gazebo:
```bash
export GZ_SIM_RESOURCE_PATH=$HOME/gazebo_models:$GZ_SIM_RESOURCE_PATH
gz sim ~/Desktop/ppti.sdf
```
