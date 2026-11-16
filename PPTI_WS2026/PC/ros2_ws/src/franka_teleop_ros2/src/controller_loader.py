#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
import subprocess
import time

class ControllerLoader(Node):
    def __init__(self):
        super().__init__('controller_loader')
        
        self.get_logger().info('等待 controller_manager...')
        time.sleep(3)
        
        self.get_logger().info('启动 forward_command_controller')
        
        # 直接调用 spawner 命令
        cmd = [
            'ros2', 'run', 'controller_manager', 'spawner',
            'forward_command_controller',
            '--controller-manager', '/controller_manager'
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode == 0:
            self.get_logger().info('控制器加载成功！')
        else:
            self.get_logger().error(f'控制器加载失败: {result.stderr}')

rclpy.init()
node = ControllerLoader()
rclpy.spin(node)
rclpy.shutdown()
