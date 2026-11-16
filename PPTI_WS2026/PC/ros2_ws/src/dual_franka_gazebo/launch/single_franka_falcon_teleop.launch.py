import os
import xacro
import re

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, TimerAction, GroupAction, ExecuteProcess
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node, PushRosNamespace

def modify_urdf_plugin(urdf_string, namespace):
    """修改URDF中的gz_ros2_control插件，添加robot_param_node"""
    pattern = r'(<plugin filename="[^"]*ros2_control-system[^"]*"[^>]*>)\s*(<parameters>[^<]*</parameters>)'
    
    def replacement(match):
        plugin_tag = match.group(1)
        parameters_tag = match.group(2)
        robot_param_node_tag = f'<robot_param_node>{namespace}/robot_state_publisher</robot_param_node>'
        robot_param_tag = '<robot_param>robot_description</robot_param>'
        return f'{plugin_tag}\n      {parameters_tag}\n      {robot_param_node_tag}\n      {robot_param_tag}'
    
    modified_urdf = re.sub(pattern, replacement, urdf_string)
    return modified_urdf

def generate_launch_description():
    
    # 获取路径
    franka_description_dir = get_package_share_directory('franka_description')
    franka_teleop_dir = get_package_share_directory('franka_teleop_ros2')
    pkg_ros_gz_sim = get_package_share_directory('ros_gz_sim')
    
    # 设置Gazebo资源路径
    os.environ['GZ_SIM_RESOURCE_PATH'] = os.path.dirname(franka_description_dir)
    
    # 生成xacro文件路径
    franka_xacro_file = os.path.join(
        franka_description_dir, 'robots', 'fr3', 'fr3.urdf.xacro'
    )
    
    # 生成机械臂URDF
    robot_description_raw = xacro.process_file(
        franka_xacro_file,
        mappings={
            'arm_id': 'panda_left',
            'hand': 'true',
            'ros2_control': 'true',
            'gazebo': 'true',
            'ee_id': 'franka_hand'
        }
    ).toxml()
    
    robot_description = modify_urdf_plugin(robot_description_raw, 'panda_left')
    
    # 桌子SDF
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
                <surface>
                    <contact>
                        <collide_bitmask>0x01</collide_bitmask>
                    </contact>
                    <friction>
                        <ode>
                            <mu>0.6</mu>
                            <mu2>0.6</mu2>
                        </ode>
                    </friction>
                </surface>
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
                    <specular>0.1 0.1 0.1 1</specular>
                </material>
            </visual>
            
            <!-- 4个桌腿 -->
            <collision name="leg1">
                <pose>0.35 0.65 0.2 0 0 0</pose>
                <geometry>
                    <cylinder><radius>0.03</radius><length>0.4</length></cylinder>
                </geometry>
            </collision>
            <visual name="leg1_visual">
                <pose>0.35 0.65 0.2 0 0 0</pose>
                <geometry>
                    <cylinder><radius>0.03</radius><length>0.4</length></cylinder>
                </geometry>
                <material>
                    <ambient>0.3 0.3 0.3 1</ambient>
                    <diffuse>0.5 0.5 0.5 1</diffuse>
                </material>
            </visual>
            
            <collision name="leg2">
                <pose>0.35 -0.65 0.2 0 0 0</pose>
                <geometry>
                    <cylinder><radius>0.03</radius><length>0.4</length></cylinder>
                </geometry>
            </collision>
            <visual name="leg2_visual">
                <pose>0.35 -0.65 0.2 0 0 0</pose>
                <geometry>
                    <cylinder><radius>0.03</radius><length>0.4</length></cylinder>
                </geometry>
                <material>
                    <ambient>0.3 0.3 0.3 1</ambient>
                    <diffuse>0.5 0.5 0.5 1</diffuse>
                </material>
            </visual>
            
            <collision name="leg3">
                <pose>-0.35 0.65 0.2 0 0 0</pose>
                <geometry>
                    <cylinder><radius>0.03</radius><length>0.4</length></cylinder>
                </geometry>
            </collision>
            <visual name="leg3_visual">
                <pose>-0.35 0.65 0.2 0 0 0</pose>
                <geometry>
                    <cylinder><radius>0.03</radius><length>0.4</length></cylinder>
                </geometry>
                <material>
                    <ambient>0.3 0.3 0.3 1</ambient>
                    <diffuse>0.5 0.5 0.5 1</diffuse>
                </material>
            </visual>
            
            <collision name="leg4">
                <pose>-0.35 -0.65 0.2 0 0 0</pose>
                <geometry>
                    <cylinder><radius>0.03</radius><length>0.4</length></cylinder>
                </geometry>
            </collision>
            <visual name="leg4_visual">
                <pose>-0.35 -0.65 0.2 0 0 0</pose>
                <geometry>
                    <cylinder><radius>0.03</radius><length>0.4</length></cylinder>
                </geometry>
                <material>
                    <ambient>0.3 0.3 0.3 1</ambient>
                    <diffuse>0.5 0.5 0.5 1</diffuse>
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
    
    # 机械臂组
    arm_group = GroupAction([
        PushRosNamespace('panda_left'),
        
        Node(
            package='robot_state_publisher',
            executable='robot_state_publisher',
            name='robot_state_publisher',
            output='both',
            parameters=[{'robot_description': robot_description}]
        ),
        
        Node(
            package='joint_state_publisher',
            executable='joint_state_publisher',
            name='joint_state_publisher',
            parameters=[{
                'source_list': ['joint_states'],
                'rate': 30
            }],
        ),
    ])
    
    # Spawn桌子
    spawn_table = TimerAction(
        period=1.0,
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
    
    # Spawn机械臂
    spawn_arm = TimerAction(
        period=2.0,
        actions=[
            Node(
                package='ros_gz_sim',
                executable='create',
                arguments=[
                    '-name', 'panda_left',
                    '-x', '0.0',
                    '-y', '0.85',
                    '-z', '0.0',
                    '-Y', '-1.5708',
                    '-string', robot_description
                ],
                output='screen',
            )
        ]
    )
    
    # 加载控制器
    load_joint_state_broadcaster = TimerAction(
        period=4.0,
        actions=[
            ExecuteProcess(
                cmd=['ros2', 'control', 'load_controller', 
                     '--set-state', 'active',
                     'joint_state_broadcaster',
                     '-c', '/panda_left/controller_manager'],
                output='screen'
            )
        ]
    )
    
    load_falcon_controller = TimerAction(
        period=5.0,
        actions=[
            ExecuteProcess(
                cmd=['ros2', 'control', 'load_controller',
                     '--set-state', 'active', 
                     'falcon_joint_impedance_controller',
                     '-c', '/panda_left/controller_manager',
                     '--param-file', os.path.join(franka_teleop_dir, 'config', 'panda_left_falcon_controller.yaml')],
                output='screen'
            )
        ]
    )
    
    # Falcon节点
    falcon_node = TimerAction(
        period=7.0,
        actions=[
            Node(
                package='franka_teleop_ros2',
                executable='leader_falcon_node',
                name='leader_falcon',
                namespace='panda_left',
                remappings=[
                    ('/panda_left/falcon_joint_impedance_controller/command', 
                     '/panda_left/falcon_joint_impedance_controller/command'),
                    ('/panda_left/falcon_joint_impedance_controller/feedback', 
                     '/panda_left/falcon_joint_impedance_controller/feedback'),
                ],
                output='screen'
            )
        ]
    )
    
    return LaunchDescription([
        gazebo,
        arm_group,
        spawn_table,
        spawn_arm,
        load_joint_state_broadcaster,
        load_falcon_controller,
        falcon_node,
    ])
