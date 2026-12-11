import pytest

from smayaautonomous.motor_driver import twist_to_motor_percent


@pytest.mark.parametrize(
    ('linear', 'angular', 'expected'),
    [
        (0.35, 0.0, (-35.0, -35.0)),
        (-0.35, 0.0, (35.0, 35.0)),
        (0.0, 0.20, (-20.0, 20.0)),
        (0.0, -0.20, (20.0, -20.0)),
    ],
)
def test_twist_to_motor_percent(linear, angular, expected):
    assert twist_to_motor_percent(linear, angular, 100.0, 100.0) == expected
