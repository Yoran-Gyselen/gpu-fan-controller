from abc import ABC, abstractmethod

from .models import GPUState


class GPUMonitor(ABC):
    @abstractmethod
    def read(self) -> GPUState:
        """
        Read current GPU telemetry.
        """
        pass

    @abstractmethod
    def close(self) -> None:
        """
        Release resources.
        """
        pass
