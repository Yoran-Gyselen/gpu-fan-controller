from pathlib import Path

import pytest

from gpu_fanctl.config import load_config


@pytest.fixture
def config():
    path = Path(__file__).parent / "data" / "test_config.yaml"

    return load_config(path)
