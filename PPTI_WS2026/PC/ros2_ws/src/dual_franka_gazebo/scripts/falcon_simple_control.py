#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, ReliabilityPolicy, HistoryPolicy
from geometry_msgs.msg import Point
from sensor_msgs.msg import JointState
from std_msgs.msg import Float64MultiArray
import numpy as np

class FalconSimpleControl(Node):
    def __init__(self):
        super().__init__('falcon_simple_control')
        
        self.declare_parameter('scale_factor', 2.0)
        self.scale = self.get_parameter('scale_factor').value
        
        qos_profile = QoSProfile(
            reliability=ReliabilityPolicy.BEST_EFFORT,
            history=HistoryPolicy.KEEP_LAST,
            depth=10
        )
        
        self.falcon_sub = self.create_subscription(
            Point, '/falcon1/position', self.falcon_callback, qos_profile)
        
        self.joint_sub = self.create_subscription(
            JointState, '/joint_states', self.joint_callback, 10)
        
        self.cmd_pub = self.create_publisher(
            Float64MultiArray,
            '/joint_position_example_controller/commands',
            10)
        
        self.home_position = [0.0, -0.5, 0.0, -2.0, 0.0, 1.5, 0.8]
        
        self.current_joints = None
        
        self.falcon_center = None
        
        self.use_incremental = True
        
        self.get_logger().info(f'Falcon Simple Control started (scale: {self.scale})')
        self.get_logger().info('Move your Falcon to set the center position...')
        
        self.create_timer(1.0, self.check_connection)
    
    def check_connection(self):
        if self.falcon_center is None:
            self.get_logger().info('Waiting for Falcon data...', throttle_duration_sec=5.0)
    
    def joint_callback(self, msg):
        if 'fr3_joint1' in msg.name:
            joint_positions = []
            for i in range(1, 8):
                joint_name = f'fr3_joint{i}'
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
        
        cmd = Float64MultiArray()
        cmd.data = [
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
            cmd.data[i] = max(joint_limits[i][0], min(joint_limits[i][1], cmd.data[i]))
        
        self.cmd_pub.publish(cmd)
        
        if self.get_clock().now().nanoseconds % 1000000000 < 100000000:
            self.get_logger().info(
                f'Offset: dx={dx:.3f}, dy={dy:.3f}, dz={dz:.3f} | '
                f'J1={cmd.data[0]:.2f}, J2={cmd.data[1]:.2f}, J3={cmd.data[2]:.2f}'
            )

def main(args=None):
    rclpy.init(args=args)
    node = FalconSimpleControl()
    
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()