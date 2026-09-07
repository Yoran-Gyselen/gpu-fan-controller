import signal
from unittest.mock import patch

import pytest

from gpu_fanctl.config.models import FanProfile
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


def test_main_registers_shutdown_handlers(config):
    daemon = type(
        "FakeDaemon",
        (),
        {
            "request_shutdown": lambda self: setattr(
                self,
                "shutdown_requested",
                True,
            ),
            "shutdown_requested": False,
            "run": lambda self: None,
        },
    )()

    with (
        patch("gpu_fanctl.main.setup_logging"),
        patch("gpu_fanctl.main.load_config", return_value=config),
        patch("gpu_fanctl.main.NVMLMonitor"),
        patch("gpu_fanctl.main.SerialProtocolClient"),
        patch("gpu_fanctl.main.FanDaemon", return_value=daemon),
        patch("gpu_fanctl.main.signal.signal") as signal_mock,
    ):
        main()

    registered_handlers = {call.args[0]: call.args[1] for call in signal_mock.call_args_list}

    assert signal.SIGINT in registered_handlers
    assert signal.SIGTERM in registered_handlers

    registered_handlers[signal.SIGINT](signal.SIGINT, None)

    assert daemon.shutdown_requested

    daemon.shutdown_requested = False

    registered_handlers[signal.SIGTERM](signal.SIGTERM, None)

    assert daemon.shutdown_requested


def test_main_uses_default_config_path_when_no_config_argument(config):
    with (
        patch("gpu_fanctl.main.setup_logging"),
        patch("gpu_fanctl.main.load_config", return_value=config) as load_config_mock,
        patch("gpu_fanctl.main.NVMLMonitor"),
        patch("gpu_fanctl.main.SerialProtocolClient"),
        patch("gpu_fanctl.main.FanDaemon") as daemon_mock,
        patch("gpu_fanctl.main.signal.signal"),
        patch("sys.argv", ["gpu-fanctl"]),
    ):
        main()

    load_config_mock.assert_called_once_with(None)
    daemon_mock.return_value.run.assert_called_once()


def test_main_passes_config_path_to_loader(config):
    config_path = "/tmp/test-config.yaml"

    with (
        patch("gpu_fanctl.main.setup_logging"),
        patch("gpu_fanctl.main.load_config", return_value=config) as load_config_mock,
        patch("gpu_fanctl.main.NVMLMonitor"),
        patch("gpu_fanctl.main.SerialProtocolClient"),
        patch("gpu_fanctl.main.FanDaemon") as daemon_mock,
        patch("gpu_fanctl.main.signal.signal"),
        patch(
            "sys.argv",
            ["gpu-fanctl", "--config", config_path],
        ),
    ):
        main()

    load_config_mock.assert_called_once_with(config_path)
    daemon_mock.return_value.run.assert_called_once()


def test_main_overrides_configured_profile(config):
    with (
        patch("gpu_fanctl.main.setup_logging"),
        patch("gpu_fanctl.main.load_config", return_value=config),
        patch("gpu_fanctl.main.NVMLMonitor"),
        patch("gpu_fanctl.main.SerialProtocolClient"),
        patch("gpu_fanctl.main.create_policy") as create_policy_mock,
        patch("gpu_fanctl.main.FanDaemon"),
        patch("gpu_fanctl.main.signal.signal"),
        patch(
            "sys.argv",
            ["gpu-fanctl", "--profile", "performance"],
        ),
    ):
        main()

    policy_config = create_policy_mock.call_args.args[0]

    assert policy_config.policy.profile == FanProfile.PERFORMANCE
