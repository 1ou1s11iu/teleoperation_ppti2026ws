import os
import xacro

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, RegisterEventHandler
from launch.event_handlers import OnProcessExit
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    # Launch argument: choose 'joint_trajectory_controller' ---> for stiff movement basedon joint angles and handled automatically by Gaazebo
    #  or 'effort_controller' for the torque/impedance controller (manual control of joint torques) --- for impedance control 
    controller_arg = DeclareLaunchArgument(
        'controller',
        default_value='effort_controller',
        description='Controller to spawn (joint_trajectory_controller or effort_controller)',
    )
    controller_name = LaunchConfiguration('controller')

    pkg_ppti_teleop = get_package_share_directory('ppti_teleop')
    pkg_franka_desc = get_package_share_directory('franka_description')
    pkg_ros_gz_sim  = get_package_share_directory('ros_gz_sim')

    world_file = os.path.join(pkg_ppti_teleop, 'worlds', 'teleop_world.sdf')
    xacro_file = os.path.join(pkg_franka_desc, 'robots', 'fr3', 'fr3.urdf.xacro')

    # Ensure Gazebo can find franka_description meshes
    os.environ['GZ_SIM_RESOURCE_PATH'] = (
        os.path.dirname(pkg_franka_desc) + ':' + os.environ.get('GZ_SIM_RESOURCE_PATH', '')
    )


    robot_description = xacro.process_file(
        xacro_file,
        mappings={
            'ros2_control': 'true',
            'gazebo': 'true',
            'gazebo_effort': 'true',
            'hand': 'true',
            'ee_id': 'franka_hand',
        },
    ).toxml()

    # 1. Start Gazebo with our SDF world file
    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(pkg_ros_gz_sim, 'launch', 'gz_sim.launch.py')
        ),
        launch_arguments={'gz_args': f'-r {world_file}'}.items(),
    )

    # 2. Bridge simulation clock and wrist F/T wrench from Gazebo to ROS 2
    clock_bridge = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        arguments=[
            '/clock@rosgraph_msgs/msg/Clock[gz.msgs.Clock',
            '/fr3/wrist_wrench@geometry_msgs/msg/WrenchStamped[gz.msgs.Wrench',
        ],
        output='screen',
    )

    # 3. Publish robot TF and /robot_description
    robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        parameters=[{'robot_description': robot_description, 'use_sim_time': True}],
        output='screen',
    )

    # 4. Spawn Franka FR3 into Gazebo from /robot_description
    spawn_robot = Node(
        package='ros_gz_sim',
        executable='create',
        arguments=['-name', 'fr3', '-topic', '/robot_description', '-x', '0.0', '-y', '0.0', '-z', '0.0'],
        output='screen',
    )

    # 5. Spawn joint_state_broadcaster once robot is spawned 
    spawn_jsb = Node(
        package='controller_manager',
        executable='spawner',
        arguments=['joint_state_broadcaster', '--controller-manager', '/controller_manager'],
        output='screen',
    )

    # 6. Spawn the selected arm controller once joint_state_broadcaster is active
    spawn_arm_controller = Node(
        package='controller_manager',
        executable='spawner',
        arguments=[controller_name, '--controller-manager', '/controller_manager'],
        output='screen',
    )

    return LaunchDescription([
        controller_arg,
        gazebo,
        clock_bridge,
        robot_state_publisher,
        spawn_robot,
        RegisterEventHandler(
            OnProcessExit(target_action=spawn_robot, on_exit=[spawn_jsb])
        ),
        RegisterEventHandler(
            OnProcessExit(target_action=spawn_jsb, on_exit=[spawn_arm_controller])
        ),
    ])
