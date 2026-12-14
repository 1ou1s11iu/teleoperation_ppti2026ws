# Teleoperation with Robot Arm (Novint Falcon + Franka FR3 in Gazebo)

This repository (**`PPTI_WS2026`**) contains a **ROS 2 Teleoperation System** designed to control a simulated **Franka Emika (FR3 / Panda) 7-DOF robotic arm** in **Gazebo (Ignition / GZ Sim)** using a **Novint Falcon 3-DOF haptic device**, either over a local network via a **Raspberry Pi** or connected directly to the PC.

---

## 1. Repository Structure & Components

The codebase is organized into two main environments under `PPTI_WS2026/`:

```text
PPTI_WS2026/
├── RaspberryPi/                  # Code to run on the Raspberry Pi connected to the Falcon
│   ├── libnifalcon/              # Open-source C++ USB driver & kinematics library for Novint Falcon
│   └── falcon_ws/                # ROS 2 workspace for the Raspberry Pi
│       └── src/
│           └── falcon_ros2_cpp/  # Publishes /falcon1/position & subscribes to /falcon1/force_feedback
└── PC/                           # Code to run on the simulation PC
    └── ros2_ws/                  # Main ROS 2 workspace for Gazebo simulation & controllers
        ├── single_franka_falcon_teleop.launch.py
        └── src/
            ├── ppti_teleop/            # Clean 6D impedance controller, Gazebo world, launch & plotter
            ├── franka_description/     # Franka Emika URDF/Xacro models & meshes (FR3, Panda, Duo)
            ├── dual_franka_gazebo/     # Legacy Gazebo launch files & Python teleop bridge scripts
            └── franka_teleop_ros2/     # Legacy C++ impedance controllers & Falcon leader nodes
```

### A. Raspberry Pi / Driver Side (`PPTI_WS2026/RaspberryPi/`)
* **`libnifalcon/`**: The C++ driver library for communicating with the Novint Falcon over USB (`libusb-1.0`), loading its firmware (`NOVINT_FALCON_NVENT_FIRMWARE`), and computing forward/inverse delta-robot kinematics (`FalconKinematicStamper`).
  * Includes Linux udev rules at `PPTI_WS2026/RaspberryPi/libnifalcon/linux/40-novint-falcon-udev.rules`.
* **`falcon_ros2_cpp` (`src/falcon_publisher.cpp`)**: A ROS 2 C++ node that:
  * Opens the Falcon USB device, loads the firmware, and runs a hardware-paced **1 kHz** USB I/O loop with a 100 ms force safety watchdog and `±5.0 N` clamp.
  * Publishes the 3D end-effector position `(x, y, z)` to `/falcon1/position` (`geometry_msgs/msg/Point`, `BEST_EFFORT`) and button bitmask to `/falcon1/buttons` (`std_msgs/msg/Int32`, `RELIABLE`, change-driven + 10 Hz heartbeat).
  * Subscribes to `/falcon1/force_feedback` (`geometry_msgs/msg/Vector3`, `BEST_EFFORT`) to apply haptic force feedback to the user's hand.

### B. PC Side (`PPTI_WS2026/PC/ros2_ws/`)
* **`ppti_teleop`** *(active stack)*:
  * `launch/teleop_sim.launch.py` & `worlds/teleop_world.sdf`: Launches Gazebo with the Franka FR3, work table, dynamic target block, `ros2_control` (`effort_controller` / `joint_trajectory_controller`), and a 1 kHz wrist Force/Torque sensor bridged to `/fr3/wrist_wrench`.
  * `scripts/teleop_controller.py`: 200 Hz 6D Cartesian Impedance Controller (Pinocchio) with gravity compensation, nullspace posture control, center-button (`0x4`) workspace clutching, and bilateral haptic force feedback.
  * `scripts/record_and_plot.py`: Records live teleoperation CSV logs and auto-generates 6 presentation PNG graphs.
* **`franka_description`**: Official Franka Emika URDF/Xacro models (`fr3.urdf.xacro`), meshes, wrist F/T sensor definition, and `gz_ros2_control` configuration bridging `ros2_control` with Gazebo.
* **`dual_franka_gazebo`** *(legacy)*: Earlier simulation launch files and Python joint-space teleoperation bridge scripts (`falcon_trajectory_control.py`, `falcon_simple_control.py`).
* **`franka_teleop_ros2`** *(legacy)*: Earlier custom C++ `ros2_control` joint-impedance controllers (`falcon_joint_impedance_controller.cpp`) and Falcon leader nodes (`leader_falcon.cpp`, `dual_leader_falcon.cpp`).

---

## 2. System Architecture & File Connections

```mermaid
flowchart LR
    subgraph Hardware ["Hardware"]
        Falcon["Novint Falcon<br/>(3-DOF Haptic Device)"]
    end

    subgraph RPi ["Falcon Driver (PPTI_WS2026/RaspberryPi)"]
        libnifalcon["libnifalcon<br/>(USB Driver & Kinematics)"]
        falcon_pub["falcon_ros2_cpp<br/>(falcon_publisher.cpp)"]
        Falcon <-->|"USB (1 kHz I/O)"| libnifalcon
        libnifalcon <--> falcon_pub
    end

    subgraph PC ["PC (PPTI_WS2026/PC/ros2_ws)"]
        subgraph TeleopNodes ["Teleop & Evaluation Nodes (ppti_teleop)"]
            imp_ctrl["teleop_controller.py<br/>(200 Hz 6D Pinocchio Impedance)"]
            recorder["record_and_plot.py<br/>(CSV Logger + 6 PNG Plots)"]
        end

        subgraph ROS2Control ["ros2_control (/controller_manager, 1 kHz)"]
            eff_ctrl["effort_controller<br/>(JointGroupEffortController)"]
            jtc["joint_trajectory_controller<br/>(Optional Position Mode)"]
            jsb["joint_state_broadcaster"]
        end

        subgraph GazeboSim ["Gazebo (ros_gz_sim)"]
            ign_plugin["gz_ros2_control + ros_gz_bridge"]
            fr3_model["Franka FR3 + Wrist F/T + Table/Block<br/>(franka_description + teleop_world.sdf)"]
            ign_plugin <--> fr3_model
        end
    end

    %% ROS 2 Connections
    falcon_pub -->|"/falcon1/position & /buttons"| imp_ctrl
    imp_ctrl -->|"/falcon1/force_feedback"| falcon_pub

    %% Internal PC Connections
    jsb -->|"/joint_states"| imp_ctrl
    imp_ctrl -->|"/effort_controller/commands"| eff_ctrl
    imp_ctrl -->|"/fr3/ee_position & /ee_target"| recorder
    ign_plugin -->|"/fr3/wrist_wrench (1 kHz)"| recorder

    eff_ctrl --> ign_plugin
    jtc --> ign_plugin
    ign_plugin --> jsb
```

---

## 3. Quick Guides

* **[`how_to_run.md`](how_to_run.md)**: Minimal, copy-paste-ready commands to build and run the Falcon + Franka Gazebo simulation inside the `ros2_jazzy` Distrobox container or on local Ubuntu 24.04.
