#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, ReliabilityPolicy, HistoryPolicy
from geometry_msgs.msg import Point
from std_msgs.msg import Float64

class FalconControl(Node):
    def __init__(self):
        super().__init__('falcon_control')
        
        self.positions = [0.0, -0.785398, 0.0, -2.356194, 0.0, 1.570796, 0.785398]
        
        self.pubs = [
            self.create_publisher(Float64, f'/world/empty/model/panda_left/joint/panda_left_joint{i+1}/cmd_pos', 10)
            for i in range(7)
        ]
        
        qos_haptic = QoSProfile(
            reliability=ReliabilityPolicy.BEST_EFFORT,
            history=HistoryPolicy.KEEP_LAST,
            depth=1,
        )
        self.create_subscription(Point, '/falcon1/position', self.on_falcon, qos_haptic)
        self.get_logger().info('✓ Falcon Control 启动 - 增益 500')

    def on_falcon(self, msg):
        self.positions[0] += msg.x * 0.02
        self.positions[1] += msg.y * 0.02
        self.positions[2] += msg.z * 0.02
        
        for i in range(7):
            self.positions[i] = max(-3.14, min(3.14, self.positions[i]))
        
        for i, pub in enumerate(self.pubs):
            cmd = Float64()
            cmd.data = self.positions[i]
            pub.publish(cmd)

rclpy.init()
node = FalconControl()
rclpy.spin(node)
rclpy.shutdown()
