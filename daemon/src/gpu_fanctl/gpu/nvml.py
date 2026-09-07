import logging
from datetime import datetime

import pynvml

from gpu_fanctl.exceptions import GPUMonitorError

from .base import GPUMonitor
from .models import GPUState

logger = logging.getLogger(__name__)


class NVMLMonitor(GPUMonitor):
    def __init__(self, gpu_uuid: str) -> None:
        logger.info("Initializing NVML")

        pynvml.nvmlInit()

        self.handle = pynvml.nvmlDeviceGetHandleByIndex(0)

        logger.info("NVML initialized")

    def read(self) -> GPUState:
        try:
            temperature = pynvml.nvmlDeviceGetTemperature(
                self.handle,
                pynvml.NVML_TEMPERATURE_GPU,
            )

            utilization = pynvml.nvmlDeviceGetUtilizationRates(self.handle)

            power = pynvml.nvmlDeviceGetPowerUsage(self.handle) / 1000

            memory = pynvml.nvmlDeviceGetMemoryInfo(self.handle)

        except pynvml.NVMLError as exc:
            raise GPUMonitorError("Failed to read GPU telemetry") from exc

        return GPUState(
            temperature=temperature,
            utilization=utilization.gpu,
            power=power,
            memory_used=memory.used,
            timestamp=datetime.now(),
        )

    def close(self) -> None:
        logger.info("Shutting down NVML")

        pynvml.nvmlShutdown()
