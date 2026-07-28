from __future__ import annotations

from gpu_fanctl.gpu import GPUState
from gpu_fanctl.policy import FanCommand


class FakeMonitor:
    def __init__(self, state: GPUState) -> None:
        self._state = state
        self.read_called = False
        self.closed = False

    def read(self) -> GPUState:
        self.read_called = True
        return self._state

    def close(self) -> None:
        self.closed = True


class FakePolicy:
    def __init__(self, command: FanCommand | None = None) -> None:
        self._command = command or FanCommand(pwm=50)
        self.last_gpu: GPUState | None = None

    def calculate(self, gpu: GPUState) -> FanCommand:
        self.last_gpu = gpu
        return self._command
