"""Start the LiDAR, motor serial driver, static sensor transform, and RF2O."""

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    """Create the robot hardware and scan-odometry launch description."""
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
            package='tf2_ros',
            executable='static_transform_publisher',
            name='base_to_laser',
            arguments=[
                '--x', '0.0', '--y', '0.0', '--z', '0.0',
                '--roll', '0.0', '--pitch', '0.0', '--yaw', '0.0',
                '--frame-id', 'base_link', '--child-frame-id', 'laser',
            ],
            output='screen',
        ),
        Node(
            package='rf2o_laser_odometry',
            executable='rf2o_laser_odometry_node',
            name='rf2o_laser_odometry',
            output='screen',
            parameters=[{
                'laser_scan_topic': '/scan',
                'odom_topic': '/odom_rf2o',
                'publish_tf': True,
                'base_frame_id': 'base_link',
                'odom_frame_id': 'odom',
                'init_pose_from_topic': '',
                'freq': 15.0,
            }],
        ),
        Node(
            package='smayaautonomous',
            executable='motor_driver',
            name='motor_driver',
            output='screen',
            parameters=[{'port': motor_port}],
        ),
    ])
