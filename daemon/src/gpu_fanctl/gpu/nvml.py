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

        try:
            pynvml.nvmlInit()
        except pynvml.NVMLError as exc:
            raise GPUMonitorError("Failed to initialize NVML") from exc

        try:
            self.handle = self._find_gpu_by_uuid(gpu_uuid)
        except GPUMonitorError:
            pynvml.nvmlShutdown()
            raise

        logger.info("NVML initialized")

    def _find_gpu_by_uuid(self, gpu_uuid: str) -> pynvml.nvmlDevice_t:
        try:
            device_count = pynvml.nvmlDeviceGetCount()

            for index in range(device_count):
                handle = pynvml.nvmlDeviceGetHandleByIndex(index)
                current_uuid = pynvml.nvmlDeviceGetUUID(handle)

                if current_uuid == gpu_uuid:
                    return handle

        except pynvml.NVMLError as exc:
            raise GPUMonitorError("Failed to find GPU") from exc

        raise GPUMonitorError(f"GPU with UUID {gpu_uuid} not found")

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
