from __future__ import annotations

from dataclasses import dataclass
from enum import Enum, StrEnum


class ControllerState(StrEnum, Enum):
    RUNNING = "RUNNING"
    RECOVERING = "RECOVERING"
    FAULT = "FAULT"
    EMERGENCY = "EMERGENCY"


class ControllerFault(StrEnum, Enum):
    NONE = "NONE"
    FAN_STALL = "FAN_STALL"
    COMMUNICATION_LOST = "COMMUNICATION_LOST"
    UNKNOWN = "UNKNOWN"


@dataclass(frozen=True, slots=True)
class ControllerStatus:
    state: ControllerState
    pwm_target: int
    pwm_output: int
    rpm: int
    fault: ControllerFault
