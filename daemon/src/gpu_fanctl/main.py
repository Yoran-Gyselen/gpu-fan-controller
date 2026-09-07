import logging
import signal
from dataclasses import replace
from types import FrameType

from gpu_fanctl.cli import create_parser
from gpu_fanctl.config import load_config
from gpu_fanctl.config.models import FanProfile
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
from gpu_fanctl.policy.hysteresis import HysteresisPolicy

logger = logging.getLogger(__name__)


def main() -> None:
    setup_logging()

    cli_parser = create_parser()
    args = cli_parser.parse_args()

    config = load_config(args.config)

    if args.profile is not None:
        config = replace(
            config,
            policy=replace(
                config.policy,
                profile=FanProfile(args.profile),
            ),
        )

    gpu_monitor = NVMLMonitor(config.gpu.uuid)

    protocol: SerialProtocolClient | None = None

    try:
        profile = config.profiles[config.policy.profile]

        curve = FanCurve(profile.curve)

        policy = HysteresisPolicy(
            policy=CurvePolicy(curve),
            temperature_hysteresis=config.policy.temperature_hysteresis,
        )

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
