# Quick Run Guide: Novint Falcon + Franka Gazebo (`PPTI_WS2026`)

All commands below are kept short so they can be copied and pasted cleanly without line-wrapping.

---

## 0. Choose Your Environment: Local ROS 2 Jazzy vs. Docker / Distrobox

### Case 1: You Have ROS 2 Jazzy Installed Locally (Ubuntu 24.04)
* You **do not** need `distrobox enter ros2_jazzy` or Docker.
* Simply open a normal terminal (and run `conda deactivate` if you have Conda/Miniconda installed).

### Case 2: You Are Running on Ubuntu 26.04 / Another OS (Using Distrobox / Docker)
* **First-time container creation (if not created yet):**
  ```bash
  sudo apt update && sudo apt install -y distrobox podman
  distrobox create --name ros2_jazzy --image ubuntu:24.04
  ```
* **Before running any build or launch command below**, enter the container first:
  ```bash
  distrobox enter ros2_jazzy
  conda deactivate
  ```

---

## 1. One-Time Dependencies & `libnifalcon` Driver Setup

Run these once (either on your **local Ubuntu 24.04** or **inside your Docker/Distrobox container**):

```bash
# 1. Grant USB access to the Novint Falcon
sudo chmod -R a+rw /dev/bus/usb

# 2. Install ROS 2 Jazzy control & Gazebo packages
sudo apt update
sudo apt install -y build-essential cmake libusb-1.0-0-dev \
  libboost-all-dev libeigen3-dev ros-jazzy-xacro \
  ros-jazzy-ros2-control ros-jazzy-ros2-controllers \
  ros-jazzy-gz-ros2-control ros-jazzy-ros-gz \
  ros-jazzy-joint-state-broadcaster \
  ros-jazzy-joint-trajectory-controller \
  ros-jazzy-forward-command-controller \
  ros-jazzy-joint-state-publisher-gui \
  ros-jazzy-realtime-tools

# 3. Build and install libnifalcon C++ USB driver
cd PPTI_WS2026/RaspberryPi/libnifalcon
rm -rf build && mkdir build && cd build
cmake -DCMAKE_POSITION_INDEPENDENT_CODE=ON ..
make -j$(nproc)
sudo make install
sudo ldconfig
cd ../../../..
```

---

## 2. Build the ROS 2 Workspaces (Only Needed Once)

*(If using Docker/Distrobox, run `distrobox enter ros2_jazzy` first. If using local ROS 2 Jazzy, run directly in your terminal.)*

```bash
conda deactivate 2>/dev/null || true
source /opt/ros/jazzy/setup.bash

# Build Falcon ROS 2 node
cd PPTI_WS2026/RaspberryPi/falcon_ws
rm -rf build install log
colcon build --symlink-install

# Build PC Gazebo & Teleop workspace
cd ../../PC/ros2_ws
rm -rf build install log
colcon build --symlink-install
```

---

## 3. Run Falcon + Franka in Gazebo (Daily Run Commands)

> **Note:**
> * **Local ROS 2 Jazzy users:** Run the commands below directly in your terminal.
> * **Docker / Distrobox users:** Run `distrobox enter ros2_jazzy` at the top of each terminal first.

### Mode A: Trajectory Teleop (2 Terminals)

**Terminal 1 — Falcon USB Node:**
```bash
conda deactivate 2>/dev/null || true
cd PPTI_WS2026/RaspberryPi/falcon_ws
source /opt/ros/jazzy/setup.bash
source install/setup.bash
ros2 run falcon_ros2_cpp falcon_publisher
```

**Terminal 2 — Gazebo Simulation + Controller:**
```bash
conda deactivate 2>/dev/null || true
cd PPTI_WS2026/PC/ros2_ws
source /opt/ros/jazzy/setup.bash
source install/setup.bash
L=single_franka_trajectory.launch.py
ros2 launch dual_franka_gazebo $L
```

---

### Mode B: Direct 1 kHz Impedance + Force Feedback (1 Terminal)
```bash
conda deactivate 2>/dev/null || true
cd PPTI_WS2026/PC/ros2_ws
source /opt/ros/jazzy/setup.bash
source install/setup.bash
ros2 launch ./single_franka_falcon_teleop.launch.py
```

---

## 4. Optional: Test Falcon Hardware Directly (CHAI3D 3D Viewer)
```bash
cd ~/Downloads/chai3d*/chai3d*/bin/lin-x86_64
./01-mydevice
```
*(Push the Falcon grip all the way in and pull it out until the LED turns green to calibrate).*


**RUN the following**

  • Terminal 1 — Gazebo + Franka FR3 with effort_controller:        
  ```bash                                                                                             
    cd ~/Downloads/Teleoperation*/PPTI*/PC/ros2_ws                                                                                                               
    source /opt/ros/jazzy/setup.bash                                                                                                                             
    source install/setup.bash                                                                                                                                    
    ros2 launch ppti_teleop teleop_sim.launch.py controller:=effort_controller                                                                                   
    ```                                                                                                                                          
  • Terminal 2 — Your New Impedance Controller:             
  ```bash                                                                                                     
    cd ~/Downloads/Teleoperation*/PPTI*/PC/ros2_ws                                                                                                               
    source /opt/ros/jazzy/setup.bash                                                                                                                             
    source install/setup.bash                                                                                                                                    
    ros2 run ppti_teleop teleop_controller.py         
    ```                                                                                                           
  (Once Gazebo spawns the arm and effort_controller activates, your controller will hold the arm steady in the air!)                                             
  • Terminal 3 — Real Falcon USB Driver:
  ```bash                                                                                                                         
    cd ~/Downloads/Teleoperation*/PPTI*/RaspberryPi/falcon_ws                                                                                                    
    source /opt/ros/jazzy/setup.bash                                                                                                                             
    source install/setup.bash                                                                                                                                    
    ros2 run falcon_ros2_cpp falcon_publisher     
    ```
