"""Helpers for validating and creating saved map-frame route points."""

import math

import yaml


def quaternion_to_yaw(quaternion):
    """Return yaw from a finite, non-zero quaternion."""
    values = (
        float(quaternion.x),
        float(quaternion.y),
        float(quaternion.z),
        float(quaternion.w),
    )
    if not all(math.isfinite(value) for value in values):
        raise ValueError('Pose orientation must be finite')

    norm = math.sqrt(sum(value * value for value in values))
    if norm < 1e-9:
        raise ValueError('Pose orientation quaternion must be non-zero')

    x, y, z, w = (value / norm for value in values)
    return math.atan2(2.0 * (w * z + x * y), 1.0 - 2.0 * (y * y + z * z))


def create_route(point_a, point_b):
    """Create an A-to-B route, facing B along the direction of travel."""
    start_x = _finite_number(point_a['x'], 'A.x')
    start_y = _finite_number(point_a['y'], 'A.y')
    start_yaw = _finite_number(point_a['yaw'], 'A.yaw')
    goal_x = _finite_number(point_b['x'], 'B.x')
    goal_y = _finite_number(point_b['y'], 'B.y')

    delta_x = goal_x - start_x
    delta_y = goal_y - start_y
    if math.hypot(delta_x, delta_y) < 0.05:
        raise ValueError('A and B must be at least 5 cm apart')

    return {
        'frame_id': 'map',
        'point_a': {'x': start_x, 'y': start_y, 'yaw': start_yaw},
        'point_b': {
            'x': goal_x,
            'y': goal_y,
            'yaw': math.atan2(delta_y, delta_x),
        },
    }


def load_route(path):
    """Load and validate an A-to-B route from a YAML file."""
    try:
        with open(path, encoding='utf-8') as route_file:
            data = yaml.safe_load(route_file)
    except yaml.YAMLError as error:
        raise ValueError(f'Invalid waypoint YAML in {path}: {error}') from error

    if not isinstance(data, dict) or data.get('frame_id') != 'map':
        raise ValueError(f'{path} must contain frame_id: map')

    point_a = _read_point(data.get('point_a'), 'point_a')
    point_b = _read_point(data.get('point_b'), 'point_b')
    if math.hypot(point_b['x'] - point_a['x'],
                  point_b['y'] - point_a['y']) < 0.05:
        raise ValueError('Saved A and B points must be at least 5 cm apart')

    return {'frame_id': 'map', 'point_a': point_a, 'point_b': point_b}


def _read_point(point, name):
    if not isinstance(point, dict):
        raise ValueError(f'{name} must contain x, y, and yaw')
    return {
        'x': _finite_number(point.get('x'), f'{name}.x'),
        'y': _finite_number(point.get('y'), f'{name}.y'),
        'yaw': _finite_number(point.get('yaw'), f'{name}.yaw'),
    }


def _finite_number(value, name):
    try:
        number = float(value)
    except (TypeError, ValueError) as error:
        raise ValueError(f'{name} must be a finite number') from error
    if not math.isfinite(number):
        raise ValueError(f'{name} must be a finite number')
    return number
