from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    return LaunchDescription([
        Node(
            package='rover_basics',
            executable='battery_node',
        ),
        Node(
            package='rover_basics',
            executable='mode_server',
        ),
    ])