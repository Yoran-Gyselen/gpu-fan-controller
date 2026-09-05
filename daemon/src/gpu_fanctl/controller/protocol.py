from __future__ import annotations

from abc import ABC, abstractmethod


class ProtocolClient(ABC):
    """
    Low-level text based protocol transport.

    Responsible only for sending a line and receiving
    the corresponding response line.
    """

    @abstractmethod
    def send(self, message: str) -> str:
        """
        Send one protocol line and return one response line.
        """
        raise NotImplementedError

    @abstractmethod
    def reconnect(self) -> None:
        """
        Reconnect the transport.
        """
        raise NotImplementedError

    @abstractmethod
    def close(self) -> None:
        """
        Close the transport.
        """
        raise NotImplementedError
