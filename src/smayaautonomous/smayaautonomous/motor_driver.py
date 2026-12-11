#!/usr/bin/env python3
"""Bridge ROS 2 /cmd_vel messages to an Arduino motor controller."""

import math
import time

from geometry_msgs.msg import Twist
import rclpy
from rclpy.node import Node
import serial


def twist_to_motor_percent(linear_x, angular_z, linear_gain, angular_gain):
    """Convert Twist velocities to motor percentages for the existing polarity."""
    linear_pct = -linear_x * linear_gain
    angular_pct = angular_z * angular_gain
    return linear_pct - angular_pct, linear_pct + angular_pct


class ArduinoMotorDriver:
    """Send left and right PWM commands to the USB motor bridge."""

    def __init__(self, port='/dev/ttyACM0', baud=115200, timeout=0.1):
        self.port = port
        self.baud = baud
        self._closed = False
        self.ser = serial.Serial(self.port, self.baud, timeout=timeout)
        time.sleep(2.0)
        self.ser.reset_input_buffer()
        self.stop()

    @staticmethod
    def _clamp_pct(pct):
        return max(-100.0, min(100.0, float(pct)))

    @staticmethod
    def _pct_to_pwm(pct):
        return int(round((pct / 100.0) * 255))

    def set_speed(self, left_pct, right_pct):
        """Write motor percentages to the serial connection."""
        if self._closed or not self.ser or not self.ser.is_open:
            return 0, 0

        left_pct = self._clamp_pct(left_pct)
        right_pct = self._clamp_pct(right_pct)
        left_pwm = max(-255, min(255, self._pct_to_pwm(left_pct)))
        right_pwm = max(-255, min(255, self._pct_to_pwm(right_pct)))

        self.ser.write(f'{left_pwm},{right_pwm}\n'.encode('ascii'))
        self.ser.flush()
        return left_pwm, right_pwm

    def stop(self):
        """Stop both motors."""
        return self.set_speed(0, 0)

    def close(self):
        """Stop the motors and close the serial connection."""
        if self._closed:
            return
        self._closed = True
        try:
            if self.ser and self.ser.is_open:
                try:
                    self.ser.write(b'0,0\n')
                    self.ser.flush()
                except serial.SerialException:
                    pass
                self.ser.close()
        finally:
            self.ser = None


class MotorDriverNode(Node):
    """Convert /cmd_vel messages into serial motor commands."""

    def __init__(self):
        super().__init__('motor_driver')
        self.declare_parameter('port', '/dev/ttyACM0')
        self.declare_parameter('baud', 115200)
        self.declare_parameter('linear_gain_pct_per_mps', 100.0)
        self.declare_parameter('angular_gain_pct_per_rad_s', 100.0)
        self.declare_parameter('command_timeout', 1.0)

        port = self.get_parameter('port').value
        baud = self.get_parameter('baud').value
        self.linear_gain = self.get_parameter('linear_gain_pct_per_mps').value
        self.angular_gain = self.get_parameter('angular_gain_pct_per_rad_s').value
        self.command_timeout = self.get_parameter('command_timeout').value

        self.driver = ArduinoMotorDriver(port=port, baud=baud)
        self.last_command_time = time.monotonic()
        self.last_command_log_time = 0.0
        self.current_speeds = (0, 0)
        self.subscription = self.create_subscription(
            Twist, 'cmd_vel', self._handle_command, 10)
        self.watchdog = self.create_timer(0.1, self._check_timeout)

    def _handle_command(self, message):
        if not math.isfinite(message.linear.x) or not math.isfinite(
                message.angular.z):
            self.get_logger().warning('Ignoring non-finite /cmd_vel command')
            self._stop_motors()
            return

        left_pct, right_pct = twist_to_motor_percent(
            message.linear.x,
            message.angular.z,
            self.linear_gain,
            self.angular_gain)
        now = time.monotonic()
        self.current_speeds = self.driver.set_speed(left_pct, right_pct)
        if now - self.last_command_log_time >= 2.0:
            self.get_logger().info(
                f'vx={message.linear.x:.2f} wz={message.angular.z:.2f} -> '
                f'pct=({left_pct:.1f}, {right_pct:.1f}) '
                f'pwm={self.current_speeds}')
            self.last_command_log_time = now
        self.last_command_time = now

    def _check_timeout(self):
        if (time.monotonic() - self.last_command_time > self.command_timeout
                and self.current_speeds != (0, 0)):
            self.get_logger().warning(
                'No /cmd_vel received before timeout; stopping motors')
            self._stop_motors()

    def _stop_motors(self):
        self.current_speeds = self.driver.stop()

    def destroy_node(self):
        self.driver.close()
        super().destroy_node()


def main(args=None):
    """Run the ROS 2 Arduino motor-driver node."""
    rclpy.init(args=args)
    node = None
    try:
        node = MotorDriverNode()
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        if node is not None:
            node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()
