#!/usr/bin/env python3
"""Record map points A and B from RViz for repeatable navigation."""

import os
from pathlib import Path

from geometry_msgs.msg import PointStamped, PoseWithCovarianceStamped
import rclpy
from rclpy.node import Node

from smayaautonomous.waypoint_utils import create_route, quaternion_to_yaw
import yaml


class RouteRecorder(Node):
    """Save A from RViz's initial pose and B from its Publish Point tool."""

    def __init__(self):
        super().__init__('route_recorder')
        self.declare_parameter(
            'output_file',
            '~/smayaautonomous_ws/maps/route_ab.yaml')
        self.output_path = Path(os.path.expanduser(
            self.get_parameter('output_file').value))
        self.point_a = None
        self.route_saved = False
        self.initial_pose_subscription = self.create_subscription(
            PoseWithCovarianceStamped,
            '/initialpose',
            self._handle_initial_pose,
            10)
        self.clicked_point_subscription = self.create_subscription(
            PointStamped,
            '/clicked_point',
            self._handle_clicked_point,
            10)
        self.get_logger().info(
            'Set A with RViz 2D Pose Estimate, then click B with Publish Point')

    def _handle_initial_pose(self, message):
        if self.route_saved:
            return
        if message.header.frame_id != 'map':
            self.get_logger().warning(
                'A pose must be published in the map frame')
            return
        try:
            yaw = quaternion_to_yaw(message.pose.pose.orientation)
        except ValueError as error:
            self.get_logger().warning(str(error))
            return

        self.point_a = {
            'x': message.pose.pose.position.x,
            'y': message.pose.pose.position.y,
            'yaw': yaw,
        }
        self.get_logger().info(
            f"Recorded A at ({self.point_a['x']:.2f}, "
            f"{self.point_a['y']:.2f}) in map")

    def _handle_clicked_point(self, message):
        if self.route_saved:
            return
        if self.point_a is None:
            self.get_logger().warning(
                'Set point A with 2D Pose Estimate before marking B')
            return
        if message.header.frame_id != 'map':
            self.get_logger().warning(
                'B must be published in the map frame')
            return

        try:
            route = create_route(self.point_a, {
                'x': message.point.x,
                'y': message.point.y,
            })
        except ValueError as error:
            self.get_logger().warning(str(error))
            return

        self.output_path.parent.mkdir(parents=True, exist_ok=True)
        temporary_path = self.output_path.with_suffix(
            self.output_path.suffix + '.tmp')
        with open(temporary_path, 'w', encoding='utf-8') as route_file:
            yaml.safe_dump(route, route_file, sort_keys=False)
        os.replace(temporary_path, self.output_path)
        self.route_saved = True
        self.get_logger().info(
            f"Saved A ({route['point_a']['x']:.2f}, "
            f"{route['point_a']['y']:.2f}) and B "
            f"({route['point_b']['x']:.2f}, "
            f"{route['point_b']['y']:.2f}) to {self.output_path}")


def main(args=None):
    """Record an A-to-B route from RViz."""
    rclpy.init(args=args)
    node = RouteRecorder()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()
