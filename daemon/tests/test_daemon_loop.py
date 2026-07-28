import logging

from gpu_fanctl.daemon import FanDaemon


def test_daemon_update(
    config,
    fake_monitor,
    fake_policy,
    caplog,
):
    caplog.set_level(logging.INFO)

    daemon = FanDaemon(
        config=config,
        gpu_monitor=fake_monitor,
        policy=fake_policy,
    )

    daemon.update()

    assert fake_monitor.read_called
    assert fake_policy.last_gpu is not None
    assert fake_policy.last_gpu.temperature == 55
    assert "Target PWM=50%" in caplog.text
