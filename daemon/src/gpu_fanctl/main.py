import logging
import signal
from types import FrameType

from gpu_fanctl.config import load_config
from gpu_fanctl.controller.parser import ProtocolParser
from gpu_fanctl.controller.serial_controller import SerialFanController
from gpu_fanctl.controller.serial_protocol import SerialProtocolClient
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

    protocol: SerialProtocolClient | None = None

    try:
        profile = config.profiles[config.policy.profile]

        curve = FanCurve(profile.curve)

        policy = CurvePolicy(curve)

        protocol = SerialProtocolClient(
            port=config.controller.serial_port,
            baudrate=config.controller.baudrate,
            timeout=config.controller.timeout,
        )

        parser = ProtocolParser()

        controller = SerialFanController(
            client=protocol,
            parser=parser,
        )

        daemon = FanDaemon(
            config=config,
            gpu_monitor=gpu_monitor,
            policy=policy,
            controller=controller,
        )

    except Exception:
        if protocol is not None:
            try:
                protocol.close()
            except Exception:
                logger.exception("Failed to close serial protocol during startup cleanup")

        try:
            gpu_monitor.close()
        except Exception:
            logger.exception("Failed to close GPU monitor during startup cleanup")

        raise

    daemon = FanDaemon(
        config=config,
        gpu_monitor=gpu_monitor,
        policy=policy,
        controller=controller,
    )

    def shutdown_handler(signum: int, _frame: FrameType | None) -> None:
        logger.info(
            "Received shutdown signal: %s",
            signum,
        )

        daemon.request_shutdown()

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
