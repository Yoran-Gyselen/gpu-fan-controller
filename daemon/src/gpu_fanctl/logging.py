import logging
import sys


def setup_logging(level: str | int = "INFO") -> None:
    if isinstance(level, str):
        level = level.upper()

        if level not in {
            "DEBUG",
            "INFO",
            "WARNING",
            "ERROR",
            "CRITICAL",
        }:
            raise ValueError(f"Invalid logging level: {level}")

        level = getattr(logging, level)

    handler = logging.StreamHandler(sys.stdout)

    formatter = logging.Formatter(
        fmt=("%(asctime)s %(levelname)-8s %(name)s: %(message)s"),
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    handler.setFormatter(formatter)

    root_logger = logging.getLogger()
    root_logger.setLevel(level)

    root_logger.handlers.clear()
    root_logger.addHandler(handler)
