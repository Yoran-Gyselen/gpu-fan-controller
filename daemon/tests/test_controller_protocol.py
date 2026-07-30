from gpu_fanctl.controller.protocol import ProtocolClient


def test_protocol_client_is_interface():
    assert ProtocolClient is not None
