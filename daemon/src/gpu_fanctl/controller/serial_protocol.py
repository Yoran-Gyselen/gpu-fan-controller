from __future__ import annotations

import serial

from gpu_fanctl.exceptions import ControllerCommunicationError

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
        self._port = port
        self._baudrate = baudrate
        self._timeout = timeout

        self._serial = self._open()

    def _open(self) -> serial.Serial:
        try:
            return serial.Serial(
                port=self._port,
                baudrate=self._baudrate,
                timeout=self._timeout,
            )
        except serial.SerialException as exc:
            raise ControllerCommunicationError(f"Failed to open serial port: {self._port}") from exc

    def send(
        self,
        message: str,
    ) -> str:
        try:
            self._serial.write(f"{message}\n".encode("ascii"))

            response = self._serial.readline()

            return response.decode("ascii").strip()

        except (serial.SerialException, UnicodeDecodeError) as exc:
            raise ControllerCommunicationError("Failed to communicate with fan controller") from exc

    def reconnect(self) -> None:
        try:
            self._serial.close()
        except serial.SerialException as exc:
            raise ControllerCommunicationError("Failed to close serial connection") from exc

        self._serial = self._open()

    def close(self) -> None:
        try:
            self._serial.close()
        except serial.SerialException as exc:
            raise ControllerCommunicationError("Failed to close serial connection") from exc
