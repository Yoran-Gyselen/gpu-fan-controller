import logging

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
