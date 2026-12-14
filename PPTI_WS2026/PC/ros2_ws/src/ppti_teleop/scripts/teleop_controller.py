#!/usr/bin/python3

import os
import numpy as np
import pinocchio as pin
import xacro

import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, ReliabilityPolicy, HistoryPolicy
from ament_index_python.packages import get_package_share_directory
from geometry_msgs.msg import Point, Vector3
from sensor_msgs.msg import JointState
from std_msgs.msg import Float64MultiArray, Int32


class TeleopControllerNode(Node):
    def __init__(self):
        super().__init__('ppti_teleop_controller')

        # Tunable ROS 2 parameters
        self.declare_parameter('workspace_scale', 3.5)
        self.declare_parameter('k_pos', 150.0)       # Translational stiffness [N/m]
        self.declare_parameter('k_rot', 15.0)        # Rotational stiffness [Nm/rad]
        self.declare_parameter('k_null', 10.0)       # Nullspace stiffness [Nm/rad]
        self.declare_parameter('force_scale', 0.05)  # Robot force [N] -> Falcon force [N]
        self.declare_parameter('max_falcon_force', 3.0)

        self.workspace_scale = float(self.get_parameter('workspace_scale').value)
        k_pos = float(self.get_parameter('k_pos').value)
        k_rot = float(self.get_parameter('k_rot').value)
        self.k_null = float(self.get_parameter('k_null').value)
        self.d_null = 2.0 * np.sqrt(self.k_null)
        self.force_scale = float(self.get_parameter('force_scale').value)
        self.max_falcon_force = float(self.get_parameter('max_falcon_force').value)

        # 6x6 Cartesian stiffness & critically-damped damping matrices
        d_pos = 2.0 * np.sqrt(k_pos)
        d_rot = 2.0 * np.sqrt(k_rot)
        self.K_6x6 = np.diag([k_pos, k_pos, k_pos, k_rot, k_rot, k_rot])
        self.D_6x6 = np.diag([d_pos, d_pos, d_pos, d_rot, d_rot, d_rot])

        # Franka FR3 torque safety limits [Nm]
        self.tau_max = np.array([87.0, 87.0, 87.0, 87.0, 12.0, 12.0, 12.0])

        # Load Franka FR3 URDF into Pinocchio --> Critical to load the URDF with the correct parameters for Gazebo and the hand
        pkg = get_package_share_directory('franka_description')
        xacro_path = os.path.join(pkg, 'robots', 'fr3', 'fr3.urdf.xacro')
        urdf_xml = xacro.process_file(
            xacro_path,
            mappings={'hand': 'true', 'ee_id': 'franka_hand'},
        ).toxml()

        self.model = pin.buildModelFromXML(urdf_xml)
        self.data = self.model.createData()
        self.ee_frame_id = self.model.getFrameId('fr3_hand_tcp')
        if self.ee_frame_id >= self.model.nframes:
            raise RuntimeError('Frame "fr3_hand_tcp" not found in URDF model!')

        self.joint_names = [f'fr3_joint{i}' for i in range(1, 8)]
        self.n_extra_q = self.model.nq - 7
        self.n_extra_v = self.model.nv - 7

        self.current_q = None
        self.current_dq = None

        # Initial robot reference pose 
        self.x_0 = None
        self.R_d = None
        self.q_0 = None
        self.last_x_d = None

        self.falcon_center = None
        self.latest_falcon_pos = None
        self.falcon_offset = np.zeros(3)
        self.clutch_engaged = False
        self.last_buttons = 0

        qos_haptic = QoSProfile(
            reliability=ReliabilityPolicy.BEST_EFFORT,
            history=HistoryPolicy.KEEP_LAST,
            depth=1,
        )

        self.falcon_sub = self.create_subscription(
            Point, '/falcon1/position', self.falcon_callback, qos_haptic
        )
        self.buttons_sub = self.create_subscription(
            Int32, '/falcon1/buttons', self.buttons_callback, 10
        )
        self.joint_sub = self.create_subscription(
            JointState, '/joint_states', self.joint_callback, 10
        )

        self.effort_pub = self.create_publisher(
            Float64MultiArray, '/effort_controller/commands', 10
        )
        self.force_pub = self.create_publisher(
            Vector3, '/falcon1/force_feedback', qos_haptic
        )
        self.ee_pos_pub = self.create_publisher(
            Point, '/fr3/ee_position', 10
        )
        self.ee_target_pub = self.create_publisher(
            Point, '/fr3/ee_target', 10
        )

        # Dedicated 200 Hz control loop (holds pose against gravity even before Falcon moves)
        self.tick = 0
        self.control_timer = self.create_timer(0.005, self.control_loop)

        self.get_logger().info(
            f'PPTI Impedance Controller ready (Pinocchio nq={self.model.nq}, '
            f'K_pos={k_pos}, K_rot={k_rot}, scale={self.workspace_scale}). '
            'Waiting for /joint_states...'
        )

    def joint_callback(self, msg: JointState):
        # Map joint states in fr3_joint1..7 order
        name_to_idx = {name: i for i, name in enumerate(msg.name)}
        if all(j in name_to_idx for j in self.joint_names):
            self.current_q = np.array(
                [msg.position[name_to_idx[j]] for j in self.joint_names], dtype=float
            )
            if len(msg.velocity) >= len(msg.name):
                self.current_dq = np.array(
                    [msg.velocity[name_to_idx[j]] for j in self.joint_names], dtype=float
                )
            else:
                self.current_dq = np.zeros(7, dtype=float)

    def falcon_callback(self, msg: Point):
        pos = np.array([msg.x, msg.y, msg.z], dtype=float)
        self.latest_falcon_pos = pos
        if self.falcon_center is None:
            self.falcon_center = pos.copy()
            self.get_logger().info(f'Recorded Falcon center: {self.falcon_center.round(4)}')
            return
        if not self.clutch_engaged:
            self.falcon_offset = pos - self.falcon_center

    def buttons_callback(self, msg: Int32):
        # Novint Falcon 4-button bitmask: PLUS=0x1, FORWARD=0x2, CENTER(waves)=0x4, MINUS=0x8
        buttons = msg.data
        clutch_pressed = bool(buttons & 0x4)

        if buttons != self.last_buttons:
            self.get_logger().info(
                f'Falcon buttons: {buttons} (clutch={"ON - move hand freely" if clutch_pressed else "OFF - robot following"})'
            )
            self.last_buttons = buttons

        if clutch_pressed and not self.clutch_engaged:
            # Clutch pressed: freeze robot target at current x_d
            if self.last_x_d is not None:
                self.x_0 = self.last_x_d.copy()
            self.falcon_offset = np.zeros(3)
            self.clutch_engaged = True
        elif not clutch_pressed and self.clutch_engaged:
            # Clutch released: re-anchor Falcon center at current hand position (zero jump!)
            if self.latest_falcon_pos is not None:
                self.falcon_center = self.latest_falcon_pos.copy()
            self.falcon_offset = np.zeros(3)
            self.clutch_engaged = False

    def control_loop(self):
        if self.current_q is None or self.current_dq is None:
            return

        # Pad joint vectors for the 2 gripper finger joints in fr3.urdf.xacro
        q_full = np.concatenate([self.current_q, np.zeros(self.n_extra_q)])
        dq_full = np.concatenate([self.current_dq, np.zeros(self.n_extra_v)])

        # 1. Forward Kinematics -> current EE position x and rotation R
        pin.forwardKinematics(self.model, self.data, q_full, dq_full)
        pin.updateFramePlacements(self.model, self.data)
        ee_pose = self.data.oMf[self.ee_frame_id]
        x = ee_pose.translation
        R = ee_pose.rotation

        # Capture initial pose on the very first tick
        if self.x_0 is None:
            self.x_0 = x.copy()
            self.R_d = R.copy()
            self.q_0 = self.current_q.copy()
            self.get_logger().info(f'Captured initial FR3 EE pose x_0: {self.x_0.round(4)}')

        # 2. Geometric Jacobian J(q) (6x7 in world-aligned frame)
        J_full = pin.computeFrameJacobian(
            self.model,
            self.data,
            q_full,
            self.ee_frame_id,
            pin.ReferenceFrame.LOCAL_WORLD_ALIGNED,
        )
        J = J_full[:, :7]

        # 3. Desired 3D position from Falcon offset (map Falcon axes -> FR3 world axes)
        # Falcon: +z is toward user, +x is right, +y is up -> map cleanly to FR3 world (x forward, y left, z up)
        delta_x = np.array([
            -self.falcon_offset[2],  # Falcon depth -> Robot forward/back (X)
            -self.falcon_offset[0],  # Falcon right/left -> Robot left/right (Y)
             self.falcon_offset[1],  # Falcon up/down -> Robot up/down (Z)
        ])
        x_d = self.x_0 + self.workspace_scale * delta_x
        self.last_x_d = x_d.copy()

        # Publish aligned world-frame Franka EE position & Falcon target for logging/plotting
        ee_msg = Point(x=float(x[0]), y=float(x[1]), z=float(x[2]))
        tgt_msg = Point(x=float(x_d[0]), y=float(x_d[1]), z=float(x_d[2]))
        self.ee_pos_pub.publish(ee_msg)
        self.ee_target_pub.publish(tgt_msg)

        # 4. 6D pose error & 6D end-effector velocity
        err_pos = x_d - x
        err_rot = pin.log3(self.R_d @ R.T)
        err_6d = np.concatenate([err_pos, err_rot])
        v_6d = J @ self.current_dq

        # 5. Impedance/Torque control law:
        #    Compute tau = J^T * (K*(x_d - x) - D*dx) + tau_null + g(q) --> General law for impedance control in joint space
        #    and publish 7 joint torques on self.effort_pub + haptic force on self.force_pub
        F_6d = self.K_6x6 @ err_6d - self.D_6x6 @ v_6d
        tau_task = J.T @ F_6d

        # 6. Nullspace posture torque (keeps 7-DOF elbow from drifting)
        N_proj = np.eye(7) - J.T @ np.linalg.pinv(J.T, rcond=1e-4)
        tau_null = N_proj @ (self.k_null * (self.q_0 - self.current_q) - self.d_null * self.current_dq)

        # 7. Gravity compensation g(q) --> so we don't have to hold the robot up manually with the Falcon
        g = pin.computeGeneralizedGravity(self.model, self.data, q_full)[:7]

        # 8. Total clamped joint torque command
        tau = np.clip(tau_task + tau_null + g, -self.tau_max, self.tau_max)

        effort_msg = Float64MultiArray()
        effort_msg.data = tau.tolist()
        self.effort_pub.publish(effort_msg)

        # 9. Haptic force feedback back to Falcon (zero while clutching so hand moves freely)
        if self.clutch_engaged:
            F_falcon = np.zeros(3)
        else:
            F_robot = F_6d[:3]
            F_falcon = np.clip(
                -self.force_scale * np.array([-F_robot[1], F_robot[2], -F_robot[0]]),
                -self.max_falcon_force,
                self.max_falcon_force,
            )
        force_msg = Vector3()
        force_msg.x = float(F_falcon[0])
        force_msg.y = float(F_falcon[1])
        force_msg.z = float(F_falcon[2])
        self.force_pub.publish(force_msg)

        # Periodic status log (every 1 second at 200 Hz)
        self.tick += 1
        if self.tick % 200 == 0:
            self.get_logger().info(
                f'EE x={x.round(3)} | x_d={x_d.round(3)} | '
                f'F_falcon={F_falcon.round(2)} N'
            )


def main(args=None):
    rclpy.init(args=args)
    node = TeleopControllerNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()
