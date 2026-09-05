import logging
from unittest.mock import patch

from gpu_fanctl.daemon import FanDaemon
from gpu_fanctl.exceptions import ControllerCommunicationError, GPUMonitorError


def test_daemon_update(
    config,
    fake_monitor,
    fake_policy,
    fake_controller,
    caplog,
):
    caplog.set_level(logging.INFO)

    daemon = FanDaemon(
        config=config, gpu_monitor=fake_monitor, policy=fake_policy, controller=fake_controller
    )

    daemon.update()

    assert fake_monitor.read_called
    assert fake_policy.last_gpu is not None
    assert fake_policy.last_gpu.temperature == 55
    assert "Target PWM=50%" in caplog.text
    assert fake_controller.commands[0].pwm == 50
    assert fake_controller.heartbeats == 1


def test_daemon_update_uses_failsafe_on_gpu_failure(
    config,
    fake_monitor,
    fake_policy,
    fake_controller,
    monkeypatch,
):
    def fail_read():
        raise GPUMonitorError("GPU unavailable")

    monkeypatch.setattr(fake_monitor, "read", fail_read)

    daemon = FanDaemon(
        config=config,
        gpu_monitor=fake_monitor,
        policy=fake_policy,
        controller=fake_controller,
    )

    daemon.update()

    assert len(fake_controller.commands) == 1
    assert fake_controller.commands[0].pwm == 100
    assert fake_controller.heartbeats == 0


def test_daemon_update_survives_gpu_failure(
    config,
    fake_monitor,
    fake_policy,
    fake_controller,
    monkeypatch,
):
    def fail_read():
        raise GPUMonitorError("GPU unavailable")

    monkeypatch.setattr(fake_monitor, "read", fail_read)

    daemon = FanDaemon(
        config=config,
        gpu_monitor=fake_monitor,
        policy=fake_policy,
        controller=fake_controller,
    )

    daemon.update()


def test_daemon_update_survives_gpu_and_controller_failure(
    config,
    fake_monitor,
    fake_policy,
    fake_controller,
    monkeypatch,
):
    def fail_read():
        raise GPUMonitorError("GPU unavailable")

    def fail_apply(command):
        raise ControllerCommunicationError("Controller unavailable")

    monkeypatch.setattr(fake_monitor, "read", fail_read)
    monkeypatch.setattr(fake_controller, "apply", fail_apply)

    daemon = FanDaemon(
        config=config,
        gpu_monitor=fake_monitor,
        policy=fake_policy,
        controller=fake_controller,
    )

    daemon.update()


def test_controller_failure_enters_recovery(
    config,
    fake_monitor,
    fake_policy,
    fake_controller,
):
    fake_controller.communication_error = True

    daemon = FanDaemon(
        config=config,
        gpu_monitor=fake_monitor,
        policy=fake_policy,
        controller=fake_controller,
    )

    with patch("gpu_fanctl.daemon.time.monotonic", return_value=100.0):
        daemon.update()

    assert daemon.recovering


def test_recovery_reconnects_after_delay(
    config,
    fake_monitor,
    fake_policy,
    fake_controller,
):
    fake_controller.communication_error = True

    daemon = FanDaemon(
        config=config,
        gpu_monitor=fake_monitor,
        policy=fake_policy,
        controller=fake_controller,
    )

    with patch("gpu_fanctl.daemon.time.monotonic", return_value=100.0):
        daemon.update()

    assert daemon.recovering

    with patch("gpu_fanctl.daemon.time.monotonic", return_value=100.5):
        daemon._run_recovery_cycle()

    assert fake_controller.reconnect_called is False

    with patch("gpu_fanctl.daemon.time.monotonic", return_value=101.0):
        daemon._run_recovery_cycle()

    assert fake_controller.reconnect_called
    assert not daemon.recovering


def test_recovery_uses_exponential_backoff(
    config,
    fake_monitor,
    fake_policy,
    fake_controller,
):
    fake_controller.communication_error = True
    fake_controller.reconnect_error = True

    daemon = FanDaemon(
        config=config,
        gpu_monitor=fake_monitor,
        policy=fake_policy,
        controller=fake_controller,
    )

    current_time = 100.0

    with patch(
        "gpu_fanctl.daemon.time.monotonic",
        side_effect=lambda: current_time,
    ):
        daemon.update()

        # First attempt: +1 second.
        current_time = 101.0
        daemon._run_recovery_cycle()

        # Second attempt: +2 seconds.
        current_time = 103.0
        daemon._run_recovery_cycle()

        # Third attempt: +5 seconds.
        current_time = 108.0
        daemon._run_recovery_cycle()

        # Fourth attempt: +10 seconds.
        current_time = 118.0
        daemon._run_recovery_cycle()

        # Fifth attempt: +30 seconds.
        current_time = 148.0
        daemon._run_recovery_cycle()

        # Subsequent attempts remain +30 seconds.
        current_time = 178.0
        daemon._run_recovery_cycle()

    assert daemon.recovering


def test_successful_recovery_resets_backoff(
    config,
    fake_monitor,
    fake_policy,
    fake_controller,
):
    fake_controller.communication_error = True

    daemon = FanDaemon(
        config=config,
        gpu_monitor=fake_monitor,
        policy=fake_policy,
        controller=fake_controller,
    )

    with patch("gpu_fanctl.daemon.time.monotonic", return_value=100.0):
        daemon.update()

    fake_controller.communication_error = False

    with patch("gpu_fanctl.daemon.time.monotonic", return_value=101.0):
        daemon._run_recovery_cycle()

    assert not daemon.recovering
    assert daemon._recovery_attempt == 0
    assert daemon._next_reconnect is None


def test_status_failure_enters_recovery(
    config,
    fake_monitor,
    fake_policy,
    fake_controller,
):
    fake_controller.status_communication_error = True

    daemon = FanDaemon(
        config=config,
        gpu_monitor=fake_monitor,
        policy=fake_policy,
        controller=fake_controller,
    )

    with patch("gpu_fanctl.daemon.time.monotonic", return_value=100.0):
        daemon.update()

    assert daemon.recovering
