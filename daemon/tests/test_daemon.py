from gpu_fanctl.daemon import FanDaemon


def test_daemon_creation(config):
    daemon = FanDaemon(config)

    assert daemon is not None
