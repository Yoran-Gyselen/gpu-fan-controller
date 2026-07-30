from __future__ import annotations

from dataclasses import dataclass
from enum import Enum, StrEnum


class ControllerState(StrEnum, Enum):
    BOOTING = "BOOTING"
    WAITING_FOR_HOST = "WAITING_FOR_HOST"
    STARTING = "STARTING"
    RUNNING = "RUNNING"
    RECOVERING = "RECOVERING"
    EMERGENCY = "EMERGENCY"
    FAULT = "FAULT"


class ControllerFault(StrEnum, Enum):
    NONE = "NONE"
    COMMUNICATION_TIMEOUT = "COMMUNICATION_TIMEOUT"
    FAN_STALL = "FAN_STALL"
    UNKNOWN = "UNKNOWN"


@dataclass(frozen=True, slots=True)
class ControllerStatus:
    state: ControllerState
    pwm_target: float
    pwm_output: float
    rpm: int
    fault: ControllerFault


@dataclass(frozen=True, slots=True)
class FirmwareInfo:
    version: str


@dataclass(frozen=True, slots=True)
class DeviceInfo:
    device: str
    mcu: str
    firmware: str
    protocol: int


@dataclass(frozen=True, slots=True)
class HelpInfo:
    commands: tuple[str, ...]
