#!/usr/bin/env python3
"""Localize at saved point A and send point B to the Nav2 action server."""

import math
import os
import time

from action_msgs.msg import GoalStatus
from geometry_msgs.msg import PoseStamped, PoseWithCovarianceStamped
from nav2_msgs.action import NavigateToPose
import rclpy
from rclpy.action import ActionClient
from rclpy.node import Node

from smayaautonomous.waypoint_utils import load_route


class SavedRouteNavigator(Node):
    """Initialize AMCL at A, verify localization, then navigate to B."""

    def __init__(self):
        super().__init__('saved_route_navigator')
        self.declare_parameter(
            'waypoints_file',
            '~/smayaautonomous_ws/maps/route_ab.yaml')
        route_path = os.path.expanduser(
            self.get_parameter('waypoints_file').value)
        self.route = load_route(route_path)
        self.amcl_pose = None
        self.initial_pose_stamp_ns = None
        self.goal_handle = None
        self.initial_pose_publisher = self.create_publisher(
            PoseWithCovarianceStamped, '/initialpose', 10)
        self.amcl_pose_subscription = self.create_subscription(
            PoseWithCovarianceStamped, '/amcl_pose', self._handle_amcl_pose, 10)
        self.navigate_action = ActionClient(
            self, NavigateToPose, '/navigate_to_pose')

    def _handle_amcl_pose(self, message):
        self.amcl_pose = message

    def navigate(self):
        if not self.navigate_action.wait_for_server(timeout_sec=20.0):
            raise RuntimeError(
                'Nav2 /navigate_to_pose is unavailable; start navigation.launch.py')

        self.get_logger().info(
            'Publishing saved A as the initial pose; robot must physically be at A')
        if not self._wait_for_localization():
            raise RuntimeError(
                'AMCL did not localize near A. Check the map, LiDAR, and robot position.')

        goal = NavigateToPose.Goal()
        goal.pose = self._make_pose(self.route['point_b'])
        self.get_logger().info(
            f"Navigating to B at ({self.route['point_b']['x']:.2f}, "
            f"{self.route['point_b']['y']:.2f})")
        send_future = self.navigate_action.send_goal_async(goal)
        rclpy.spin_until_future_complete(self, send_future)
        self.goal_handle = send_future.result()
        if self.goal_handle is None or not self.goal_handle.accepted:
            raise RuntimeError('Nav2 rejected the goal to B')

        result_future = self.goal_handle.get_result_async()
        rclpy.spin_until_future_complete(self, result_future)
        result = result_future.result()
        if result is None or result.status != GoalStatus.STATUS_SUCCEEDED:
            status = None if result is None else result.status
            raise RuntimeError(f'Navigation to B did not succeed (status {status})')
        self.get_logger().info('Reached point B')

    def _wait_for_localization(self):
        start_time = time.monotonic()
        last_initial_pose_time = 0.0
        point_a = self.route['point_a']

        while rclpy.ok() and time.monotonic() - start_time < 20.0:
            now = time.monotonic()
            if now - last_initial_pose_time >= 1.0:
                initial_pose = self._make_initial_pose(point_a)
                if self.initial_pose_stamp_ns is None:
                    stamp = initial_pose.header.stamp
                    self.initial_pose_stamp_ns = (
                        stamp.sec * 1_000_000_000 + stamp.nanosec)
                self.initial_pose_publisher.publish(initial_pose)
                last_initial_pose_time = now

            rclpy.spin_once(self, timeout_sec=0.1)
            if self.amcl_pose is None or self.initial_pose_stamp_ns is None:
                continue
            stamp = self.amcl_pose.header.stamp
            amcl_stamp_ns = stamp.sec * 1_000_000_000 + stamp.nanosec
            if (self.amcl_pose.header.frame_id != 'map'
                    or amcl_stamp_ns < self.initial_pose_stamp_ns):
                continue
            estimated_pose = self.amcl_pose.pose.pose.position
            distance = math.hypot(
                estimated_pose.x - point_a['x'],
                estimated_pose.y - point_a['y'])
            if distance <= 0.45:
                return True
        return False

    def _make_initial_pose(self, point):
        message = PoseWithCovarianceStamped()
        message.header.frame_id = 'map'
        message.header.stamp = self.get_clock().now().to_msg()
        message.pose.pose = self._make_pose(point).pose
        message.pose.covariance[0] = 0.25
        message.pose.covariance[7] = 0.25
        message.pose.covariance[35] = 0.07
        return message

    def _make_pose(self, point):
        pose = PoseStamped()
        pose.header.frame_id = 'map'
        pose.header.stamp = self.get_clock().now().to_msg()
        pose.pose.position.x = point['x']
        pose.pose.position.y = point['y']
        pose.pose.orientation.z = math.sin(point['yaw'] / 2.0)
        pose.pose.orientation.w = math.cos(point['yaw'] / 2.0)
        return pose

    def cancel_goal(self):
        if self.goal_handle is not None:
            cancel_future = self.goal_handle.cancel_goal_async()
            rclpy.spin_until_future_complete(
                self, cancel_future, timeout_sec=2.0)


def main(args=None):
    """Run the saved A-to-B Nav2 route."""
    rclpy.init(args=args)
    node = None
    try:
        node = SavedRouteNavigator()
        node.navigate()
    except KeyboardInterrupt:
        if node is not None:
            node.cancel_goal()
    finally:
        if node is not None:
            node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()
