from __future__ import annotations

from gpu_fanctl.exceptions import ProtocolError

from .models import (
    ControllerFault,
    ControllerState,
    ControllerStatus,
    DeviceInfo,
    FirmwareInfo,
    HelpInfo,
)


class ProtocolParser:
    def parse_ok(self, line: str) -> None:
        if line != "OK":
            raise ProtocolError(f"Expected OK, received: {line}")

    def parse_pong(self, line: str) -> None:
        if line != "PONG":
            raise ProtocolError(f"Expected PONG, received: {line}")

    def parse_pwm(self, line: str) -> float:
        if not line.startswith("PWM "):
            raise ProtocolError(f"Invalid PWM response: {line}")

        fields = self._parse_fields(line[len("PWM ") :])

        try:
            return float(fields["VALUE"])

        except (KeyError, ValueError) as exc:
            raise ProtocolError("Invalid PWM value") from exc

    def parse_rpm(self, line: str) -> int:
        if not line.startswith("RPM "):
            raise ProtocolError(f"Invalid RPM response: {line}")

        fields = self._parse_fields(line[len("RPM ") :])

        try:
            return int(fields["VALUE"])

        except (KeyError, ValueError) as exc:
            raise ProtocolError("Invalid RPM value") from exc

    def parse_status(
        self,
        line: str,
    ) -> ControllerStatus:

        if not line.startswith("STATUS "):
            raise ProtocolError("Invalid status response")

        fields = self._parse_fields(line[len("STATUS ") :])

        try:
            return ControllerStatus(
                state=ControllerState(fields["STATE"]),
                pwm_target=float(fields["PWM_TARGET"]),
                pwm_output=float(fields["PWM_OUTPUT"]),
                rpm=int(fields["RPM"]),
                fault=ControllerFault(fields["FAULT"]),
            )

        except (KeyError, ValueError) as exc:
            raise ProtocolError("Invalid status fields") from exc

    def parse_version(self, line: str) -> FirmwareInfo:
        if not line.startswith("VERSION "):
            raise ProtocolError(f"Invalid version response: {line}")

        version = line[len("VERSION ") :].strip()

        if not version:
            raise ProtocolError("Missing firmware version")

        return FirmwareInfo(version=version)

    def parse_info(self, line: str) -> DeviceInfo:
        if not line.startswith("INFO "):
            raise ProtocolError(f"Invalid info response: {line}")

        fields = self._parse_fields(line[len("INFO ") :])

        try:
            return DeviceInfo(
                device=fields["DEVICE"],
                mcu=fields["MCU"],
                firmware=fields["FIRMWARE"],
                protocol=int(fields["PROTOCOL"]),
            )

        except (KeyError, ValueError) as exc:
            raise ProtocolError("Invalid device information") from exc

    def parse_commands(self, line: str) -> HelpInfo:
        if not line.startswith("COMMANDS "):
            raise ProtocolError(f"Invalid commands response: {line}")

        commands = line[len("COMMANDS ") :].split(";")

        if not commands:
            raise ProtocolError("No commands returned")

        return HelpInfo(commands=tuple(commands))

    def _parse_fields(
        self,
        text: str,
    ) -> dict[str, str]:

        result = {}

        for item in text.split():
            key, value = item.split("=")
            result[key] = value

        return result
