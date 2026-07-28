from gpu_fanctl.controller import (
    ControllerFault,
    ControllerState,
    ControllerStatus,
)


def test_controller_status_creation():
    status = ControllerStatus(
        state=ControllerState.RUNNING,
        pwm_target=50,
        pwm_output=50,
        rpm=1400,
        fault=ControllerFault.NONE,
    )

    assert status.state is ControllerState.RUNNING
    assert status.rpm == 1400
    assert status.fault is ControllerFault.NONE
