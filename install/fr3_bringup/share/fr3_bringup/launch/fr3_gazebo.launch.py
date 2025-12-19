'''
Author: error: error: git config user.name & please set dead value or install git && error: git config user.email & please set dead value or install git & please set dead value or install git
Date: 2025-11-14 15:38:36
LastEditors: error: error: git config user.name & please set dead value or install git && error: git config user.email & please set dead value or install git & please set dead value or install git
LastEditTime: 2025-12-04 17:58:38
FilePath: /src/fr3_bringup/launch/fr3_gazebo.launch.py
Description: 这是默认设置,请设置`customMade`, 打开koroFileHeader查看配置 进行设置: https://github.com/OBKoro1/koro1FileHeader/wiki/%E9%85%8D%E7%BD%AE
'''
from launch import LaunchDescription
from launch_ros.actions import Node
from launch.actions import RegisterEventHandler
from launch.event_handlers import OnProcessExit
from ament_index_python.packages import get_package_share_path
import os

from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource

from moveit_configs_utils import MoveItConfigsBuilder

from launch_ros.parameter_descriptions import ParameterValue
from launch.substitutions import Command

def generate_launch_description():
    robot_description_path = str(get_package_share_path('fr3_description'))
    robot_bringup_path = str(get_package_share_path('fr3_bringup'))
    ros_gz_sim_path = str(get_package_share_path('ros_gz_sim'))
    robot_moveit2_config_path = str(get_package_share_path('fr3_moveit2_config'))

    urdf_path = os.path.join(robot_description_path, 'urdf', 'fr3_gazebo_ros2_control.urdf.xacro')
    rviz_config_path = os.path.join(robot_moveit2_config_path, 'config', 'moveit.rviz')
    srdf_path = os.path.join(robot_moveit2_config_path, 'config', 'fr3.srdf')
    gazebo_config_path = os.path.join(robot_bringup_path, 'config', 'gazebo_bridge.yaml')

     # 机器人描述参数
    
    robot_description = ParameterValue(Command(['xacro ', urdf_path]), value_type=str)

    gz_sim_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(os.path.join(str(ros_gz_sim_path), 'launch', 'gz_sim.launch.py')),
        launch_arguments=[('gz_args', 'empty.sdf -r --physics-engine gz-physics-bullet-featherstone-plugin')])
    

    
    gazebo_bridge_node = Node(
        package="ros_gz_bridge",
        executable="parameter_bridge",
        parameters=[{'config_file': gazebo_config_path}],
    )


    moveit_config = (
        MoveItConfigsBuilder("fr3", package_name="fr3_moveit2_config")
        .robot_description(file_path=urdf_path)
        .robot_description_semantic(srdf_path)
        .moveit_cpp(file_path=os.path.join(robot_moveit2_config_path, 'config', 'moveit_cpp.yaml'))
        .to_moveit_configs()
    )
    # gazebo_sim_node = Node(
    #     package="ros_gz_sim",
    #     executable="create",
    #     arguments=['-topic', 'robot_description'],
    # )
    gazebo_sim_node = Node(
        package="ros_gz_sim",
        executable="create",
        arguments=['-string',moveit_config.robot_description['robot_description'], '-x', '0.0', '-y', '0.0', '-z', '0.0'],
    )

    # 启动节点
    robot_state_publisher_node = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        name='robot_state_publisher',
        respawn=True,
        output='both',
        parameters=[moveit_config.robot_description,
                    {'use_sim_time': True},
                    {"publish_frequency": 30.0,},],
    )

    rviz_node = Node(
        package="rviz2",
        executable="rviz2",
        output="log",
        arguments=["-d", rviz_config_path],
        parameters=[
            moveit_config.robot_description,
            moveit_config.robot_description_semantic,
            moveit_config.robot_description_kinematics,
            moveit_config.planning_pipelines,
            moveit_config.joint_limits,
            {'use_sim_time': True},
        ],
    )
    # static_tf_node = Node(
    #     package='tf2_ros',
    #     executable='static_transform_publisher',
    #     arguments=['0', '0', '0', '0', '0', '0', 'world', 'base_link'],
    #     output='screen',
    # )

    # 启动 Gazebo Sim（Ignition Gazebo）
    # gz_sim_launch = IncludeLaunchDescription(
    #     PythonLaunchDescriptionSource(os.path.join(str(ros_gz_sim_path), 'launch', 'gz_sim.launch.py')),
    #     launch_arguments={'gz_args': 'empty.sdf -r'}.items()
    # )



    # gazebo_sim_node = Node(
    #     package="ros_gz_sim",
    #     executable="create",
    #     arguments=['-string', moveit_config.robot_description['robot_description'], '-x', '0.0', '-y', '0.0', '-z', '0.0'],
    # )

    # move_group_node = IncludeLaunchDescription(
    #     PythonLaunchDescriptionSource(os.path.join(str(robot_moveit2_config_path), 'launch', 'move_group.launch.py')),
    #     launch_arguments={'use_sim_time': 'true'}.items()
    # )

    move_group_node = Node(
        package="moveit_ros_move_group",
        executable="move_group",
        output="screen",
        parameters=[
            moveit_config.to_dict(),
            {'use_sim_time': True},
        ],
    )

    test_moveit_node = Node(
        name="moveit_py",
        package="fr3_commander_py",
        executable="test_moveit",
        output="both",
        parameters=[
            moveit_config.to_dict(),
            {'use_sim_time': True}
        ],
    )

    joint_state_controller_spawner = Node(
        package="controller_manager",
        executable="spawner",
        arguments=["joint_state_broadcaster"],
    )

    arm_controller_spawner = Node(
        package="controller_manager",
        executable="spawner",
        arguments=["arm_controller"],
    )
    
    load_joint_state_broadcaster = RegisterEventHandler(
        event_handler=OnProcessExit(
            target_action=gazebo_sim_node,
            on_exit=[joint_state_controller_spawner],
        )
    )

    load_arm_controller = RegisterEventHandler(
        event_handler=OnProcessExit(
            target_action=joint_state_controller_spawner, # 等上一个加载完再加载这个
            on_exit=[arm_controller_spawner],
        )
    )

    load_test_node = RegisterEventHandler(
        event_handler=OnProcessExit(
            target_action=arm_controller_spawner,
            on_exit=[test_moveit_node],
        )
    )

    return LaunchDescription([
        gz_sim_launch,
        gazebo_bridge_node,
        # static_tf_node,
        gazebo_sim_node,
        robot_state_publisher_node,
        rviz_node,
        # joint_state_controller_spawner,
        # arm_controller_spawner,
        # move_group_node,
        # test_moveit_node,
        load_joint_state_broadcaster,
        load_arm_controller,
        load_test_node,
    ])
