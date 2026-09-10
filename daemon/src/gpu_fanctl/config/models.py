from dataclasses import dataclass
from enum import Enum, StrEnum

from gpu_fanctl.policy.models import CurvePoint


class FanProfile(StrEnum, Enum):
    SILENT = "silent"
    BALANCED = "balanced"
    PERFORMANCE = "performance"


@dataclass(frozen=True, slots=True)
class LoggingConfig:
    level: str


@dataclass(frozen=True, slots=True)
class ControllerConfig:
    serial_port: str
    baudrate: int
    timeout: float


@dataclass(frozen=True, slots=True)
class PolicyConfig:
    profile: FanProfile
    update_interval: int
    temperature_hysteresis: int
    pwm_threshold: int


@dataclass(frozen=True, slots=True)
class ProfileConfig:
    curve: tuple[CurvePoint, ...]


@dataclass(frozen=True, slots=True)
class GPUConfig:
    uuid: str


@dataclass(frozen=True, slots=True)
class Config:
    gpu: GPUConfig
    controller: ControllerConfig
    policy: PolicyConfig
    profiles: dict[FanProfile, ProfileConfig]
    logging: LoggingConfig
