from pathlib import Path
from typing import Any

import yaml

from gpu_fanctl.exceptions import ConfigurationError
from gpu_fanctl.policy import CurvePoint

from .models import (
    Config,
    ControllerConfig,
    FanProfile,
    GPUConfig,
    LoggingConfig,
    PolicyConfig,
    ProfileConfig,
)

DEFAULT_CONFIG_PATH = Path(__file__).parents[3] / "config" / "default.yaml"

VALID_LOGGING_LEVELS = {
    "DEBUG",
    "INFO",
    "WARNING",
    "ERROR",
    "CRITICAL",
}


def _validate_config(config: Config) -> None:
    if not config.gpu.uuid.strip():
        raise ConfigurationError("GPU UUID must not be empty")

    if not config.controller.serial_port.strip():
        raise ConfigurationError("Serial port must not be empty")

    if config.controller.baudrate <= 0:
        raise ConfigurationError("Baudrate must be positive")

    if config.controller.timeout <= 0:
        raise ConfigurationError("Serial timeout must be positive")

    if config.policy.update_interval <= 0:
        raise ConfigurationError("Update interval must be positive")

    if config.policy.temperature_hysteresis < 0:
        raise ConfigurationError("Temperature hysteresis must not be negative")

    if config.policy.pwm_threshold < 0:
        raise ConfigurationError("PWM threshold must not be negative")

    if config.policy.profile not in config.profiles:
        raise ConfigurationError(f"Unknown active profile: {config.policy.profile}")

    if config.logging.level not in VALID_LOGGING_LEVELS:
        raise ConfigurationError(f"Invalid logging level: {config.logging.level}")

    for profile, profile_config in config.profiles.items():
        if len(profile_config.curve) < 2:
            raise ConfigurationError(f"Fan curve for {profile} must contain at least two points")

        previous_temperature: int | None = None

        for point in profile_config.curve:
            if not 0 <= point.pwm <= 100:
                raise ConfigurationError(f"Invalid PWM in {profile}: {point.pwm}")

            if previous_temperature is not None:
                if point.temperature <= previous_temperature:
                    raise ConfigurationError(
                        f"Fan curve temperatures must be strictly increasing in {profile}"
                    )

            previous_temperature = point.temperature


def _parse_config(data: dict[str, Any]) -> Config:
    gpu = GPUConfig(
        uuid=data["gpu"]["uuid"],
    )

    controller = ControllerConfig(
        serial_port=data["controller"]["serial_port"],
        baudrate=data["controller"]["baudrate"],
        timeout=data["controller"]["timeout"],
    )

    policy = PolicyConfig(
        profile=FanProfile(data["policy"]["profile"]),
        update_interval=data["policy"]["update_interval"],
        temperature_hysteresis=data["policy"]["temperature_hysteresis"],
        pwm_threshold=data["policy"]["pwm_threshold"],
    )

    logging_config = LoggingConfig(
        level=str(data["logging"]["level"]).upper(),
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
        gpu=gpu,
        controller=controller,
        policy=policy,
        profiles=profiles,
        logging=logging_config,
    )

    _validate_config(config)

    return config


def load_config(path: Path | str | None = None) -> Config:
    config_path = Path(path) if path else DEFAULT_CONFIG_PATH

    try:
        with config_path.open("r", encoding="utf-8") as file:
            data = yaml.safe_load(file)

        return _parse_config(data)

    except ConfigurationError:
        raise
    except (OSError, yaml.YAMLError, KeyError, TypeError, ValueError) as exc:
        raise ConfigurationError(f"Failed to load configuration from {config_path}") from exc
