"""Start the RPLIDAR A1, motor driver, and LiDAR obstacle-avoidance nodes."""

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    """Create the robot's LiDAR-only obstacle-avoidance launch description."""
    lidar_port = LaunchConfiguration('lidar_port')
    motor_port = LaunchConfiguration('motor_port')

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
        Node(
            package='rplidar_ros',
            executable='rplidar_composition',
            name='rplidar',
            output='screen',
            parameters=[{
                'serial_port': lidar_port,
                'serial_baudrate': 115200,
                'frame_id': 'laser',
                'inverted': False,
                'angle_compensate': True,
            }],
        ),
        Node(
            package='smayaautonomous',
            executable='motor_driver',
            output='screen',
            parameters=[{'port': motor_port}],
        ),
        Node(
            package='smayaautonomous',
            executable='obstacle_avoidance',
            output='screen',
        ),
    ])
