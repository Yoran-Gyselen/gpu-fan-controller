from pathlib import Path

import pytest

from gpu_fanctl.config import (
    Config,
    ControllerConfig,
    FanProfile,
    GPUConfig,
    LoggingConfig,
    PolicyConfig,
    ProfileConfig,
    load_config,
)
from gpu_fanctl.config.loader import _validate_config
from gpu_fanctl.exceptions import ConfigurationError
from gpu_fanctl.policy import CurvePoint


def make_config(
    *,
    gpu_uuid: str = "GPU-test-uuid",
    serial_port: str = "/dev/ttyACM0",
    baudrate: int = 115200,
    timeout: float = 1.0,
    profile: FanProfile = FanProfile.BALANCED,
    update_interval: int = 1,
    temperature_hysteresis: int = 2,
    pwm_threshold: int = 5,
    curve: tuple[CurvePoint, ...] = (
        CurvePoint(40, 20),
        CurvePoint(60, 50),
        CurvePoint(80, 100),
    ),
    logging_level: str = "INFO",
) -> Config:
    return Config(
        gpu=GPUConfig(
            uuid=gpu_uuid,
        ),
        controller=ControllerConfig(
            serial_port=serial_port,
            baudrate=baudrate,
            timeout=timeout,
        ),
        policy=PolicyConfig(
            profile=profile,
            update_interval=update_interval,
            temperature_hysteresis=temperature_hysteresis,
            pwm_threshold=pwm_threshold,
        ),
        profiles={
            FanProfile.BALANCED: ProfileConfig(curve=curve),
        },
        logging=LoggingConfig(
            level=logging_level,
        ),
    )


@pytest.mark.parametrize(
    "level",
    ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"],
)
def test_valid_logging_level(level: str) -> None:
    config = make_config(logging_level=level)

    _validate_config(config)


def test_invalid_logging_level_is_rejected() -> None:
    config = make_config(logging_level="TRACE")

    with pytest.raises(ConfigurationError, match="Invalid logging level"):
        _validate_config(config)


def test_empty_serial_port_is_rejected():
    config = make_config(serial_port="   ")

    with pytest.raises(ConfigurationError, match="Serial port must not be empty"):
        _validate_config(config)


def test_non_positive_baudrate_is_rejected():
    config = make_config(baudrate=0)

    with pytest.raises(ConfigurationError, match="Baudrate must be positive"):
        _validate_config(config)


def test_non_positive_timeout_is_rejected():
    config = make_config(timeout=0)

    with pytest.raises(ConfigurationError, match="Serial timeout must be positive"):
        _validate_config(config)


def test_non_positive_update_interval_is_rejected():
    config = make_config(update_interval=0)

    with pytest.raises(ConfigurationError, match="Update interval must be positive"):
        _validate_config(config)


def test_negative_temperature_hysteresis_is_rejected():
    config = make_config(temperature_hysteresis=-1)

    with pytest.raises(
        ConfigurationError,
        match="Temperature hysteresis must not be negative",
    ):
        _validate_config(config)


def test_negative_pwm_threshold_is_rejected():
    config = make_config(pwm_threshold=-1)

    with pytest.raises(
        ConfigurationError,
        match="PWM threshold must not be negative",
    ):
        _validate_config(config)


def test_unknown_active_profile_is_rejected():
    config = make_config(profile=FanProfile.SILENT)

    with pytest.raises(ConfigurationError, match="Unknown active profile"):
        _validate_config(config)


@pytest.mark.parametrize("pwm", [-1, 101])
def test_pwm_out_of_range_is_rejected(pwm: int):
    config = make_config(
        curve=(
            CurvePoint(40, pwm),
            CurvePoint(60, 50),
            CurvePoint(80, 100),
        )
    )

    with pytest.raises(ConfigurationError, match="Invalid PWM"):
        _validate_config(config)


def test_empty_curve_is_rejected():
    config = make_config(curve=())

    with pytest.raises(
        ConfigurationError,
        match="must contain at least two points",
    ):
        _validate_config(config)


def test_single_point_curve_is_rejected():
    config = make_config(curve=(CurvePoint(40, 20),))

    with pytest.raises(
        ConfigurationError,
        match="must contain at least two points",
    ):
        _validate_config(config)


def test_curve_temperatures_must_be_strictly_increasing():
    config = make_config(
        curve=(
            CurvePoint(40, 20),
            CurvePoint(60, 50),
            CurvePoint(50, 100),
        )
    )

    with pytest.raises(
        ConfigurationError,
        match="temperatures must be strictly increasing",
    ):
        _validate_config(config)


def test_duplicate_curve_temperature_is_rejected():
    config = make_config(
        curve=(
            CurvePoint(40, 20),
            CurvePoint(60, 50),
            CurvePoint(60, 100),
        )
    )

    with pytest.raises(
        ConfigurationError,
        match="temperatures must be strictly increasing",
    ):
        _validate_config(config)


def test_invalid_yaml_raises_configuration_error(
    tmp_path: Path,
):
    config_file = tmp_path / "config.yaml"
    config_file.write_text(
        "controller:\n  serial_port: [invalid\n",
        encoding="utf-8",
    )

    with pytest.raises(ConfigurationError, match="Failed to load configuration"):
        load_config(config_file)


def test_missing_logging_configuration_raises_configuration_error(
    tmp_path: Path,
):
    config_file = tmp_path / "config.yaml"
    config_file.write_text(
        "gpu:\n"
        "  uuid: GPU-test-uuid\n"
        "controller:\n"
        "  serial_port: /dev/ttyACM0\n"
        "  baudrate: 115200\n"
        "  timeout: 1.0\n"
        "policy:\n"
        "  profile: balanced\n"
        "  update_interval: 1\n"
        "  temperature_hysteresis: 2\n"
        "  pwm_threshold: 5\n"
        "profiles:\n"
        "  balanced:\n"
        "    curve:\n"
        "      - [40, 20]\n"
        "      - [60, 50]\n"
        "      - [80, 100]\n",
        encoding="utf-8",
    )

    with pytest.raises(ConfigurationError, match="Failed to load configuration"):
        load_config(config_file)


def test_invalid_profile_raises_configuration_error(
    tmp_path: Path,
):
    config_file = tmp_path / "config.yaml"
    config_file.write_text(
        "controller:\n"
        "  serial_port: /dev/ttyACM0\n"
        "  baudrate: 115200\n"
        "  timeout: 1.0\n"
        "policy:\n"
        "  profile: invalid\n"
        "  update_interval: 1\n"
        "  temperature_hysteresis: 2\n"
        "  pwm_threshold: 5\n"
        "profiles:\n"
        "  balanced:\n"
        "    curve:\n"
        "      - [40, 20]\n"
        "      - [60, 50]\n"
        "      - [80, 100]\n",
        encoding="utf-8",
    )

    with pytest.raises(ConfigurationError, match="Failed to load configuration"):
        load_config(config_file)


def test_missing_configuration_file_raises_configuration_error(
    tmp_path: Path,
):
    config_file = tmp_path / "missing.yaml"

    with pytest.raises(ConfigurationError, match="Failed to load configuration"):
        load_config(config_file)


def test_empty_gpu_uuid_is_rejected():
    config = make_config(gpu_uuid="")

    with pytest.raises(
        ConfigurationError,
        match="GPU UUID must not be empty",
    ):
        _validate_config(config)


def test_logging_level_is_normalized_to_uppercase(tmp_path: Path) -> None:
    config_file = tmp_path / "config.yaml"
    config_file.write_text(
        "gpu:\n"
        "  uuid: GPU-test-uuid\n"
        "controller:\n"
        "  serial_port: /dev/ttyACM0\n"
        "  baudrate: 115200\n"
        "  timeout: 1.0\n"
        "policy:\n"
        "  profile: balanced\n"
        "  update_interval: 1\n"
        "  temperature_hysteresis: 2\n"
        "  pwm_threshold: 5\n"
        "profiles:\n"
        "  balanced:\n"
        "    curve:\n"
        "      - [40, 20]\n"
        "      - [60, 50]\n"
        "      - [80, 100]\n"
        "logging:\n"
        "  level: debug\n",
        encoding="utf-8",
    )

    config = load_config(config_file)

    assert config.logging.level == "DEBUG"
