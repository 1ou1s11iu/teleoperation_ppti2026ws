import os
import xacro
import re

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, TimerAction, ExecuteProcess
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node

def generate_launch_description():
    
    # 获取路径
    franka_description_dir = get_package_share_directory('franka_description')
    pkg_ros_gz_sim = get_package_share_directory('ros_gz_sim')
    dual_franka_dir = get_package_share_directory('dual_franka_gazebo')
    
    # 设置Gazebo资源路径
    os.environ['GZ_SIM_RESOURCE_PATH'] = os.path.dirname(franka_description_dir)
    
    # 生成xacro文件路径
    franka_xacro_file = os.path.join(
        franka_description_dir, 'robots', 'fr3', 'fr3.urdf.xacro'
    )
    
    # 生成机器人URDF
    robot_description_raw = xacro.process_file(
        franka_xacro_file,
        mappings={
            'arm_id': 'fr3',
            'hand': 'true',
            'ros2_control': 'true',
            'gazebo': 'true',
            'ee_id': 'franka_hand'
        }
    ).toxml()
    
    # 修改URDF中的控制器配置路径
    config_path = os.path.join(dual_franka_dir, 'config', 'joint_trajectory_controller.yaml')
    
    # 替换gazebo插件中的parameters路径
    pattern = r'<parameters>[^<]*</parameters>'
    replacement = f'<parameters>{config_path}</parameters>'
    robot_description = re.sub(pattern, replacement, robot_description_raw)
    
    print(f"[Launch] Using controller config: {config_path}")
    
    # 桌子的SDF模型
    table_sdf = """<?xml version="1.0" ?>
<sdf version="1.8">
    <model name="table">
        <static>true</static>
        <link name="link">
            <collision name="surface">
                <pose>0 0 0.4 0 0 0</pose>
                <geometry>
                    <box>
                        <size>0.8 1.4 0.05</size>
                    </box>
                </geometry>
            </collision>
            <visual name="surface">
                <pose>0 0 0.4 0 0 0</pose>
                <geometry>
                    <box>
                        <size>0.8 1.4 0.05</size>
                    </box>
                </geometry>
                <material>
                    <ambient>0.5 0.3 0.1 1</ambient>
                    <diffuse>0.8 0.5 0.2 1</diffuse>
                </material>
            </visual>
        </link>
    </model>
</sdf>"""
    
    # 启动Gazebo
    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(pkg_ros_gz_sim, 'launch', 'gz_sim.launch.py')
        ),
        launch_arguments={'gz_args': 'empty.sdf -r'}.items(),
    )
    
    # 机器人状态发布器
    robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        name='robot_state_publisher',
        output='both',
        parameters=[{'robot_description': robot_description}]
    )
    
    # 关节状态发布器
    joint_state_publisher = Node(
        package='joint_state_publisher',
        executable='joint_state_publisher',
        name='joint_state_publisher',
        parameters=[{
            'source_list': ['joint_states'],
            'rate': 30
        }],
    )
    
    # Spawn桌子
    spawn_table = TimerAction(
        period=1.0,
        actions=[
            Node(
                package='ros_gz_sim',
                executable='create',
                arguments=['-name', 'table', '-string', table_sdf],
                output='screen',
            )
        ]
    )
    
    # Spawn机器人
    spawn_robot = TimerAction(
        period=2.0,
        actions=[
            Node(
                package='ros_gz_sim',
                executable='create',
                arguments=['-topic', '/robot_description'],
                output='screen',
            )
        ]
    )
    
    # 加载关节状态广播器
    load_joint_state_broadcaster = TimerAction(
        period=4.0,
        actions=[
            ExecuteProcess(
                cmd=['ros2', 'control', 'load_controller', '--set-state', 'active',
                     'joint_state_broadcaster'],
                output='screen'
            )
        ]
    )
    
    # 加载JointTrajectoryController
    load_trajectory_controller = TimerAction(
        period=6.0,
        actions=[
            ExecuteProcess(
                cmd=['ros2', 'control', 'load_controller', '--set-state', 'active',
                     'joint_trajectory_controller'],
                output='screen'
            )
        ]
    )
    
    # Falcon遥操作节点
    falcon_teleop = TimerAction(
        period=8.0,
        actions=[
            Node(
                package='dual_franka_gazebo',
                executable='falcon_trajectory_control.py',
                name='falcon_trajectory_control',
                output='screen',
                parameters=[{'scale_factor': 3.0}]
            )
        ]
    )
    
    return LaunchDescription([
        gazebo,
        robot_state_publisher,
        joint_state_publisher,
        spawn_table,
        spawn_robot,
        load_joint_state_broadcaster,
        load_trajectory_controller,
        falcon_teleop,
    ])