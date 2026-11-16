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
    
    # 找到插件配置并添加robot_param_node
    pattern = r'(<plugin filename="franka_ign_ros2_control-system"[^>]*>)\s*(<parameters>[^<]*</parameters>)'
    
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
    pkg_ros_gz_sim = get_package_share_directory('ros_gz_sim')
    
    # 设置Gazebo资源路径
    os.environ['GZ_SIM_RESOURCE_PATH'] = os.path.dirname(franka_description_dir)
    
    # 生成xacro文件路径
    franka_xacro_file = os.path.join(
        franka_description_dir, 'robots', 'fr3', 'fr3.urdf.xacro'
    )
    
    # 生成左臂URDF并修改（在y=0.85位置，朝左）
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
    
    # 桌子的SDF模型
    table_sdf = """<?xml version="1.0" ?>
<sdf version="1.8">
    <model name="table">
        <static>true</static>
        <link name="link">
            <!-- 桌面 -->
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
                    <specular>0.1 0.1 0.1 1</specular>
                </material>
            </visual>
            
            <!-- 桌腿 (4条) -->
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
    
    # 左臂组（在y=0.85，朝左）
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
    
    # Spawn左臂 - 在y=0.85，朝左
    spawn_left = TimerAction(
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
                    '-Y', '-1.5708',  # 旋转-90度朝左（-π/2弧度）
                    '-string', robot_description_left
                ],
                output='screen',
            )
        ]
    )
    
    # 🔥 新增：加载joint_state_broadcaster控制器（spawn后3秒）
    load_joint_state_broadcaster = TimerAction(
        period=3.0,
        actions=[
            ExecuteProcess(
                cmd=['ros2', 'control', 'load_controller', '--set-state', 'active',
                     'joint_state_broadcaster'],
                output='screen'
            )
        ]
    )
    
    # 🔥 新增：加载示例控制器（spawn后4秒）
    load_joint_impedance_controller = TimerAction(
        period=4.0,
        actions=[
            ExecuteProcess(
                cmd=['ros2', 'control', 'load_controller', '--set-state', 'active',
                     'joint_impedance_example_controller'],
                output='screen'
            )
        ]
    )
    
    # 🔥 新增：RViz可视化（可选）
    rviz_file = os.path.join(franka_description_dir, 'rviz', 'visualize_franka.rviz')
    rviz = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        namespace='panda_left',
        arguments=['--display-config', rviz_file, '-f', 'world'],
        output='screen'
    )
    
    return LaunchDescription([
        gazebo,
        left_arm_group,
        spawn_table,
        spawn_left,
        load_joint_state_broadcaster,  # 🔥 新增
        load_joint_impedance_controller,  # 🔥 新增
        rviz,  # 🔥 新增
    ])