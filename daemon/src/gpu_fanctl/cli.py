from __future__ import annotations

import argparse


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
        version="gpu-fanctl 0.1.0",
    )

    return parser
