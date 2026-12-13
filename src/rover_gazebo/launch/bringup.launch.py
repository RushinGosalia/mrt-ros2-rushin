
from launch import LaunchDescription
from launch.actions import ExecuteProcess
from launch_ros.actions import Node
from launch.substitutions import Command
from launch_ros.parameter_descriptions import ParameterValue
from ament_index_python.packages import get_package_share_directory
import os


def generate_launch_description():

    gazebo = ExecuteProcess(
        cmd=['gz', 'sim', '-r', os.path.join(
            get_package_share_directory('rover_gazebo'),
            'world.sdf')],
        output='screen'
    )

    robot_description = ParameterValue(
        Command([
            'xacro ',
            os.path.join(
                get_package_share_directory('rover_description'),
                'rover.urdf.xacro'
            )
        ]),
        value_type=str
    )

    rsp = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        parameters=[{
            'robot_description': robot_description,
            'use_sim_time': True
        }],
        output='screen'
    )

    spawn = Node(
        package='ros_gz_sim',
        executable='create',
        arguments=[
            '-topic', 'robot_description',
            '-name', 'rover',
            '-x', '-0.5',
            '-y', '0.0',
            '-z', '0.16'
    ],
    output='screen'
)

    bridge = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        arguments=[
            '--ros-args',
            '-p',
            'config_file:=' + os.path.join(
                get_package_share_directory('rover_gazebo'),
                'bridge.yaml'
            )
        ],
        output='screen'
    )

    return LaunchDescription([
        gazebo,
        rsp,
        spawn,
        bridge
    ])
