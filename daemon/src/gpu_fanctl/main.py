import logging

from gpu_fanctl.config import load_config
from gpu_fanctl.logging import setup_logging

logger = logging.getLogger(__name__)


def main() -> None:
    setup_logging()

    logger.info("Starting gpu-fanctl")

    config = load_config()

    logger.info(
        "Loaded configuration with profile %s",
        config.policy.profile.value,
    )


if __name__ == "__main__":
    main()
