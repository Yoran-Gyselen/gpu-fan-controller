from gpu_fanctl.daemon import FanDaemon


def test_daemon_stop(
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

    assert daemon.running is False
    assert fake_controller.closed is True
    assert fake_monitor.closed is True
