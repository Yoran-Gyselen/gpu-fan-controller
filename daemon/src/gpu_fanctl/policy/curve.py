from __future__ import annotations

from gpu_fanctl.gpu import GPUState

from .base import FanPolicy
from .fan_curve import FanCurve
from .models import FanCommand


class CurvePolicy(FanPolicy):
    """
    Fan policy based on a temperature/PWM curve.
    """

    def __init__(self, curve: FanCurve) -> None:
        self._curve = curve

    def calculate(self, gpu: GPUState) -> FanCommand:
        pwm = self._curve.interpolate(gpu.temperature)

        return FanCommand(
            pwm=pwm,
        )
