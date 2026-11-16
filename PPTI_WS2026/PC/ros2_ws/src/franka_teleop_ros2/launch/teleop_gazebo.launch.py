import os
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, TimerAction
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare
from launch.substitutions import PathJoinSubstitution
from ament_index_python.packages import get_package_share_directory

def generate_launch_description():
    
    # 获取配置文件路径
    config_file = os.path.join(
        get_package_share_directory('franka_teleop_ros2'),
        'config',
        'falcon_joint_impedance_controller.yaml'
    )
    
    # 1. 启动Gazebo
    gazebo_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource([
            PathJoinSubstitution([
                FindPackageShare('franka_gazebo_bringup'),
                'launch',
                'gazebo_joint_impedance_controller_example.launch.py'
            ])
        ])
    )
    
    # 2. 加载配置参数
    load_params = TimerAction(
        period=2.0,
        actions=[
            Node(
                package='ros2_controllers_test_nodes',
                executable='publisher_joint_trajectory_controller',
                parameters=[config_file],
                output='screen'
            )
        ]
    )
    
    # 3. 加载 falcon controller
    load_falcon_controller = TimerAction(
        period=3.0,
        actions=[
            Node(
                package='controller_manager',
                executable='spawner',
                arguments=[
                    'falcon_joint_impedance_controller',
                    '--controller-manager', '/controller_manager'
                ],
                output='screen'
            )
        ]
    )
    
    # 4. 切换 controller
    switch_controller = TimerAction(
        period=5.0,
        actions=[
            Node(
                package='controller_manager',
                executable='switch_controllers',
                arguments=[
                    '--activate', 'falcon_joint_impedance_controller',
                    '--deactivate', 'joint_impedance_example_controller'
                ],
                output='screen'
            )
        ]
    )
    
    # 5. 启动 Falcon leader node
    leader_node = TimerAction(
        period=7.0,
        actions=[
            Node(
                package='franka_teleop_ros2',
                executable='leader_falcon_node',
                name='leader_falcon',
                output='screen'
            )
        ]
    )
    
    return LaunchDescription([
        gazebo_launch,
        load_params,
        load_falcon_controller,
        switch_controller,
        leader_node,
    ])
