import pytest

from gpu_fanctl.controller import (
    ControllerFault,
    ControllerState,
)
from gpu_fanctl.controller.parser import (
    ProtocolError,
    StatusParser,
)


def test_parse_status():

    parser = StatusParser()

    status = parser.parse_status(
        "STATUS PWM_TARGET=50 PWM_OUTPUT=47 RPM=1450 STATE=RUNNING FAULT=NONE"
    )

    assert status.state is ControllerState.RUNNING
    assert status.pwm_target == 50
    assert status.pwm_output == 47
    assert status.rpm == 1450
    assert status.fault is ControllerFault.NONE


def test_parse_invalid_status():

    parser = StatusParser()

    with pytest.raises(ProtocolError):
        parser.parse_status("INVALID")
