from __future__ import annotations

from .models import (
    ControllerFault,
    ControllerState,
    ControllerStatus,
)


class ProtocolError(Exception):
    pass


class StatusParser:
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

    def _parse_fields(
        self,
        text: str,
    ) -> dict[str, str]:

        result = {}

        for item in text.split():
            key, value = item.split("=")
            result[key] = value

        return result
