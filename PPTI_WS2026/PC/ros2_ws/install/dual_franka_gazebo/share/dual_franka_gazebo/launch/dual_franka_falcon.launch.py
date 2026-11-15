import os
import xacro
import re

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, TimerAction, GroupAction
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node, PushRosNamespace

def modify_urdf_plugin(urdf_string, namespace):
    pattern = r'(<plugin filename="franka_ign_ros2_control-system"[^>]*>)\s*(<parameters>[^<]*</parameters>)'
    def replacement(match):
        plugin_tag = match.group(1)
        parameters_tag = match.group(2)
        robot_param_node_tag = f'<robot_param_node>{namespace}/robot_state_publisher</robot_param_node>'
        robot_param_tag = '<robot_param>robot_description</robot_param>'
        return f'{plugin_tag}\n      {parameters_tag}\n      {robot_param_node_tag}\n      {robot_param_tag}'
    return re.sub(pattern, replacement, urdf_string)

def generate_launch_description():
    franka_description_dir = get_package_share_directory('franka_description')
    franka_teleop_dir = get_package_share_directory('franka_teleop_ros2')
    pkg_ros_gz_sim = get_package_share_directory('ros_gz_sim')
    
    os.environ['GZ_SIM_RESOURCE_PATH'] = os.path.dirname(franka_description_dir)
    
    franka_xacro_file = os.path.join(
        franka_description_dir, 'robots', 'fr3', 'fr3.urdf.xacro'
    )
    
    robot_description_left_raw = xacro.process_file(
        franka_xacro_file,
        mappings={
            'arm_id': 'panda_left',
            'hand': 'true',
            'ros2_control': 'true',
            'gazebo': 'true',
            'ee_id': 'franka_hand'
        }
    ).toxml()
    
    robot_description_left = modify_urdf_plugin(robot_description_left_raw, 'panda_left')
    
    table_sdf = """<?xml version="1.0" ?>
<sdf version="1.8">
    <model name="table">
        <static>true</static>
        <link name="link">
            <collision name="surface">
                <pose>0 0 0.4 0 0 0</pose>
                <geometry><box><size>0.8 1.4 0.05</size></box></geometry>
            </collision>
            <visual name="surface">
                <pose>0 0 0.4 0 0 0</pose>
                <geometry><box><size>0.8 1.4 0.05</size></box></geometry>
                <material><ambient>0.5 0.3 0.1 1</ambient><diffuse>0.8 0.5 0.2 1</diffuse></material>
            </visual>
        </link>
    </model>
</sdf>"""
    
    config_file = os.path.join(franka_teleop_dir, 'config', 'joint_trajectory_controller.yaml')
    
    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(pkg_ros_gz_sim, 'launch', 'gz_sim.launch.py')
        ),
        launch_arguments={'gz_args': 'empty.sdf -r'}.items(),
    )
    
    left_arm_group = GroupAction([
        PushRosNamespace('panda_left'),
        Node(
            package='robot_state_publisher',
            executable='robot_state_publisher',
            name='robot_state_publisher',
            output='both',
            parameters=[{'robot_description': robot_description_left}]
        ),
        Node(
            package='joint_state_publisher',
            executable='joint_state_publisher',
            name='joint_state_publisher',
            parameters=[{'source_list': ['joint_states'], 'rate': 30}],
        ),
    ])
    
    spawn_table = TimerAction(
        period=1.0,
        actions=[
            Node(
                package='ros_gz_sim',
                executable='create',
                arguments=['-name', 'table', '-x', '0.0', '-y', '0.0', '-z', '0.0', '-string', table_sdf],
                output='screen',
            )
        ]
    )
    
    spawn_left = TimerAction(
        period=2.0,
        actions=[
            Node(
                package='ros_gz_sim',
                executable='create',
                arguments=['-name', 'panda_left', '-x', '0.0', '-y', '0.85', '-z', '0.0', '-Y', '-1.5708', '-string', robot_description_left],
                output='screen',
            )
        ]
    )
    
    load_controller = TimerAction(
        period=4.0,
        actions=[
            Node(
                package='controller_manager',
                executable='spawner',
                arguments=['joint_trajectory_controller'],
                parameters=[{
                    'update_rate': 1000,
                    'joint_trajectory_controller': {
                        'type': 'joint_trajectory_controller/JointTrajectoryController',
                        'joints': ['panda_left_joint1', 'panda_left_joint2', 'panda_left_joint3',
                                  'panda_left_joint4', 'panda_left_joint5', 'panda_left_joint6',
                                  'panda_left_joint7'],
                        'command_interfaces': ['position'],
                        'state_interfaces': ['position', 'velocity'],
                        'state_publish_rate': 50.0,
                        'action_monitor_rate': 20.0,
                        'allow_partial_joints_goal': False,
                        'allow_integration_in_goal_trajectories': True,
                        'constraints': {'stopped_velocity_tolerance': 0.01}
                    }
                }],
                output='screen'
            )
        ]
    )
    
    leader_node = TimerAction(
        period=5.0,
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
        gazebo,
        left_arm_group,
        spawn_table,
        spawn_left,
        load_controller,
        leader_node,
    ])
