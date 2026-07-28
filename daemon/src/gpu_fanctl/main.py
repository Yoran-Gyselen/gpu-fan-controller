import logging
import signal
from types import FrameType

from gpu_fanctl.config import load_config
from gpu_fanctl.daemon import FanDaemon
from gpu_fanctl.gpu import NVMLMonitor
from gpu_fanctl.logging import setup_logging
from gpu_fanctl.policy import (
    CurvePolicy,
    FanCurve,
)

logger = logging.getLogger(__name__)


def main() -> None:
    setup_logging()

    config = load_config()

    gpu_monitor = NVMLMonitor()

    profile = config.profiles[config.policy.profile]

    curve = FanCurve(profile.curve)

    policy = CurvePolicy(curve)

    daemon = FanDaemon(
        config=config,
        gpu_monitor=gpu_monitor,
        policy=policy,
    )

    def shutdown_handler(signum: int, _frame: FrameType | None) -> None:
        logger.info(
            "Received shutdown signal: %s",
            signum,
        )

        daemon.stop()

    signal.signal(
        signal.SIGINT,
        shutdown_handler,
    )

    signal.signal(
        signal.SIGTERM,
        shutdown_handler,
    )

    daemon.run()


if __name__ == "__main__":
    main()
