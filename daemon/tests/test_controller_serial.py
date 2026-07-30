from gpu_fanctl.controller.serial_protocol import SerialProtocolClient


def test_serial_protocol_client_exists():
    assert SerialProtocolClient is not None
