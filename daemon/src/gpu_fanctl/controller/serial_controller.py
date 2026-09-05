from __future__ import annotations

from gpu_fanctl.policy import FanCommand

from .base import FanController
from .models import ControllerStatus
from .parser import ProtocolParser
from .protocol import ProtocolClient


class SerialFanController(FanController):
    """
    FanController implementation using the v1 serial protocol.
    """

    def __init__(
        self,
        client: ProtocolClient,
        parser: ProtocolParser,
    ) -> None:
        self._client = client
        self._parser = parser

    def apply(
        self,
        command: FanCommand,
    ) -> None:

        response = self._client.send(f"SET PWM {command.pwm}")

        self._parser.parse_ok(response)

    def get_status(self) -> ControllerStatus:

        response = self._client.send("GET STATUS")

        return self._parser.parse_status(response)

    def heartbeat(self) -> None:

        response = self._client.send("HEARTBEAT")

        self._parser.parse_ok(response)

    def clear_faults(self) -> None:

        response = self._client.send("CLEAR FAULTS")

        self._parser.parse_ok(response)

    def reconnect(self) -> None:
        self._client.reconnect()

    def close(self) -> None:
        self._client.close()
