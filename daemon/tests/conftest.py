from datetime import datetime
from pathlib import Path

import pytest

from gpu_fanctl.config import load_config
from gpu_fanctl.gpu import GPUState
from gpu_fanctl.policy import CurvePoint, FanCurve


@pytest.fixture
def config():
    path = Path(__file__).parent / "data" / "test_config.yaml"

    return load_config(path)


@pytest.fixture
def fan_curve():
    return FanCurve(
        (
            CurvePoint(30, 20),
            CurvePoint(40, 30),
            CurvePoint(50, 45),
            CurvePoint(60, 70),
            CurvePoint(75, 100),
        )
    )


@pytest.fixture
def gpu_state():
    return GPUState(
        temperature=55,
        utilization=75,
        power=140.0,
        memory_used=8_000_000_000,
        timestamp=datetime.now(),
    )
