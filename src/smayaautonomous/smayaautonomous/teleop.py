#!/usr/bin/env python3
"""Publish keyboard teleoperation commands on /cmd_vel."""

import curses
import time

from geometry_msgs.msg import Twist
import rclpy
from rclpy.node import Node

MAX_LINEAR_SPEED = 0.35
TURN_SPEED = 0.20
KEY_TIMEOUT = 1.0
PUBLISH_PERIOD = 0.05


class TeleopNode(Node):
    """Publish Twist messages from keyboard input."""

    def __init__(self):
        super().__init__('teleop')
        self.publisher = self.create_publisher(Twist, 'cmd_vel', 10)

    def publish(self, linear, angular):
        """Publish a linear and angular velocity command."""
        message = Twist()
        message.linear.x = float(linear)
        message.angular.z = float(angular)
        self.publisher.publish(message)


def _run_keyboard(stdscr, node):
    curses.curs_set(0)
    stdscr.nodelay(True)
    stdscr.keypad(True)

    linear_speed = 0.0
    angular_speed = 0.0
    last_key_time = time.monotonic()

    while rclpy.ok():
        key = stdscr.getch()
        now = time.monotonic()

        if key != -1:
            last_key_time = now
            if key in (ord('q'), ord('Q')):
                break
            if key in (ord('w'), ord('W'), curses.KEY_UP):
                linear_speed, angular_speed = MAX_LINEAR_SPEED, 0.0
            elif key in (ord('s'), ord('S'), curses.KEY_DOWN):
                linear_speed, angular_speed = -MAX_LINEAR_SPEED, 0.0
            elif key in (ord('a'), ord('A'), curses.KEY_LEFT):
                linear_speed, angular_speed = 0.0, TURN_SPEED
            elif key in (ord('d'), ord('D'), curses.KEY_RIGHT):
                linear_speed, angular_speed = 0.0, -TURN_SPEED
            else:
                linear_speed, angular_speed = 0.0, 0.0

        if now - last_key_time > KEY_TIMEOUT:
            linear_speed, angular_speed = 0.0, 0.0

        node.publish(linear_speed, angular_speed)
        stdscr.erase()
        stdscr.addstr(
            0, 0,
            'W/Up: Forward | S/Down: Reverse | A/Left, D/Right: Pivot | '
            'Space: Stop | Q: Quit')
        stdscr.addstr(
            2, 0,
            f'Linear: {linear_speed:.2f} m/s | '
            f'Angular: {angular_speed:.2f} rad/s')
        stdscr.refresh()
        time.sleep(PUBLISH_PERIOD)


def main(args=None):
    """Run the keyboard teleoperation node."""
    rclpy.init(args=args)
    node = TeleopNode()
    try:
        curses.wrapper(_run_keyboard, node)
    except KeyboardInterrupt:
        pass
    finally:
        node.publish(0.0, 0.0)
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
