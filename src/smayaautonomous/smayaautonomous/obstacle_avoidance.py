#!/usr/bin/env python3
"""Drive forward and turn away from obstacles detected by a 2D LiDAR."""

import math
import time

from geometry_msgs.msg import Twist
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import LaserScan


def sector_clearance(scan, lower_angle, upper_angle):
    """Return the nearest valid range within an angular sector."""
    distances = []
    for index, distance in enumerate(scan.ranges):
        angle = scan.angle_min + index * scan.angle_increment
        angle = math.atan2(math.sin(angle), math.cos(angle))
        if lower_angle <= angle <= upper_angle:
            if (math.isfinite(distance) and scan.range_min <= distance
                    <= scan.range_max):
                distances.append(distance)
    return min(distances, default=scan.range_max)


def choose_velocity(
        front_clearance,
        left_clearance,
        right_clearance,
        stop_distance,
        forward_speed,
        turn_speed):
    """Drive forward when clear; otherwise turn toward the clearer side."""
    if front_clearance > stop_distance:
        return forward_speed, 0.0
    if left_clearance >= right_clearance:
        return 0.0, turn_speed
    return 0.0, -turn_speed


class LidarObstacleAvoidance(Node):
    """Publish autonomous velocity commands from LaserScan measurements."""

    def __init__(self):
        super().__init__('lidar_obstacle_avoidance')
        self.declare_parameter('scan_topic', '/scan')
        self.declare_parameter('stop_distance', 0.65)
        self.declare_parameter('forward_speed', 0.20)
        self.declare_parameter('turn_speed', 0.65)
        self.declare_parameter('front_sector_degrees', 25.0)
        self.declare_parameter('scan_timeout', 0.5)

        self.scan_topic = self.get_parameter('scan_topic').value
        self.stop_distance = self.get_parameter('stop_distance').value
        self.forward_speed = self.get_parameter('forward_speed').value
        self.turn_speed = self.get_parameter('turn_speed').value
        self.front_sector = math.radians(
            self.get_parameter('front_sector_degrees').value)
        self.scan_timeout = self.get_parameter('scan_timeout').value

        self.scan = None
        self.last_scan_time = None
        self.publisher = self.create_publisher(Twist, 'cmd_vel', 10)
        self.subscription = self.create_subscription(
            LaserScan, self.scan_topic, self._handle_scan, 10)
        self.timer = self.create_timer(0.1, self._publish_command)
        self.get_logger().info(
            f'LiDAR avoidance listening on {self.scan_topic}; '
            f'stopping within {self.stop_distance:.2f} m')

    def _handle_scan(self, message):
        self.scan = message
        self.last_scan_time = time.monotonic()

    def _publish_command(self):
        if (self.scan is None or self.last_scan_time is None
                or time.monotonic() - self.last_scan_time > self.scan_timeout):
            self._publish_velocity(0.0, 0.0)
            return

        left_sector_start = math.radians(30.0)
        left_sector_end = math.radians(120.0)
        right_sector_start = math.radians(-120.0)
        right_sector_end = math.radians(-30.0)
        front_clearance = sector_clearance(
            self.scan, -self.front_sector, self.front_sector)
        left_clearance = sector_clearance(
            self.scan, left_sector_start, left_sector_end)
        right_clearance = sector_clearance(
            self.scan, right_sector_start, right_sector_end)

        linear, angular = choose_velocity(
            front_clearance,
            left_clearance,
            right_clearance,
            self.stop_distance,
            self.forward_speed,
            self.turn_speed)
        self._publish_velocity(linear, angular)

    def _publish_velocity(self, linear, angular):
        command = Twist()
        command.linear.x = float(linear)
        command.angular.z = float(angular)
        self.publisher.publish(command)


def main(args=None):
    """Run the LiDAR obstacle-avoidance node."""
    rclpy.init(args=args)
    node = LidarObstacleAvoidance()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node._publish_velocity(0.0, 0.0)
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()
