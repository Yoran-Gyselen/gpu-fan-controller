from gpu_fanctl.daemon import FanDaemon


def test_daemon_creation(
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

    assert not daemon.running
