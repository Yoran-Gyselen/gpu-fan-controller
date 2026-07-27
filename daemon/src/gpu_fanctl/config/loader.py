from pathlib import Path
from typing import Any

import yaml

from .exceptions import ConfigurationError
from .models import (
    Config,
    ControllerConfig,
    CurvePoint,
    FanProfile,
    PolicyConfig,
    ProfileConfig,
)

DEFAULT_CONFIG_PATH = (
    Path(__file__).parents[3] / "config" / "default.yaml"
)


def _validate_config(config: Config) -> None:
    if config.controller.baudrate <= 0:
        raise ConfigurationError(
            "Baudrate must be positive"
        )

    if config.policy.update_interval <= 0:
        raise ConfigurationError(
            "Update interval must be positive"
        )

    for profile, profile_config in config.profiles.items():
        for point in profile_config.curve:
            if not 0 <= point.pwm <= 100:
                raise ConfigurationError(
                    f"Invalid PWM in {profile}: {point.pwm}"
                )

    if config.policy.profile not in config.profiles:
        raise ConfigurationError(
            f"Unknown active profile: {config.policy.profile}"
        )


def _parse_config(data: dict[str, Any]) -> Config:
    controller = ControllerConfig(
        serial_port=data["controller"]["serial_port"],
        baudrate=data["controller"]["baudrate"],
    )

    policy = PolicyConfig(
        profile=FanProfile(data["policy"]["profile"]),
        update_interval=data["policy"]["update_interval"],
        temperature_hysteresis=data["policy"]["temperature_hysteresis"],
        pwm_threshold=data["policy"]["pwm_threshold"],
    )

    profiles = {}

    for name, profile_data in data["profiles"].items():
        profile = FanProfile(name)

        curve = tuple(
            CurvePoint(
                temperature=point[0],
                pwm=point[1],
            )
            for point in profile_data["curve"]
        )

        profiles[profile] = ProfileConfig(
            curve=curve,
        )

    config = Config(
        controller=controller,
        policy=policy,
        profiles=profiles,
    )

    _validate_config(config)

    return config


def load_config(path: Path | str | None = None) -> Config:
    config_path = Path(path) if path else DEFAULT_CONFIG_PATH

    with config_path.open("r", encoding="utf-8") as file:
        data = yaml.safe_load(file)

    return _parse_config(data)