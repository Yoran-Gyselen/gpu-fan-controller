from gpu_fanctl.controller.parser import ProtocolParser
from gpu_fanctl.controller.serial_controller import SerialFanController
from gpu_fanctl.policy import FanCommand
from tests.fakes import FakeProtocolClient


def test_apply_pwm():

    client = FakeProtocolClient()
    client.responses = ["OK"]

    controller = SerialFanController(
        client=client,
        parser=ProtocolParser(),
    )

    controller.apply(FanCommand(pwm=50))

    assert client.messages == ["SET PWM 50"]


def test_get_status():

    client = FakeProtocolClient()

    client.responses = [("STATUS PWM_TARGET=50 PWM_OUTPUT=47 RPM=1450 STATE=RUNNING FAULT=NONE")]

    controller = SerialFanController(
        client=client,
        parser=ProtocolParser(),
    )

    status = controller.get_status()

    assert client.messages == ["GET STATUS"]

    assert status.rpm == 1450
    assert status.state.value == "RUNNING"


def test_heartbeat():

    client = FakeProtocolClient()
    client.responses = ["OK"]

    controller = SerialFanController(
        client=client,
        parser=ProtocolParser(),
    )

    controller.heartbeat()

    assert client.messages == ["HEARTBEAT"]


def test_clear_faults():

    client = FakeProtocolClient()
    client.responses = ["OK"]

    controller = SerialFanController(
        client=client,
        parser=ProtocolParser(),
    )

    controller.clear_faults()

    assert client.messages == ["CLEAR FAULTS"]


def test_close():

    client = FakeProtocolClient()

    controller = SerialFanController(
        client=client,
        parser=ProtocolParser(),
    )

    controller.close()

    assert client.closed is True
