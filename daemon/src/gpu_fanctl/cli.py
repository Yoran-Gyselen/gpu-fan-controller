from __future__ import annotations

import argparse

from gpu_fanctl.version import __version__


def create_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="gpu-fanctl",
        description="GPU fan controller daemon",
    )

    parser.add_argument(
        "--config",
        help="Path to the configuration file",
    )

    parser.add_argument(
        "--profile",
        choices=("silent", "balanced", "performance"),
        help="Override the configured fan profile",
    )

    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {__version__}",
    )

    return parser
