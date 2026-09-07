from __future__ import annotations

from gpu_fanctl.gpu import GPUState

from .base import FanPolicy
from .models import FanCommand


class HysteresisPolicy(FanPolicy):
    """
    Policy wrapper that prevents fan output changes for small
    temperature fluctuations.
    """

    def __init__(
        self,
        policy: FanPolicy,
        temperature_hysteresis: int,
    ) -> None:
        if temperature_hysteresis < 0:
            raise ValueError("Temperature hysteresis must not be negative")

        self._policy = policy
        self._temperature_hysteresis = temperature_hysteresis

        self._last_temperature: int | None = None
        self._last_command: FanCommand | None = None

    def calculate(self, gpu: GPUState) -> FanCommand:
        command = self._policy.calculate(gpu)

        if self._last_temperature is None:
            self._last_temperature = gpu.temperature
            self._last_command = command
            return command

        temperature_change = abs(
            gpu.temperature - self._last_temperature,
        )

        if temperature_change >= self._temperature_hysteresis:
            self._last_temperature = gpu.temperature
            self._last_command = command

        assert self._last_command is not None

        return self._last_command
