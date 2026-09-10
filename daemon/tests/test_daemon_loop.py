import logging
from unittest.mock import patch

from gpu_fanctl.daemon import FanDaemon
from gpu_fanctl.exceptions import ControllerCommunicationError, GPUMonitorError
from gpu_fanctl.policy.models import FanCommand


def test_daemon_update(
    config,
    fake_monitor,
    fake_policy,
    fake_controller,
    caplog,
):
    caplog.set_level(logging.DEBUG)

    daemon = FanDaemon(
        config=config, gpu_monitor=fake_monitor, policy=fake_policy, controller=fake_controller
    )

    daemon.update()

    assert fake_monitor.read_called
    assert fake_policy.last_gpu is not None
    assert fake_policy.last_gpu.temperature == 55
    assert "GPU temp=" in caplog.text
    assert "PWM target=" in caplog.text
    assert "PWM output=" in caplog.text
    assert "RPM=" in caplog.text
    assert "state=" in caplog.text
    assert "fault=" in caplog.text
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


def test_recovery_is_not_started_twice(
    config,
    fake_monitor,
    fake_policy,
    fake_controller,
):
    daemon = FanDaemon(
        config=config,
        gpu_monitor=fake_monitor,
        policy=fake_policy,
        controller=fake_controller,
    )

    with patch("gpu_fanctl.daemon.time.monotonic", return_value=100.0):
        daemon._enter_recovery()

    first_deadline = daemon._next_reconnect
    first_attempt = daemon._recovery_attempt

    with patch("gpu_fanctl.daemon.time.monotonic", return_value=105.0):
        daemon._enter_recovery()

    assert daemon._next_reconnect == first_deadline
    assert daemon._recovery_attempt == first_attempt


def test_recovery_backoff_stays_at_30_seconds(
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

        # Advance through the initial retries.
        for delay in (1.0, 2.0, 5.0, 10.0, 30.0):
            current_time += delay
            daemon._run_recovery_cycle()

        # Further retries should remain 30 seconds apart.
        current_time += 30.0
        daemon._run_recovery_cycle()

        current_time += 30.0
        daemon._run_recovery_cycle()

    assert daemon.recovering
    assert daemon._recovery_attempt == 7


def test_successful_recovery_resets_backoff(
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

        current_time = 101.0
        daemon._run_recovery_cycle()

        current_time = 103.0
        daemon._run_recovery_cycle()

        current_time = 108.0
        daemon._run_recovery_cycle()

        assert daemon._recovery_attempt == 3

        fake_controller.reconnect_error = False

        current_time = 118.0
        daemon._run_recovery_cycle()

    assert not daemon.recovering
    assert daemon._recovery_attempt == 0
    assert daemon._next_reconnect is None


def test_new_failure_restarts_backoff(
    config,
    fake_monitor,
    fake_policy,
    fake_controller,
):
    daemon = FanDaemon(
        config=config,
        gpu_monitor=fake_monitor,
        policy=fake_policy,
        controller=fake_controller,
    )

    with patch("gpu_fanctl.daemon.time.monotonic", return_value=100.0):
        daemon._enter_recovery()

    fake_controller.reconnect_called = False

    with patch("gpu_fanctl.daemon.time.monotonic", return_value=101.0):
        daemon._run_recovery_cycle()

    assert not daemon.recovering

    with patch("gpu_fanctl.daemon.time.monotonic", return_value=200.0):
        daemon._enter_recovery()

    assert daemon._recovery_attempt == 0
    assert daemon._next_reconnect == 201.0


def test_update_resumes_after_recovery(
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

    fake_controller.communication_error = False

    with patch("gpu_fanctl.daemon.time.monotonic", return_value=101.0):
        daemon._run_recovery_cycle()

    daemon.update()

    assert not daemon.recovering
    assert fake_controller.heartbeats == 1


def test_gpu_failure_with_controller_failure_enters_recovery(
    config,
    fake_monitor,
    fake_policy,
    fake_controller,
):
    fake_monitor.monitor_error = True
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


def test_request_shutdown_sets_shutdown_event(
    config,
    fake_monitor,
    fake_policy,
    fake_controller,
):
    daemon = FanDaemon(
        config=config,
        gpu_monitor=fake_monitor,
        policy=fake_policy,
        controller=fake_controller,
    )

    assert not daemon.shutdown_event.is_set()

    daemon.request_shutdown()

    assert daemon.shutdown_event.is_set()


def test_stop_commands_full_fan_before_closing_controller(
    config,
    fake_monitor,
    fake_policy,
    fake_controller,
):
    daemon = FanDaemon(
        config=config,
        gpu_monitor=fake_monitor,
        policy=fake_policy,
        controller=fake_controller,
    )

    daemon.start()
    daemon.stop()

    assert fake_controller.commands == [FanCommand(pwm=100)]
    assert fake_controller.closed
    assert fake_monitor.closed


def test_stop_closes_resources_when_fan_failsafe_command_fails(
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

    daemon.start()
    daemon.stop()

    assert fake_controller.closed
    assert fake_monitor.closed
    assert not daemon.running


def test_run_stops_cleanly_when_shutdown_requested(
    config,
    fake_monitor,
    fake_policy,
    fake_controller,
):
    daemon = FanDaemon(
        config=config,
        gpu_monitor=fake_monitor,
        policy=fake_policy,
        controller=fake_controller,
    )

    daemon.request_shutdown()
    daemon.run()

    assert not daemon.running
    assert fake_controller.closed
    assert fake_monitor.closed


def test_recovery_wait_is_interruptible_by_shutdown(
    config,
    fake_monitor,
    fake_policy,
    fake_controller,
):
    daemon = FanDaemon(
        config=config,
        gpu_monitor=fake_monitor,
        policy=fake_policy,
        controller=fake_controller,
    )

    with patch("gpu_fanctl.daemon.time.monotonic", return_value=100.0):
        daemon._enter_recovery()

    daemon.shutdown_event.set()

    with (
        patch("gpu_fanctl.daemon.time.monotonic", return_value=100.5),
        patch.object(
            fake_controller,
            "reconnect",
        ) as reconnect,
    ):
        daemon._run_recovery_cycle()

    reconnect.assert_not_called()


def test_daemon_update_does_not_log_telemetry_at_info(
    config,
    fake_monitor,
    fake_policy,
    fake_controller,
    caplog,
):
    daemon = FanDaemon(
        config=config,
        gpu_monitor=fake_monitor,
        policy=fake_policy,
        controller=fake_controller,
    )

    caplog.set_level(logging.INFO)

    daemon.update()

    assert "GPU temp=" not in caplog.text
