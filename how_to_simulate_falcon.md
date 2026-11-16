# How to Create the Simulated (Mock) Falcon Leader Node

Use this guide to create a Python script (`mock_falcon.py`) that replaces the physical Novint Falcon when developing at home.

---

## 1. Where to Create the File
Create a new file named `mock_falcon.py` inside your PC ROS 2 workspace:
```text
~/Downloads/Teleoperation_with_robot_arm/PPTI_WS2026/PC/ros2_ws/mock_falcon.py
```

---

## 2. What the Simulated Falcon Needs to Do

### A. Real Falcon Workspace Values (Keep Your Math in This Range)
* **Units:** Meters (`m`) for position, Meters/sec (`m/s`) for velocity, Newtons (`N`) for force.
* **Center Position:** `x = 0.12`, `y = 0.00`, `z = 0.00`
* **Safe Sine Wave Amplitude (`A`):** `0.03` meters ($3\text{ cm}$)
* **Safe Frequency (`f`):** `0.2` Hz (1 full cycle every 5 seconds)
* **Loop Rate:** `100` Hz (`dt = 0.01` seconds)

---

### B. Topics to Publish & Subscribe
To work with **both** Trajectory Mode (Mode A) and Impedance Mode (Mode B), your ROS 2 node should:

1. **Publish Position (for Mode A — Trajectory Control):**
   * **Topic:** `/falcon1/position`
   * **Type:** `geometry_msgs.msg.Point`
   * **Note:** During the **first 1 second** (`t < 1.0`), always publish the exact center `(0.12, 0.0, 0.0)` so the follower node records a clean starting center.

2. **Publish Velocity (for Mode B — 1 kHz Impedance Control):**
   * **Topic:** `/falcon_joint_impedance_controller/command`
   * **Type:** `std_msgs.msg.Float64MultiArray` (`msg.data = [vx, vy, vz]`)

3. **Subscribe to Force Feedback:**
   * **Topic 1:** `/falcon1/force_feedback` (`geometry_msgs.msg.Vector3`)
   * **Topic 2:** `/falcon_joint_impedance_controller/feedback` (`std_msgs.msg.Float64MultiArray`)

---

## 3. Step-by-Step Implementation Checklist

1. **Imports:**
   Import `math`, `time`, `rclpy`, `Node`, `Point`, `Vector3`, and `Float64MultiArray`.
2. **Node Setup (`__init__`):**
   * Create the publishers and subscribers listed above.
   * Store `self.start_time = time.time()`, `self.tick = 0`, and `self.force = [0.0, 0.0, 0.0]`.
   * Create a timer running every `0.01` seconds (`100` Hz).
3. **Timer Loop (`timer_callback`):**
   * Compute elapsed time: `t = time.time() - self.start_time`.
   * **If `t < 1.0` (Warm-up / Centering):**
     * `x, y, z = 0.12, 0.0, 0.0`
     * `vx, vy, vz = 0.0, 0.0, 0.0`
   * **Else (`t >= 1.0` — Smooth Sine Wave):**
     * Let `tau = t - 1.0`, `A = 0.03`, `w = 2.0 * math.pi * 0.2`
     * Position:
       * `x = 0.12 + A * math.sin(w * tau)`
       * `y = 0.00 + A * math.sin(w * tau)`
       * `z = 0.00 + (A * 0.5) * math.sin(w * tau)`
     * Velocity (derivative of position):
       * `vx = A * w * math.cos(w * tau)`
       * `vy = A * w * math.cos(w * tau)`
       * `vz = (A * 0.5) * w * math.cos(w * tau)`
   * Publish `Point(x=x, y=y, z=z)` and `Float64MultiArray(data=[vx, vy, vz])`.
   * Every 100 ticks (`self.tick % 100 == 0`), print the sent position and received force feedback.

---

## 4. How to Run & Test It With Gazebo

### Terminal 1 — Start Gazebo + Franka Follower
```bash
distrobox enter ros2_jazzy
conda deactivate
cd ~/Downloads/Teleoperation*/PPTI*/PC/ros2_ws
source /opt/ros/jazzy/setup.bash
source install/setup.bash
L=single_franka_trajectory.launch.py
ros2 launch dual_franka_gazebo $L
```

### Terminal 2 — Run Your Simulated Falcon Script
```bash
distrobox enter ros2_jazzy
conda deactivate
cd ~/Downloads/Teleoperation*/PPTI*/PC/ros2_ws
source /opt/ros/jazzy/setup.bash
python3 mock_falcon.py
```
