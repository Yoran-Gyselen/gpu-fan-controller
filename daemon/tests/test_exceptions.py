from gpu_fanctl.exceptions import (
    ControllerCommunicationError,
    GPUMonitorError,
    ProtocolError,
)


def test_gpu_monitor_error_is_exception() -> None:
    assert issubclass(GPUMonitorError, Exception)


def test_controller_communication_error_is_exception() -> None:
    assert issubclass(ControllerCommunicationError, Exception)


def test_protocol_error_is_exception() -> None:
    assert issubclass(ProtocolError, Exception)
