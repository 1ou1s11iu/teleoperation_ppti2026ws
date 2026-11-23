import os
import xacro
import re

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, TimerAction, ExecuteProcess
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node

def generate_launch_description():
    
    franka_description_dir = get_package_share_directory('franka_description')
    pkg_ros_gz_sim = get_package_share_directory('ros_gz_sim')
    dual_franka_dir = get_package_share_directory('dual_franka_gazebo')
    
    os.environ['GZ_SIM_RESOURCE_PATH'] = os.path.dirname(franka_description_dir)
    
    franka_xacro_file = os.path.join(
        franka_description_dir, 'robots', 'fr3', 'fr3.urdf.xacro'
    )
    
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
    
    config_path = os.path.join(dual_franka_dir, 'config', 'joint_trajectory_controller.yaml')
    
    pattern = r'<parameters>[^<]*</parameters>'
    replacement = f'<parameters>{config_path}</parameters>'
    robot_description = re.sub(pattern, replacement, robot_description_raw)
    
    print(f"[Launch] Using controller config: {config_path}")
    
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
    
    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(pkg_ros_gz_sim, 'launch', 'gz_sim.launch.py')
        ),
        launch_arguments={'gz_args': 'empty.sdf -r'}.items(),
    )
    
    robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        name='robot_state_publisher',
        output='both',
        parameters=[{'robot_description': robot_description}]
    )
    
    joint_state_publisher = Node(
        package='joint_state_publisher',
        executable='joint_state_publisher',
        name='joint_state_publisher',
        parameters=[{
            'source_list': ['joint_states'],
            'rate': 30
        }],
    )
    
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