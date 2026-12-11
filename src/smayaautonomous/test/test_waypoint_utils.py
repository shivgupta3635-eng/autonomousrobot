import math

import pytest

from smayaautonomous.waypoint_utils import create_route, load_route


def test_create_route_faces_b_toward_direction_of_travel():
    route = create_route(
        {'x': 1.0, 'y': 2.0, 'yaw': 0.5},
        {'x': 1.0, 'y': 4.0})

    assert route['point_a']['yaw'] == 0.5
    assert route['point_b']['yaw'] == pytest.approx(math.pi / 2.0)


def test_create_route_rejects_identical_points():
    with pytest.raises(ValueError, match='at least 5 cm apart'):
        create_route(
            {'x': 1.0, 'y': 2.0, 'yaw': 0.0},
            {'x': 1.0, 'y': 2.0})


def test_load_route_requires_map_frame(tmp_path):
    route_file = tmp_path / 'route.yaml'
    route_file.write_text(
        'frame_id: odom\n'
        'point_a: {x: 0.0, y: 0.0, yaw: 0.0}\n'
        'point_b: {x: 1.0, y: 0.0, yaw: 0.0}\n',
        encoding='utf-8')

    with pytest.raises(ValueError, match='frame_id: map'):
        load_route(route_file)
