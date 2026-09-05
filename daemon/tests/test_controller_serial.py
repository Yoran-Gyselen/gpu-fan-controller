from unittest.mock import MagicMock, patch

import pytest
import serial

from gpu_fanctl.controller.serial_protocol import SerialProtocolClient
from gpu_fanctl.exceptions import ControllerCommunicationError


def test_serial_protocol_client_exists():
    assert SerialProtocolClient is not None


def test_serial_protocol_client_opens_serial_connection():
    with patch("gpu_fanctl.controller.serial_protocol.serial.Serial") as serial_mock:
        SerialProtocolClient(
            port="/dev/ttyUSB0",
            baudrate=115200,
            timeout=1.0,
        )

    serial_mock.assert_called_once_with(
        port="/dev/ttyUSB0",
        baudrate=115200,
        timeout=1.0,
    )


def test_serial_protocol_client_send():
    serial_mock = MagicMock()
    serial_mock.readline.return_value = b"OK\n"

    with patch(
        "gpu_fanctl.controller.serial_protocol.serial.Serial",
        return_value=serial_mock,
    ):
        client = SerialProtocolClient(port="/dev/ttyUSB0")

        response = client.send("HEARTBEAT")

    assert response == "OK"

    serial_mock.write.assert_called_once_with(b"HEARTBEAT\n")
    serial_mock.readline.assert_called_once()


def test_serial_protocol_client_open_failure():
    with patch(
        "gpu_fanctl.controller.serial_protocol.serial.Serial",
        side_effect=serial.SerialException("Port unavailable"),
    ):
        with pytest.raises(
            ControllerCommunicationError,
            match="Failed to open serial port",
        ):
            SerialProtocolClient(port="/dev/ttyUSB0")


def test_serial_protocol_client_send_failure():
    serial_mock = MagicMock()
    serial_mock.write.side_effect = serial.SerialException("Device disconnected")

    with patch(
        "gpu_fanctl.controller.serial_protocol.serial.Serial",
        return_value=serial_mock,
    ):
        client = SerialProtocolClient(port="/dev/ttyUSB0")

        with pytest.raises(
            ControllerCommunicationError,
            match="Failed to communicate with fan controller",
        ):
            client.send("HEARTBEAT")


def test_serial_protocol_client_decode_failure():
    serial_mock = MagicMock()
    serial_mock.readline.return_value = b"\xff\xfe"

    with patch(
        "gpu_fanctl.controller.serial_protocol.serial.Serial",
        return_value=serial_mock,
    ):
        client = SerialProtocolClient(port="/dev/ttyUSB0")

        with pytest.raises(
            ControllerCommunicationError,
            match="Failed to communicate with fan controller",
        ):
            client.send("HEARTBEAT")


def test_serial_protocol_client_close():
    serial_mock = MagicMock()

    with patch(
        "gpu_fanctl.controller.serial_protocol.serial.Serial",
        return_value=serial_mock,
    ):
        client = SerialProtocolClient(port="/dev/ttyUSB0")
        client.close()

    serial_mock.close.assert_called_once()
