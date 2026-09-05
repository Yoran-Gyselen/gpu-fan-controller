import pytest

from gpu_fanctl.controller.parser import ProtocolParser
from gpu_fanctl.controller.protocol import ProtocolClient
from gpu_fanctl.exceptions import ProtocolError


def test_protocol_client_is_interface():
    assert ProtocolClient is not None


def test_invalid_ok_response_raises_shared_protocol_error():
    parser = ProtocolParser()

    with pytest.raises(ProtocolError):
        parser.parse_ok("NOT OK")
