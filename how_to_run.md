# How to Run: Novint Falcon + Franka FR3 Teleoperation (`PPTI_WS2026`)

This guide covers our current clean **`ppti_teleop` + `falcon_ros2_cpp`** stack:
* **1 kHz Novint Falcon USB driver** (`falcon_publisher` with button clutching + force feedback + safety watchdog)
* **6D Cartesian Impedance Controller** (`teleop_controller.py` using Pinocchio: gravity compensation, nullspace posture, workspace clutching, and haptic force feedback)
* **Gazebo Sim World** (`teleop_world.sdf` with `work_table`, dynamic red knockable `target_block`, and **1 kHz wrist Force/Torque sensor** on `/fr3/wrist_wrench`)
* **Recorder & Plotter** (`record_and_plot.py` for presentation graphs)

---

# Part 1: Daily Run Guide (Ubuntu 26.04 + `ros2_jazzy` Distrobox)

Everything is already installed and built in your `ros2_jazzy` container. Whenever you want to run a session:

### 0. Plug In the Novint Falcon (Power + USB)
* Make sure both the **power adapter** and **USB cable** are plugged in.
* Your udev rule (`/etc/udev/rules.d/51-forcedimension.rules`) grants USB permissions automatically. If `falcon_publisher` ever says `Cannot open Falcon device`, run once on host:
  ```bash
  sudo chmod -R a+rw /dev/bus/usb
  ```

> **Terminal Tip:**
> * In the standard **Ubuntu Terminal app**, enter the container with: `distrobox enter ros2_jazzy`
> * In **VS Code's built-in terminal** (Snap), enter with: `XDG_DATA_HOME=$HOME/.local/share distrobox enter ros2_jazzy`

---

### Terminal 1 — Start Gazebo + Franka FR3 + Wrist F/T Sensor
```bash
distrobox enter ros2_jazzy
conda deactivate
cd ~/Downloads/Teleoperation*/PPTI_WS2026/PC/ros2_ws
source /opt/ros/jazzy/setup.bash
source install/setup.bash
ros2 launch ppti_teleop teleop_sim.launch.py
```
*(Wait ~3–5 seconds until Gazebo opens and `effort_controller` finishes spawning. Note: to launch with position trajectory control instead of torque/impedance, add `controller:=joint_trajectory_controller`.)*

---

### Terminal 2 — Start the 6D Pinocchio Impedance Controller
```bash
distrobox enter ros2_jazzy
conda deactivate
cd ~/Downloads/Teleoperation*/PPTI_WS2026/PC/ros2_ws
source /opt/ros/jazzy/setup.bash
source install/setup.bash
ros2 run ppti_teleop teleop_controller.py
```
* As soon as `/joint_states` arrives, the Franka arm smoothly holds itself in the air against gravity.
* **Optional live gain tuning** (pass any parameter via `--ros-args`):
  ```bash
  ros2 run ppti_teleop teleop_controller.py --ros-args \
    -p workspace_scale:=4.0 -p k_pos:=180.0 -p force_scale:=0.08
  ```

---

### Terminal 3 — Start the 1 kHz Falcon USB Driver
```bash
distrobox enter ros2_jazzy
conda deactivate
cd ~/Downloads/Teleoperation*/PPTI_WS2026/RaspberryPi/falcon_ws
source /opt/ros/jazzy/setup.bash
source install/setup.bash
ros2 run falcon_ros2_cpp falcon_publisher
```
* **Homing:** If the Falcon LED is red/blue after firmware loads, push the grip all the way in and pull it out until it homes (LED turns green).
* **Clutching (Full Workspace Reach):** Hold the **center button (with the Novint waves logo)** to freeze the Franka arm and turn off force feedback while you reposition your hand; release to continue moving with zero jump.

---

### Terminal 4 (Optional) — Record Data & Generate Presentation Graphs
*(First time only inside `ros2_jazzy`, install matplotlib once: `sudo apt install -y python3-matplotlib`)*

```bash
distrobox enter ros2_jazzy
conda deactivate
cd ~/Downloads/Teleoperation*/PPTI_WS2026/PC/ros2_ws
source /opt/ros/jazzy/setup.bash
source install/setup.bash
ros2 run ppti_teleop record_and_plot.py
```
* Perform your demo (move in free space → clutch → knock over the red block → tap table), then press **`Ctrl+C`**.
* Automatically saves CSV logs and **6 PNG graphs** in `~/Desktop/teleop_plots/`:
  1. `1_position_tracking.png` — Falcon Target ($x_d$) vs. Franka Actual EE ($x$) + clutch zones + RMS error (unified Y-span)
  2. `2_frequency_trends.png` — Rolling Hz trends for Falcon (1 kHz), Wrist F/T (1 kHz), and Controller (200 Hz)
  3. `3_position_and_force_feedback.png` — EE Position + Haptic Force Feedback + Tared Wrist F/T Contact Force
  4. `4_3d_trajectory_and_error.png` — 3D workspace path colored by contact force + tracking error vs. contact force
  5. `5_force_feedback_xyz.png` — Per-axis Falcon haptic force feedback vs. Franka Cartesian impedance force (X, Y, Z)
  6. `6_tracking_error_xyz.png` — Per-axis Cartesian tracking error ($e_x, e_y, e_z$) on a shared scale
* **Re-plot anytime without ROS 2:**
  ```bash
  python3 ~/Downloads/Teleoperation*/PPTI_WS2026/PC/ros2_ws/src/ppti_teleop/scripts/record_and_plot.py \
    --plot-only ~/Desktop/teleop_plots/teleop_log.csv
  ```

---

### Quick Live Verification Commands (Any `ros2_jazzy` Terminal)
```bash
source /opt/ros/jazzy/setup.bash
ros2 topic hz /falcon1/position          # Should print ~1000 Hz
ros2 topic hz /fr3/wrist_wrench          # Should print ~1000 Hz
ros2 topic hz /effort_controller/commands # Should print ~200 Hz
ros2 topic echo /fr3/wrist_wrench --field wrench.force
```

---

# Part 2: Setup Guide for Teammates (Other Environments)

## Case A: Teammates With Local ROS 2 Jazzy (Native Ubuntu 24.04)
You **do not** need Distrobox or Docker — run every command below directly in your normal Ubuntu 24.04 terminal.

### 1. Install Dependencies & `libnifalcon` (One-Time)
```bash
sudo apt update
sudo apt install -y build-essential cmake libusb-1.0-0-dev \
  libboost-all-dev libeigen3-dev python3-matplotlib \
  ros-jazzy-xacro ros-jazzy-pinocchio \
  ros-jazzy-ros2-control ros-jazzy-ros2-controllers \
  ros-jazzy-effort-controllers ros-jazzy-gz-ros2-control \
  ros-jazzy-ros-gz ros-jazzy-joint-state-broadcaster \
  ros-jazzy-joint-trajectory-controller \
  ros-jazzy-forward-command-controller \
  ros-jazzy-joint-state-publisher-gui \
  ros-jazzy-realtime-tools

# Build & install libnifalcon
cd PPTI_WS2026/RaspberryPi/libnifalcon
rm -rf build && mkdir build && cd build
cmake -DCMAKE_POSITION_INDEPENDENT_CODE=ON ..
make -j$(nproc)
sudo make install
sudo ldconfig

# Install USB udev rules for non-root Falcon access
sudo install -m 644 ../linux/40-novint-falcon-udev.rules /etc/udev/rules.d/
sudo udevadm control --reload-rules && sudo udevadm trigger
cd ../../../..
```

### 2. Build Both ROS 2 Workspaces (One-Time)
```bash
conda deactivate 2>/dev/null || true
source /opt/ros/jazzy/setup.bash

cd PPTI_WS2026/RaspberryPi/falcon_ws
rm -rf build install log
colcon build --symlink-install

cd ../../PC/ros2_ws
rm -rf build install log
colcon build --symlink-install
```

### 3. Run
Run **Terminals 1, 2, 3, and 4 from Part 1** directly in your local terminals (skipping the `distrobox enter ros2_jazzy` line).

---

## Case B: Teammates Using Standard Docker (Ubuntu 24.04 + ROS 2 Jazzy Image)
If your team uses a shared Docker container (`osrf/ros:jazzy-desktop` or custom team Dockerfile):

1. **Allow GUI windows (Gazebo) on the host:**
   ```bash
   xhost +local:docker
   ```
2. **Start the container with USB + Display + Host Network passed through:**
   ```bash
   docker run -it --name ppti_jazzy \
     --network=host \
     --privileged \
     -e DISPLAY=$DISPLAY \
     -v /tmp/.X11-unix:/tmp/.X11-unix \
     -v /dev/bus/usb:/dev/bus/usb \
     -v $(pwd):/workspace \
     -w /workspace \
     osrf/ros:jazzy-desktop bash
   ```
3. **Inside the container:** Follow **Case A Steps 1 & 2** above to install packages, build `libnifalcon`, and run `colcon build --symlink-install`.
4. **Opening additional terminals into the same running container:**
   ```bash
   docker exec -it ppti_jazzy bash
   ```
   Then run **Terminals 1–4 from Part 1** (skipping `distrobox enter ros2_jazzy`).

---

## Case C: Teammates on Ubuntu 26.04 / Fedora / Arch Using Distrobox
1. **Create the Ubuntu 24.04 container once:**
   ```bash
   sudo apt update && sudo apt install -y distrobox podman
   distrobox create --name ros2_jazzy --image ubuntu:24.04
   distrobox enter ros2_jazzy
   ```
2. **Inside `ros2_jazzy`:** Install ROS 2 Jazzy (`ros-jazzy-desktop` + `python3-colcon-common-extensions` from `packages.ros.org/ros2/ubuntu noble main`), then follow **Case A Steps 1 & 2** above.
3. Once built, follow **Part 1** for daily runs.

---

# Part 3: Important Tips, Troubleshooting & Extras

### Why Each Tip Matters
* **VS Code Snap Terminal (`no such container "ros2_jazzy"`):**
  * **Why:** VS Code installed via Snap overrides `XDG_DATA_HOME` to `~/snap/code/...`, making Podman/Distrobox look in an empty folder instead of `~/.local/share/containers/storage`.
  * **Fix:** Use the normal Ubuntu Terminal app, or prefix with `XDG_DATA_HOME=$HOME/.local/share distrobox enter ros2_jazzy`.
* **Always Deactivate Conda (`conda deactivate`):**
  * **Why:** Conda's `(base)` environment puts Miniconda's Python ahead of Ubuntu 24.04's `/usr/bin/python3` (Python 3.12), causing `ModuleNotFoundError: No module named 'catkin_pkg'` during `colcon build` or `pinocchio_pywrap_default` errors at runtime.
* **When to Re-run `colcon build`:**
  * **Why:** Because we use `--symlink-install`, edits to Python scripts (`teleop_controller.py`, `record_and_plot.py`), launch files, `.sdf` worlds, and `.yaml` configs take effect **immediately** without rebuilding. You **must** re-run `colcon build --symlink-install` if you pull or edit C++ files (`falcon_publisher.cpp` — e.g., the `BEST_EFFORT` QoS update), add a new script to `CMakeLists.txt`, or rename/move the repository folder (since `install/setup.sh` stores absolute paths).
* **USB Permissions (`sudo chmod -R a+rw /dev/bus/usb`):**
  * **Why:** Without the udev rule, Linux resets USB device node permissions every time you unplug the Falcon or reboot. Also remember: **only one program at a time** can claim the Falcon USB (never run CHAI3D `./01-mydevice` and `falcon_publisher` simultaneously).
* **Missing ROS 2 / Build Packages (Fresh Ubuntu 24.04 or Distrobox Setup):**
  * **`apt` cannot find `ros-jazzy-*` packages:** Add the official ROS 2 apt repository first:
    ```bash
    sudo apt install -y software-properties-common curl
    sudo curl -sSL https://raw.githubusercontent.com/ros/rosdistro/master/ros.key -o /usr/share/keyrings/ros-archive-keyring.gpg
    echo "deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/ros-archive-keyring.gpg] http://packages.ros.org/ros2/ubuntu $(. /etc/os-release && echo $UBUNTU_CODENAME) main" | sudo tee /etc/apt/sources.list.d/ros2.list > /dev/null
    sudo apt update
    ```
  * **`colcon: command not found`:** `sudo apt install -y python3-colcon-common-extensions`
  * **`Findament_lint_auto.cmake` / `ament_cmake` CMake error building `falcon_ros2_cpp`:**
    ```bash
    sudo apt install -y ros-jazzy-ament-lint-auto ros-jazzy-ament-cmake
    ```
  * **`ros2 run` or `ros2 launch` not found:**
    ```bash
    sudo apt install -y ros-jazzy-ros2run ros-jazzy-ros2launch
    ```
  * **Missing GLFW when building CHAI3D / Force Dimension SDK (`sdk-3.17.7`):**
    ```bash
    sudo apt install -y libglfw3-dev
    ```

### Optional: Direct CHAI3D Hardware Viewer (Standalone Host Test)
If you ever want to test the Falcon hardware independently of ROS 2 / Gazebo (make sure `falcon_publisher` is stopped first):
```bash
cd ~/Downloads/chai3d*/chai3d*/bin/lin-x86_64
./01-mydevice
```
