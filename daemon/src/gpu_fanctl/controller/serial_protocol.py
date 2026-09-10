from __future__ import annotations

import logging

import serial

from gpu_fanctl.exceptions import ControllerCommunicationError

from .protocol import ProtocolClient

logger = logging.getLogger(__name__)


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

        self._serial: serial.Serial | None = None

    def _open(self) -> serial.Serial:
        try:
            return serial.Serial(
                port=self._port,
                baudrate=self._baudrate,
                timeout=self._timeout,
            )
        except serial.SerialException as exc:
            raise ControllerCommunicationError(
                f"Failed to open serial port {self._port}: {exc}"
            ) from exc

    def _ensure_connected(self) -> serial.Serial:
        if self._serial is None:
            self._serial = self._open()

        return self._serial

    def send(
        self,
        message: str,
    ) -> str:
        logger.debug("TX: %s", message)

        serial_connection = self._ensure_connected()

        try:
            serial_connection.write(f"{message}\n".encode("ascii"))

            response = serial_connection.readline()
            decoded_response = response.decode("ascii").strip()

            logger.debug("RX: %s", decoded_response)

            return decoded_response

        except (serial.SerialException, UnicodeDecodeError) as exc:
            self._serial = None

            raise ControllerCommunicationError(
                f"Failed to communicate with fan controller: {exc}"
            ) from exc

    def reconnect(self) -> None:
        if self._serial is not None:
            try:
                self._serial.close()
            except serial.SerialException as exc:
                self._serial = None
                raise ControllerCommunicationError(
                    f"Failed to close serial connection: {exc}"
                ) from exc

            self._serial = None

        self._serial = self._open()

    def close(self) -> None:
        if self._serial is None:
            return

        try:
            self._serial.close()
        except serial.SerialException as exc:
            raise ControllerCommunicationError(f"Failed to close serial connection: {exc}") from exc
        finally:
            self._serial = None
