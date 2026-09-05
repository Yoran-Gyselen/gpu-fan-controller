from unittest.mock import patch

import pytest

from gpu_fanctl.exceptions import ControllerCommunicationError
from gpu_fanctl.main import main


def test_main_closes_gpu_monitor_when_controller_initialization_fails(config):
    monitor = type(
        "FakeMonitor",
        (),
        {
            "closed": False,
            "close": lambda self: setattr(self, "closed", True),
        },
    )()

    with (
        patch("gpu_fanctl.main.setup_logging"),
        patch("gpu_fanctl.main.load_config", return_value=config),
        patch("gpu_fanctl.main.NVMLMonitor", return_value=monitor),
        patch(
            "gpu_fanctl.main.SerialProtocolClient",
            side_effect=ControllerCommunicationError("Disconnected"),
        ),
    ):
        with pytest.raises(ControllerCommunicationError):
            main()

    assert monitor.closed


def test_main_closes_protocol_when_daemon_initialization_fails(config):
    monitor = type(
        "FakeMonitor",
        (),
        {
            "closed": False,
            "close": lambda self: setattr(self, "closed", True),
        },
    )()

    protocol = type(
        "FakeProtocol",
        (),
        {
            "closed": False,
            "close": lambda self: setattr(self, "closed", True),
        },
    )()

    with (
        patch("gpu_fanctl.main.setup_logging"),
        patch("gpu_fanctl.main.load_config", return_value=config),
        patch("gpu_fanctl.main.NVMLMonitor", return_value=monitor),
        patch("gpu_fanctl.main.SerialProtocolClient", return_value=protocol),
        patch(
            "gpu_fanctl.main.FanDaemon",
            side_effect=RuntimeError("Failed to create daemon"),
        ),
    ):
        with pytest.raises(RuntimeError, match="Failed to create daemon"):
            main()

    assert protocol.closed
    assert monitor.closed


def test_main_continues_cleanup_when_protocol_close_fails(config):
    monitor = type(
        "FakeMonitor",
        (),
        {
            "closed": False,
            "close": lambda self: setattr(self, "closed", True),
        },
    )()

    protocol = type(
        "FakeProtocol",
        (),
        {
            "closed": False,
            "close": lambda self: (_ for _ in ()).throw(RuntimeError("Close failed")),
        },
    )()

    with (
        patch("gpu_fanctl.main.setup_logging"),
        patch("gpu_fanctl.main.load_config", return_value=config),
        patch("gpu_fanctl.main.NVMLMonitor", return_value=monitor),
        patch("gpu_fanctl.main.SerialProtocolClient", return_value=protocol),
        patch(
            "gpu_fanctl.main.FanDaemon",
            side_effect=RuntimeError("Failed to create daemon"),
        ),
    ):
        with pytest.raises(RuntimeError, match="Failed to create daemon"):
            main()

    assert monitor.closed
