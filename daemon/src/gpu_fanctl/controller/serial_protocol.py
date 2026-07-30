from __future__ import annotations

import serial

from .protocol import ProtocolClient


class SerialProtocolClient(ProtocolClient):
    """
    Serial implementation of the protocol transport.
    """

    def __init__(
        self,
        port: str,
        baudrate: int = 115200,
        timeout: float = 1.0,
    ) -> None:

        self._serial = serial.Serial(
            port=port,
            baudrate=baudrate,
            timeout=timeout,
        )

    def send(
        self,
        message: str,
    ) -> str:

        self._serial.write(f"{message}\n".encode("ascii"))

        response = self._serial.readline()

        return response.decode("ascii").strip()

    def close(self) -> None:
        self._serial.close()
