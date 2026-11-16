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
            ├── franka_description/     # Franka Emika URDF/Xacro models & meshes (FR3, Panda, Duo)
            ├── dual_franka_gazebo/     # Gazebo launch files & Python teleop bridge scripts
            └── franka_teleop_ros2/     # Custom C++ impedance controllers & Falcon leader nodes
```

### A. Raspberry Pi Side (`PPTI_WS2026/RaspberryPi/`)
* **`libnifalcon/`**: The C++ driver library for communicating with the Novint Falcon over USB (`libusb-1.0`), loading its firmware (`novint_T2.bin`), and computing forward/inverse delta-robot kinematics (`FalconKinematicStamper`).
  * Includes Linux udev rules at `PPTI_WS2026/RaspberryPi/libnifalcon/linux/40-novint-falcon-udev.rules`.
* **`falcon_ros2_cpp` (`src/falcon_publisher.cpp`)**: A ROS 2 C++ node that:
  * Opens the Falcon USB device, loads the firmware, and runs a 100 Hz I/O loop.
  * Publishes the 3D end-effector position `(x, y, z)` to `/falcon1/position` (`geometry_msgs/msg/Point`) and `/falcon1/position_stamped` (`geometry_msgs/msg/PointStamped`).
  * Subscribes to `/falcon1/force_feedback` (`geometry_msgs/msg/Vector3`) to apply haptic force feedback to the user's hand.

### B. PC Side (`PPTI_WS2026/PC/ros2_ws/`)
* **`franka_description`**: Official Franka Emika URDF/Xacro models (`fr3.urdf.xacro`), meshes, and `gz_ros2_control` configuration that bridges `ros2_control` with Gazebo.
* **`dual_franka_gazebo`**: Simulation launch files and Python teleoperation bridge nodes for Gazebo:
  * `scripts/falcon_trajectory_control.py`: Subscribes to `/falcon1/position`, records the initial Falcon position as the center, maps Falcon `(dx, dy, dz)` offsets to the first 3 joints of the Franka arm (`fr3_joint1..3`), and publishes 20 Hz `JointTrajectory` messages to `/joint_trajectory_controller/joint_trajectory`.
  * `scripts/falcon_simple_control.py`: Similar to trajectory control, but publishes `Float64MultiArray` commands to `/joint_position_example_controller/commands`.
* **`franka_teleop_ros2`**: Custom C++ `ros2_control` impedance controllers and a direct Falcon leader node:
  * `src/falcon_joint_impedance_controller.cpp`: A custom torque (`effort`) controller that integrates velocity commands (`~/command`), computes joint-space PD impedance torques ($\tau_d = K(q_d - q) - D\dot{q}$), and publishes scaled joint torques back as haptic force feedback (`~/feedback`).
  * `src/leader_falcon.cpp` & `src/dual_leader_falcon.cpp`: Bridges Falcon velocities and force feedback with `FalconJointImpedanceController`.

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
        Falcon <-->|"USB (100Hz I/O)"| libnifalcon
        libnifalcon <--> falcon_pub
    end

    subgraph PC ["PC (PPTI_WS2026/PC/ros2_ws)"]
        subgraph TeleopNodes ["Teleop Bridge Nodes (Choose Mode)"]
            traj_node["falcon_trajectory_control.py<br/>(Mode A: Trajectory Control)"]
            simple_node["falcon_simple_control.py<br/>(Mode B: Position Control)"]
            dual_leader["dual_leader_falcon.cpp<br/>(Mode C: Impedance + Force Feedback)"]
        end

        subgraph ROS2Control ["ros2_control (/controller_manager)"]
            jtc["joint_trajectory_controller"]
            jpec["joint_position_example_controller"]
            fjic["falcon_joint_impedance_controller.cpp"]
            jsb["joint_state_broadcaster"]
        end

        subgraph GazeboSim ["Gazebo (ros_gz_sim)"]
            ign_plugin["gz_ros2_control"]
            fr3_model["Franka FR3 URDF + Table<br/>(franka_description)"]
            ign_plugin <--> fr3_model
        end
    end

    %% ROS 2 Network Connections
    falcon_pub -->|"/falcon1/position"| traj_node
    falcon_pub -->|"/falcon1/position"| simple_node
    falcon_pub -->|"/falcon1/position"| dual_leader
    dual_leader -->|"/falcon1/force_feedback"| falcon_pub

    %% Internal PC Connections
    jsb -->|"/joint_states"| traj_node
    jsb -->|"/joint_states"| simple_node

    traj_node -->|"/joint_trajectory_controller/joint_trajectory"| jtc
    simple_node -->|"/joint_position_example_controller/commands"| jpec
    dual_leader <-->|"~/command & ~/feedback"| fjic

    jtc --> ign_plugin
    jpec --> ign_plugin
    fjic --> ign_plugin
    ign_plugin --> jsb
```

---

## 3. Quick Guides

* **[`how_to_run.md`](how_to_run.md)**: Minimal, copy-paste-ready commands to build and run the Falcon + Franka Gazebo simulation inside the `ros2_jazzy` Distrobox container.
* **[`how_to_simulate_falcon.md`](how_to_simulate_falcon.md)**: Step-by-step instructions to create a simulated (`mock_falcon.py`) node so you can test and develop with Gazebo at home without the physical Falcon hardware.
