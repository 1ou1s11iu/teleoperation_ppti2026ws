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
  *(Note: If you run this inside VS Code's Snap terminal and it says `no such container "ros2_jazzy"`, run `XDG_DATA_HOME=$HOME/.local/share distrobox enter ros2_jazzy` or use the normal Ubuntu Terminal app.)*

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

---

## 5. Important Tips & Why They Matter

* **VS Code Snap Terminal (`no such container "ros2_jazzy"`):**
  * **Why:** VS Code installed via Snap overrides `XDG_DATA_HOME` to `~/snap/code/...`, causing Podman/Distrobox to look in an empty folder instead of `~/.local/share/containers/storage` where your container lives.
  * **Fix:** Either use the standard Ubuntu Terminal app, or run:
    ```bash
    XDG_DATA_HOME=$HOME/.local/share distrobox enter ros2_jazzy
    ```
* **Always Deactivate Conda (`conda deactivate`):**
  * **Why:** When Conda's `(base)` environment is active, CMake and `colcon` pick up Miniconda's `python3` instead of `/usr/bin/python3`, causing missing ROS 2 package errors like `ModuleNotFoundError: No module named 'catkin_pkg'`.
* **When You Need to Re-run Step 2 (`colcon build`) vs. Skip Step 1:**
  * **Why:** `apt` packages and `libnifalcon` (Step 1) are installed system-wide inside `/opt/ros/jazzy` and `/usr/local/lib`, so you do **not** need to repeat them. However, `colcon` hardcodes absolute paths into `install/setup.sh`, so if you ever **rename or move** the repository folder, you must re-run Step 2 once (`rm -rf build install log && colcon build --symlink-install`) to regenerate valid paths.
* **Re-granting USB Permissions (`sudo chmod -R a+rw /dev/bus/usb`):**
  * **Why:** Linux resets raw USB device node permissions whenever you unplug the Falcon or reboot. Running this once after plugging in lets ROS 2 nodes access the Falcon without needing `sudo`.
