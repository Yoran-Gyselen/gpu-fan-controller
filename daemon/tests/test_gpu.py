from unittest.mock import patch

import pynvml
import pytest

from gpu_fanctl.exceptions import GPUMonitorError
from gpu_fanctl.gpu.models import GPUState
from gpu_fanctl.gpu.nvml import NVMLMonitor


def test_nvml_read_returns_gpu_state():
    monitor = object.__new__(NVMLMonitor)
    monitor.handle = "fake-handle"

    utilization = type("Utilization", (), {"gpu": 75})()
    memory = type("Memory", (), {"used": 8_000_000_000})()

    with (
        patch(
            "gpu_fanctl.gpu.nvml.pynvml.nvmlDeviceGetTemperature",
            return_value=55,
        ),
        patch(
            "gpu_fanctl.gpu.nvml.pynvml.nvmlDeviceGetUtilizationRates",
            return_value=utilization,
        ),
        patch(
            "gpu_fanctl.gpu.nvml.pynvml.nvmlDeviceGetPowerUsage",
            return_value=140_000,
        ),
        patch(
            "gpu_fanctl.gpu.nvml.pynvml.nvmlDeviceGetMemoryInfo",
            return_value=memory,
        ),
    ):
        state = monitor.read()

    assert isinstance(state, GPUState)
    assert state.temperature == 55
    assert state.utilization == 75
    assert state.power == 140.0
    assert state.memory_used == 8_000_000_000


def test_nvml_read_raises_gpu_monitor_error():
    monitor = object.__new__(NVMLMonitor)
    monitor.handle = "fake-handle"

    with patch(
        "gpu_fanctl.gpu.nvml.pynvml.nvmlDeviceGetTemperature",
        side_effect=pynvml.NVMLError("GPU unavailable"),
    ):
        with pytest.raises(GPUMonitorError, match="Failed to read GPU telemetry"):
            monitor.read()
