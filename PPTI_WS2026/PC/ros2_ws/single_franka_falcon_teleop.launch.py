import os
import xacro
import re

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, TimerAction, GroupAction, ExecuteProcess
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node, PushRosNamespace

def modify_urdf_for_effort_control(urdf_string, namespace):
    """修改URDF，添加effort控制接口并配置controller_manager"""
    
    # 1. 添加robot_param配置
    pattern1 = r'(<plugin filename="[^"]*ros2_control-system[^"]*"[^>]*>)\s*(<parameters>[^<]*</parameters>)'
    def replacement1(match):
        plugin_tag = match.group(1)
        parameters_tag = match.group(2)
        robot_param_node_tag = f'<robot_param_node>{namespace}/robot_state_publisher</robot_param_node>'
        robot_param_tag = '<robot_param>robot_description</robot_param>'
        return f'{plugin_tag}\n      {parameters_tag}\n      {robot_param_node_tag}\n      {robot_param_tag}'
    
    urdf_string = re.sub(pattern1, replacement1, urdf_string)
    
    # 2. 为每个关节添加effort接口
    # 找到所有<joint name="fr3_jointX">并在其<command_interface>中添加effort
    joint_pattern = r'(<joint name="fr3_joint[1-7]">.*?)(</joint>)'
    
    def add_effort_interface(match):
        joint_content = match.group(1)
        joint_end = match.group(2)
        
        # 检查是否已有effort接口
        if 'command_interface name="effort"' not in joint_content:
            # 在最后一个command_interface后添加effort
            if '<command_interface name="velocity"/>' in joint_content:
                joint_content = joint_content.replace(
                    '<command_interface name="velocity"/>',
                    '<command_interface name="velocity"/>\n      <command_interface name="effort"/>'
                )
        
        return joint_content + joint_end
    
    urdf_string = re.sub(joint_pattern, add_effort_interface, urdf_string, flags=re.DOTALL)
    
    return urdf_string

def generate_launch_description():
    
    # 获取路径
    franka_description_dir = get_package_share_directory('franka_description')
    franka_teleop_dir = get_package_share_directory('franka_teleop_ros2')
    pkg_ros_gz_sim = get_package_share_directory('ros_gz_sim')
    
    # 设置Gazebo资源路径
    os.environ['GZ_SIM_RESOURCE_PATH'] = os.path.dirname(franka_description_dir)
    
    # 生成xacro
    franka_xacro_file = os.path.join(
        franka_description_dir, 'robots', 'fr3', 'fr3.urdf.xacro'
    )
    
    # 生成URDF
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
    
    # 修改URDF添加effort接口
    robot_description = modify_urdf_for_effort_control(robot_description_raw, 'panda_left')
    
    # 桌子SDF
    table_sdf = """<?xml version="1.0" ?>
<sdf version="1.8">
    <model name="table">
        <static>true</static>
        <link name="link">
            <collision name="surface">
                <pose>0 0 0.4 0 0 0</pose>
                <geometry>
                    <box><size>0.8 1.4 0.05</size></box>
                </geometry>
                <surface>
                    <contact><collide_bitmask>0x01</collide_bitmask></contact>
                    <friction><ode><mu>0.6</mu><mu2>0.6</mu2></ode></friction>
                </surface>
            </collision>
            <visual name="surface">
                <pose>0 0 0.4 0 0 0</pose>
                <geometry><box><size>0.8 1.4 0.05</size></box></geometry>
                <material>
                    <ambient>0.5 0.3 0.1 1</ambient>
                    <diffuse>0.8 0.5 0.2 1</diffuse>
                </material>
            </visual>
            
            <collision name="leg1"><pose>0.35 0.65 0.2 0 0 0</pose>
                <geometry><cylinder><radius>0.03</radius><length>0.4</length></cylinder></geometry>
            </collision>
            <visual name="leg1_visual"><pose>0.35 0.65 0.2 0 0 0</pose>
                <geometry><cylinder><radius>0.03</radius><length>0.4</length></cylinder></geometry>
                <material><ambient>0.3 0.3 0.3 1</ambient></material>
            </visual>
            
            <collision name="leg2"><pose>0.35 -0.65 0.2 0 0 0</pose>
                <geometry><cylinder><radius>0.03</radius><length>0.4</length></cylinder></geometry>
            </collision>
            <visual name="leg2_visual"><pose>0.35 -0.65 0.2 0 0 0</pose>
                <geometry><cylinder><radius>0.03</radius><length>0.4</length></cylinder></geometry>
                <material><ambient>0.3 0.3 0.3 1</ambient></material>
            </visual>
            
            <collision name="leg3"><pose>-0.35 0.65 0.2 0 0 0</pose>
                <geometry><cylinder><radius>0.03</radius><length>0.4</length></cylinder></geometry>
            </collision>
            <visual name="leg3_visual"><pose>-0.35 0.65 0.2 0 0 0</pose>
                <geometry><cylinder><radius>0.03</radius><length>0.4</length></cylinder></geometry>
                <material><ambient>0.3 0.3 0.3 1</ambient></material>
            </visual>
            
            <collision name="leg4"><pose>-0.35 -0.65 0.2 0 0 0</pose>
                <geometry><cylinder><radius>0.03</radius><length>0.4</length></cylinder></geometry>
            </collision>
            <visual name="leg4_visual"><pose>-0.35 -0.65 0.2 0 0 0</pose>
                <geometry><cylinder><radius>0.03</radius><length>0.4</length></cylinder></geometry>
                <material><ambient>0.3 0.3 0.3 1</ambient></material>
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
            parameters=[{'source_list': ['joint_states'], 'rate': 30}],
        ),
    ])
    
    # Spawn桌子
    spawn_table = TimerAction(
        period=1.0,
        actions=[Node(
            package='ros_gz_sim', executable='create',
            arguments=['-name', 'table', '-x', '0.0', '-y', '0.0', '-z', '0.0', '-string', table_sdf],
            output='screen',
        )]
    )
    
    # Spawn机械臂
    spawn_arm = TimerAction(
        period=2.0,
        actions=[Node(
            package='ros_gz_sim', executable='create',
            arguments=['-name', 'fr3', '-x', '0.0', '-y', '0.85', '-z', '0.0', '-Y', '-1.5708', '-string', robot_description],
            output='screen',
        )]
    )
    
    # 加载控制器（用bash脚本）
    load_controllers = TimerAction(
        period=4.0,
        actions=[ExecuteProcess(
            cmd=['bash', '-c', '''
                ros2 control load_controller joint_state_broadcaster -c /controller_manager --set-state active && \
                ros2 control load_controller falcon_joint_impedance_controller -c /controller_manager && \
                ros2 param set /controller_manager falcon_joint_impedance_controller.arm_id fr3 && \
                ros2 param set /controller_manager falcon_joint_impedance_controller.k_gains "[100.0, 100.0, 100.0, 100.0, 50.0, 30.0, 10.0]" && \
                ros2 param set /controller_manager falcon_joint_impedance_controller.d_gains "[10.0, 10.0, 10.0, 10.0, 5.0, 3.0, 1.0]" && \
                ros2 param set /controller_manager falcon_joint_impedance_controller.workspace_scale 0.5 && \
                ros2 service call /controller_manager/configure_controller controller_manager_msgs/srv/ConfigureController "{name: 'falcon_joint_impedance_controller'}" && \
                ros2 control set_controller_state falcon_joint_impedance_controller active -c /controller_manager
            '''],
            shell=True,
            output='screen'
        )]
    )
    
    # Falcon节点
    falcon_node = TimerAction(
        period=8.0,
        actions=[Node(
            package='franka_teleop_ros2',
            executable='leader_falcon_node',
            name='leader_falcon',
            output='screen'
        )]
    )
    
    return LaunchDescription([
        gazebo,
        arm_group,
        spawn_table,
        spawn_arm,
        load_controllers,
        falcon_node,
    ])
