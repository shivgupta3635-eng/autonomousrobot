"""Localize on a saved map and start Nav2 for LiDAR-based goal navigation."""

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    """Create the map-based Nav2 navigation launch description."""
    lidar_port = LaunchConfiguration('lidar_port')
    motor_port = LaunchConfiguration('motor_port')
    map_file = LaunchConfiguration('map')
    use_rviz = LaunchConfiguration('use_rviz')

    hardware_launch = PathJoinSubstitution([
        FindPackageShare('smayaautonomous'),
        'launch',
        'robot_hardware.launch.py',
    ])
    nav2_launch = PathJoinSubstitution([
        FindPackageShare('nav2_bringup'),
        'launch',
        'bringup_launch.py',
    ])
    nav2_params = PathJoinSubstitution([
        FindPackageShare('smayaautonomous'),
        'config',
        'nav2_params.yaml',
    ])
    rviz_config = PathJoinSubstitution([
        FindPackageShare('nav2_bringup'),
        'rviz',
        'nav2_default_view.rviz',
    ])

    return LaunchDescription([
        DeclareLaunchArgument(
            'map',
            description='Absolute path to the saved occupancy-grid map YAML'),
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
            PythonLaunchDescriptionSource(nav2_launch),
            launch_arguments={
                'map': map_file,
                'params_file': nav2_params,
                'slam': 'False',
                'use_sim_time': 'False',
                'use_composition': 'False',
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
