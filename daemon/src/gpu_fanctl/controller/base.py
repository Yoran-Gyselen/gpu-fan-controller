from __future__ import annotations

from abc import ABC, abstractmethod

from gpu_fanctl.policy import FanCommand

from .models import ControllerStatus


class FanController(ABC):
    """
    Interface for hardware fan controllers.
    """

    @abstractmethod
    def apply(self, command: FanCommand) -> None:
        """
        Apply a fan command.
        """
        raise NotImplementedError

    @abstractmethod
    def get_status(self) -> ControllerStatus:
        """
        Read controller status.
        """
        raise NotImplementedError

    @abstractmethod
    def heartbeat(self) -> None:
        """
        Notify the controller that the host is alive.
        """
        raise NotImplementedError

    @abstractmethod
    def clear_faults(self) -> None:
        """
        Clear any active controller fault.
        """
        raise NotImplementedError

    @abstractmethod
    def reconnect(self) -> None:
        """
        Reconnect to the fan controller.
        """
        raise NotImplementedError

    @abstractmethod
    def close(self) -> None:
        """
        Release resources.
        """
        raise NotImplementedError
