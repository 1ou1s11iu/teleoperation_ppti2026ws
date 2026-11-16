import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, TimerAction, ExecuteProcess
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node

def generate_launch_description():
    
    pkg_ros_gz_sim = get_package_share_directory('ros_gz_sim')
    
    # 桌子SDF（高度0.5m）
    table_sdf = """<?xml version="1.0" ?>
<sdf version="1.8">
    <model name="table">
        <static>true</static>
        <link name="link">
            <collision name="surface">
                <pose>0.5 0 0.485 0 0 0</pose>
                <geometry><box><size>0.8 1.4 0.05</size></box></geometry>
                <surface>
                    <contact>
                        <collide_bitmask>0x01</collide_bitmask>
                    </contact>
                    <friction><ode><mu>0.8</mu><mu2>0.8</mu2></ode></friction>
                </surface>
            </collision>
            <visual name="surface">
                <pose>0.5 0 0.485 0 0 0</pose>
                <geometry><box><size>0.8 1.4 0.05</size></box></geometry>
                <material>
                    <ambient>0.5 0.3 0.1 1</ambient>
                    <diffuse>0.8 0.5 0.2 1</diffuse>
                </material>
            </visual>
            
            <collision name="leg1"><pose>0.85 0.65 0.2425 0 0 0</pose>
                <geometry><cylinder><radius>0.03</radius><length>0.5</length></cylinder></geometry>
            </collision>
            <visual name="leg1_visual"><pose>0.85 0.65 0.2425 0 0 0</pose>
                <geometry><cylinder><radius>0.03</radius><length>0.5</length></cylinder></geometry>
                <material><ambient>0.3 0.3 0.3 1</ambient></material>
            </visual>
            
            <collision name="leg2"><pose>0.85 -0.65 0.2425 0 0 0</pose>
                <geometry><cylinder><radius>0.03</radius><length>0.5</length></cylinder></geometry>
            </collision>
            <visual name="leg2_visual"><pose>0.85 -0.65 0.2425 0 0 0</pose>
                <geometry><cylinder><radius>0.03</radius><length>0.5</length></cylinder></geometry>
                <material><ambient>0.3 0.3 0.3 1</ambient></material>
            </visual>
            
            <collision name="leg3"><pose>0.15 0.65 0.2425 0 0 0</pose>
                <geometry><cylinder><radius>0.03</radius><length>0.5</length></cylinder></geometry>
            </collision>
            <visual name="leg3_visual"><pose>0.15 0.65 0.2425 0 0 0</pose>
                <geometry><cylinder><radius>0.03</radius><length>0.5</length></cylinder></geometry>
                <material><ambient>0.3 0.3 0.3 1</ambient></material>
            </visual>
            
            <collision name="leg4"><pose>0.15 -0.65 0.2425 0 0 0</pose>
                <geometry><cylinder><radius>0.03</radius><length>0.5</length></cylinder></geometry>
            </collision>
            <visual name="leg4_visual"><pose>0.15 -0.65 0.2425 0 0 0</pose>
                <geometry><cylinder><radius>0.03</radius><length>0.5</length></cylinder></geometry>
                <material><ambient>0.3 0.3 0.3 1</ambient></material>
            </visual>
        </link>
    </model>
</sdf>"""
    
    # 方块SDF（在桌子中间，z=0.6，尺寸10x10x10cm）
    box_sdf = """<?xml version="1.0" ?>
<sdf version="1.8">
    <model name="obstacle_box">
        <static>true</static>
        <link name="link">
            <collision name="collision">
                <pose>0.4 0 0.585 0 0 0</pose>
                <geometry>
                    <box><size>0.1 0.1 0.1</size></box>
                </geometry>
                <surface>
                    <contact>                                   
                        <collide_bitmask>0x01</collide_bitmask>
                    </contact>
                    <friction>
                        <ode><mu>0.9</mu><mu2>0.9</mu2></ode>
                    </friction>
                </surface>
            </collision>
            <visual name="visual">
                <pose>0.4 0 0.585 0 0 0</pose>
                <geometry>
                    <box><size>0.1 0.1 0.1</size></box>
                </geometry>
                <material>
                    <ambient>1 0 0 1</ambient>
                    <diffuse>1 0.2 0.2 1</diffuse>
                </material>
            </visual>
        </link>
    </model>
</sdf>"""
    
    # 启动官方Gazebo
    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource([
            os.path.join(
                get_package_share_directory('franka_gazebo_bringup'),
                'launch',
                'gazebo_joint_impedance_controller_example.launch.py'
            )
        ])
    )
    
    # Spawn桌子
    spawn_table = TimerAction(
        period=3.0,
        actions=[
            Node(
                package='ros_gz_sim',
                executable='create',
                arguments=[
                    '-name', 'table',
                    '-x', '0.0',
                    '-y', '0.0', 
                    '-z', '0.0',
                    '-string', table_sdf
                ],
                output='screen',
            )
        ]
    )
    
    # Spawn方块
    spawn_box = TimerAction(
        period=3.5,
        actions=[
            Node(
                package='ros_gz_sim',
                executable='create',
                arguments=[
                    '-name', 'obstacle_box',
                    '-x', '0.0',
                    '-y', '0.0', 
                    '-z', '0.0',
                    '-string', box_sdf
                ],
                output='screen',
            )
        ]
    )
    
    # 加载Falcon控制器（不激活）
    load_falcon = TimerAction(
        period=5.0,
        actions=[
            ExecuteProcess(
                cmd=['ros2', 'control', 'load_controller', 
                     'falcon_joint_impedance_controller', 
                     '-c', '/controller_manager'],
                output='screen'
            )
        ]
    )
    
    # 配置Falcon控制器
    configure_falcon = TimerAction(
        period=6.0,
        actions=[
            ExecuteProcess(
                cmd=['ros2', 'service', 'call', 
                     '/controller_manager/configure_controller',
                     'controller_manager_msgs/srv/ConfigureController',
                     '{name: falcon_joint_impedance_controller}'],
                output='screen'
            )
        ]
    )
    
    # 原子切换控制器
    switch_controllers = TimerAction(
        period=7.0,
        actions=[
            ExecuteProcess(
                cmd=['ros2', 'control', 'switch_controllers',
                     '--activate', 'falcon_joint_impedance_controller',
                     '--deactivate', 'joint_impedance_example_controller',
                     '-c', '/controller_manager'],
                output='screen'
            )
        ]
    )
    
    # Falcon节点
    falcon_node = TimerAction(
        period=8.0,
        actions=[
            Node(
                package='franka_teleop_ros2',
                executable='leader_falcon_node',
                output='screen'
            )
        ]
    )
    
    return LaunchDescription([
        gazebo,
        spawn_table,
        spawn_box,
        load_falcon,
        configure_falcon,
        switch_controllers,
        falcon_node,
    ])
