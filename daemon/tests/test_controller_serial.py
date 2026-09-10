from unittest.mock import MagicMock, patch

import pytest
import serial

from gpu_fanctl.controller.serial_controller import SerialFanController
from gpu_fanctl.controller.serial_protocol import SerialProtocolClient
from gpu_fanctl.exceptions import ControllerCommunicationError


def test_serial_protocol_client_exists():
    assert SerialProtocolClient is not None


def test_serial_protocol_client_does_not_open_serial_connection_on_construction():
    with patch("gpu_fanctl.controller.serial_protocol.serial.Serial") as serial_mock:
        SerialProtocolClient(
            port="/dev/ttyUSB0",
            baudrate=115200,
            timeout=1.0,
        )

    serial_mock.assert_not_called()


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
        client = SerialProtocolClient(port="/dev/ttyUSB0")

        with pytest.raises(
            ControllerCommunicationError,
            match="Failed to open serial port",
        ):
            client.reconnect()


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


def test_serial_fan_controller_reconnect():
    client = MagicMock()
    parser = MagicMock()

    controller = SerialFanController(
        client=client,
        parser=parser,
    )

    controller.reconnect()

    client.reconnect.assert_called_once()


def test_serial_protocol_client_reconnect():
    first_serial = MagicMock()
    second_serial = MagicMock()

    with patch(
        "gpu_fanctl.controller.serial_protocol.serial.Serial",
        side_effect=[first_serial, second_serial],
    ) as serial_mock:
        client = SerialProtocolClient(port="/dev/ttyUSB0")

        client.reconnect()
        client.reconnect()
        client.close()

    first_serial.close.assert_called_once()
    second_serial.close.assert_called_once()
    assert serial_mock.call_count == 2


def test_serial_protocol_client_close():
    serial_mock = MagicMock()

    with patch(
        "gpu_fanctl.controller.serial_protocol.serial.Serial",
        return_value=serial_mock,
    ):
        client = SerialProtocolClient(port="/dev/ttyUSB0")

        client.reconnect()
        client.close()

    serial_mock.close.assert_called_once()


def test_serial_protocol_client_close_when_disconnected():
    client = SerialProtocolClient(port="/dev/ttyUSB0")

    client.close()


def test_serial_protocol_client_clears_connection_after_communication_failure():
    serial_mock = MagicMock()
    serial_mock.write.side_effect = serial.SerialException("Device disconnected")

    with patch(
        "gpu_fanctl.controller.serial_protocol.serial.Serial",
        return_value=serial_mock,
    ):
        client = SerialProtocolClient(port="/dev/ttyUSB0")
        client.reconnect()

        with pytest.raises(ControllerCommunicationError):
            client.send("HEARTBEAT")

        client.close()

    serial_mock.close.assert_not_called()
