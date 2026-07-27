from abc import ABC, abstractmethod

from gpu_fanctl.gpu import GPUState

from .models import FanCommand


class FanPolicy(ABC):
    """
    Base interface for all fan control policies.
    """

    @abstractmethod
    def calculate(self, gpu: GPUState) -> FanCommand:
        """
        Calculate the desired fan command for the given GPU state.
        """
        raise NotImplementedError
