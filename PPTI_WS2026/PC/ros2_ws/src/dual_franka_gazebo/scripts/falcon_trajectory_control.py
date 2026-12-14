#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, ReliabilityPolicy, HistoryPolicy
from geometry_msgs.msg import Point
from sensor_msgs.msg import JointState
from trajectory_msgs.msg import JointTrajectory, JointTrajectoryPoint
from builtin_interfaces.msg import Duration
import numpy as np

class FalconTrajectoryControl(Node):
    def __init__(self):
        super().__init__('falcon_trajectory_control')
        
        self.declare_parameter('scale_factor', 3.0)
        self.scale = self.get_parameter('scale_factor').value
        
        qos_profile = QoSProfile(
            reliability=ReliabilityPolicy.BEST_EFFORT,
            history=HistoryPolicy.KEEP_LAST,
            depth=1
        )
        
        self.falcon_sub = self.create_subscription(
            Point, '/falcon1/position', self.falcon_callback, qos_profile)
        
        self.joint_sub = self.create_subscription(
            JointState, '/joint_states', self.joint_callback, 10)
        
        self.cmd_pub = self.create_publisher(
            JointTrajectory,
            '/joint_trajectory_controller/joint_trajectory',
            10)
        
        self.home_position = [0.0, -0.5, 0.0, -2.0, 0.0, 1.5, 0.8]
        
        self.current_joints = None
        
        self.falcon_center = None
        
        self.joint_names = [
            'fr3_joint1', 'fr3_joint2', 'fr3_joint3', 'fr3_joint4',
            'fr3_joint5', 'fr3_joint6', 'fr3_joint7'
        ]
        
        self.use_incremental = True
        
        self.timer = self.create_timer(0.05, self.control_loop)  # 20Hz
        
        self.target_position = self.home_position.copy()
        
        self.get_logger().info(f'Falcon Trajectory Control started (scale: {self.scale})')
        self.get_logger().info('Move your Falcon to set the center position...')
    
    def joint_callback(self, msg):
        if 'fr3_joint1' in msg.name:
            joint_positions = []
            for joint_name in self.joint_names:
                if joint_name in msg.name:
                    idx = msg.name.index(joint_name)
                    joint_positions.append(msg.position[idx])
            
            if len(joint_positions) == 7:
                self.current_joints = joint_positions
    
    def falcon_callback(self, msg):
        
        if self.falcon_center is None:
            self.falcon_center = [msg.x, msg.y, msg.z]
            self.get_logger().info(f'✓ Falcon center set: [{msg.x:.3f}, {msg.y:.3f}, {msg.z:.3f}]')
            self.get_logger().info('✓ You can now move the Falcon to control the robot!')
            return
        
        dx = msg.x - self.falcon_center[0]
        dy = msg.y - self.falcon_center[1]
        dz = msg.z - self.falcon_center[2]
        
        if self.use_incremental and self.current_joints is not None:
            base_position = self.current_joints
        else:
            base_position = self.home_position
        
        self.target_position = [
            base_position[0] + dy * self.scale,
            base_position[1] - dz * self.scale,
            base_position[2] + dx * self.scale,
            base_position[3],
            base_position[4],
            base_position[5],
            base_position[6]
        ]
        
        joint_limits = [
            (-2.9, 2.9), (-1.8, 1.8), (-2.9, 2.9), (-3.1, -0.1),
            (-2.9, 2.9), (0.4, 4.6), (-3.1, 3.1)
        ]
        
        for i in range(7):
            self.target_position[i] = max(joint_limits[i][0], 
                                         min(joint_limits[i][1], self.target_position[i]))
    
    def control_loop(self):
        
        if self.falcon_center is None:
            return
        
        traj = JointTrajectory()
        traj.joint_names = self.joint_names
        
        point = JointTrajectoryPoint()
        point.positions = self.target_position
        point.velocities = [0.0] * 7
        point.time_from_start = Duration(sec=0, nanosec=100000000)
        
        traj.points = [point]
        
        self.cmd_pub.publish(traj)

def main(args=None):
    rclpy.init(args=args)
    node = FalconTrajectoryControl()
    
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()