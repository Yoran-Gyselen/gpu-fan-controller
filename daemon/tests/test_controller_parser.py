import pytest

from gpu_fanctl.controller import (
    ControllerFault,
    ControllerState,
)
from gpu_fanctl.controller.parser import (
    ProtocolError,
    ProtocolParser,
)


def test_parse_ok():
    parser = ProtocolParser()

    assert parser.parse_ok("OK") is None


def test_parse_invalid_ok():
    parser = ProtocolParser()

    with pytest.raises(ProtocolError):
        parser.parse_ok("ERROR")


def test_parse_pong():
    parser = ProtocolParser()

    assert parser.parse_pong("PONG") is None


def test_parse_pwm():
    parser = ProtocolParser()

    assert parser.parse_pwm("PWM VALUE=50.0") == 50.0


def test_parse_rpm():
    parser = ProtocolParser()

    assert parser.parse_rpm("RPM VALUE=1450") == 1450


def test_parse_status():

    parser = ProtocolParser()

    status = parser.parse_status(
        "STATUS PWM_TARGET=50 PWM_OUTPUT=47 RPM=1450 STATE=RUNNING FAULT=NONE"
    )

    assert status.state is ControllerState.RUNNING
    assert status.pwm_target == 50
    assert status.pwm_output == 47
    assert status.rpm == 1450
    assert status.fault is ControllerFault.NONE


def test_parse_invalid_status():

    parser = ProtocolParser()

    with pytest.raises(ProtocolError):
        parser.parse_status("INVALID")


def test_parse_version():
    parser = ProtocolParser()

    result = parser.parse_version("VERSION 1.0.0")

    assert result.version == "1.0.0"


def test_parse_invalid_version():
    parser = ProtocolParser()

    with pytest.raises(ProtocolError):
        parser.parse_version("VERSION")


def test_parse_info():
    parser = ProtocolParser()

    result = parser.parse_info("INFO DEVICE=FAN_CONTROLLER MCU=RP2040 FIRMWARE=1.0.0 PROTOCOL=1")

    assert result.device == "FAN_CONTROLLER"
    assert result.mcu == "RP2040"
    assert result.firmware == "1.0.0"
    assert result.protocol == 1


def test_parse_commands():
    parser = ProtocolParser()

    result = parser.parse_commands("COMMANDS PING;HEARTBEAT;HELP;GET STATUS")

    assert result.commands == (
        "PING",
        "HEARTBEAT",
        "HELP",
        "GET STATUS",
    )
