"""Map an area using keyboard driving, RPLIDAR, RF2O, and SLAM Toolbox."""

import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare
from nav2_common.launch import RewrittenYaml


def generate_launch_description():
    """Create the LiDAR-only mapping launch description."""
    lidar_port = LaunchConfiguration('lidar_port')
    motor_port = LaunchConfiguration('motor_port')
    use_rviz = LaunchConfiguration('use_rviz')
    hardware_launch = PathJoinSubstitution([
        FindPackageShare('smayaautonomous'),
        'launch',
        'robot_hardware.launch.py',
    ])
    slam_launch = PathJoinSubstitution([
        FindPackageShare('slam_toolbox'),
        'launch',
        'online_async_launch.py',
    ])
    slam_params = RewrittenYaml(
        source_file=os.path.join(
            get_package_share_directory('slam_toolbox'),
            'config',
            'mapper_params_online_async.yaml'),
        param_rewrites={
            'slam_toolbox.ros__parameters.base_frame': 'base_link',
            'slam_toolbox.ros__parameters.scan_topic': '/scan',
        },
        convert_types=True,
    )
    rviz_config = PathJoinSubstitution([
        FindPackageShare('slam_toolbox'),
        'config',
        'slam_toolbox_default.rviz',
    ])

    return LaunchDescription([
        DeclareLaunchArgument(
            'lidar_port',
            default_value=(
                '/dev/serial/by-id/'
                'usb-Silicon_Labs_CP2102_USB_to_UART_Bridge_Controller_'
                '0001-if00-port0')),
        DeclareLaunchArgument(
            'motor_port',
            default_value=(
                '/dev/serial/by-id/'
                'usb-Arduino__www.arduino.cc__Arduino_Uno_'
                '11827551267114194810-if00')),
        DeclareLaunchArgument('use_rviz', default_value='true'),
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(hardware_launch),
            launch_arguments={
                'lidar_port': lidar_port,
                'motor_port': motor_port,
            }.items(),
        ),
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(slam_launch),
            launch_arguments={
                'use_sim_time': 'false',
                'slam_params_file': slam_params,
            }.items(),
        ),
        Node(
            package='rviz2',
            executable='rviz2',
            arguments=['-d', rviz_config],
            condition=IfCondition(use_rviz),
            output='screen',
        ),
    ])
