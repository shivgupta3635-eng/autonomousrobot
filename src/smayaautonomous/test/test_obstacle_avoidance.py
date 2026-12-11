import math

import pytest
from sensor_msgs.msg import LaserScan

from smayaautonomous.obstacle_avoidance import (
    choose_velocity,
    sector_clearance,
)


@pytest.mark.parametrize(
    ('front', 'left', 'right', 'expected'),
    [
        (1.0, 0.5, 0.8, (0.2, 0.0)),
        (0.4, 1.2, 0.7, (0.0, 0.65)),
        (0.4, 0.6, 1.0, (0.0, -0.65)),
    ],
)
def test_choose_velocity(front, left, right, expected):
    assert choose_velocity(front, left, right, 0.65, 0.2, 0.65) == expected


def test_sector_clearance_ignores_invalid_ranges():
    scan = LaserScan()
    scan.angle_min = -math.pi / 6
    scan.angle_increment = math.pi / 6
    scan.range_min = 0.1
    scan.range_max = 10.0
    scan.ranges = [float('nan'), 0.05, 2.0]

    assert sector_clearance(scan, -math.pi / 2, math.pi / 2) == 2.0
