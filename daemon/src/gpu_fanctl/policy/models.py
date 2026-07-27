from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class CurvePoint:
    temperature: int
    pwm: int


@dataclass(frozen=True, slots=True)
class FanCommand:
    pwm: int
