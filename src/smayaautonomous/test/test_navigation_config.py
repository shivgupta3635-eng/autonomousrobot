from pathlib import Path

import pytest
import yaml


def test_mppi_model_timestep_matches_controller_period():
    config_path = (
        Path(__file__).resolve().parents[1] / 'config' / 'nav2_params.yaml')
    with config_path.open(encoding='utf-8') as config_file:
        config = yaml.safe_load(config_file)

    controller = config['controller_server']['ros__parameters']
    frequency = controller['controller_frequency']
    model_dt = controller['FollowPath']['model_dt']

    assert model_dt == pytest.approx(1.0 / frequency)
