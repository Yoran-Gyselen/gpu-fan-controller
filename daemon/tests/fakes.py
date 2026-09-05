from __future__ import annotations

from gpu_fanctl.controller import ControllerStatus
from gpu_fanctl.controller.models import ControllerFault, ControllerState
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


class FakeController:
    def __init__(self):
        self.commands = []
        self.heartbeats = 0
        self.reconnect_called = False
        self.closed = False

    def apply(self, command):
        self.commands.append(command)

    def heartbeat(self):
        self.heartbeats += 1

    def get_status(self):
        return ControllerStatus(
            pwm_target=50,
            pwm_output=50,
            rpm=1200,
            state=ControllerState.RUNNING,
            fault=ControllerFault.NONE,
        )

    def reconnect(self):
        self.reconnect_called = True

    def close(self):
        self.closed = True


class FakeProtocolClient:
    """
    Fake protocol transport for controller tests.
    """

    def __init__(self) -> None:
        self.messages: list[str] = []
        self.responses: list[str] = []
        self.reconnect_called = False
        self.closed = False

    def send(
        self,
        message: str,
    ) -> str:

        self.messages.append(message)

        if not self.responses:
            raise RuntimeError("No fake response configured")

        return self.responses.pop(0)

    def reconnect(self) -> None:
        self.reconnect_called = True

    def close(self) -> None:
        self.closed = True
