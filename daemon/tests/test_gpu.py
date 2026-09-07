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


def test_find_gpu_by_uuid_returns_matching_gpu():
    monitor = object.__new__(NVMLMonitor)

    handle_0 = "handle-0"
    handle_1 = "handle-1"

    with (
        patch(
            "gpu_fanctl.gpu.nvml.pynvml.nvmlDeviceGetCount",
            return_value=2,
        ),
        patch(
            "gpu_fanctl.gpu.nvml.pynvml.nvmlDeviceGetHandleByIndex",
            side_effect=[handle_0, handle_1],
        ),
        patch(
            "gpu_fanctl.gpu.nvml.pynvml.nvmlDeviceGetUUID",
            side_effect=["GPU-other", "GPU-target"],
        ),
    ):
        handle = monitor._find_gpu_by_uuid("GPU-target")

    assert handle == handle_1


def test_find_gpu_by_uuid_raises_when_gpu_is_not_found():
    monitor = object.__new__(NVMLMonitor)

    with (
        patch(
            "gpu_fanctl.gpu.nvml.pynvml.nvmlDeviceGetCount",
            return_value=2,
        ),
        patch(
            "gpu_fanctl.gpu.nvml.pynvml.nvmlDeviceGetHandleByIndex",
            side_effect=["handle-0", "handle-1"],
        ),
        patch(
            "gpu_fanctl.gpu.nvml.pynvml.nvmlDeviceGetUUID",
            side_effect=["GPU-one", "GPU-two"],
        ),
    ):
        with pytest.raises(
            GPUMonitorError,
            match="GPU-target",
        ):
            monitor._find_gpu_by_uuid("GPU-target")


def test_nvml_monitor_initializes_and_selects_gpu():
    with (
        patch(
            "gpu_fanctl.gpu.nvml.pynvml.nvmlInit",
        ),
        patch(
            "gpu_fanctl.gpu.nvml.pynvml.nvmlDeviceGetCount",
            return_value=1,
        ),
        patch(
            "gpu_fanctl.gpu.nvml.pynvml.nvmlDeviceGetHandleByIndex",
            return_value="handle-0",
        ),
        patch(
            "gpu_fanctl.gpu.nvml.pynvml.nvmlDeviceGetUUID",
            return_value="GPU-target",
        ),
        patch(
            "gpu_fanctl.gpu.nvml.pynvml.nvmlShutdown",
        ) as shutdown,
    ):
        monitor = NVMLMonitor("GPU-target")

    assert monitor.handle == "handle-0"
    shutdown.assert_not_called()


def test_nvml_monitor_shuts_down_nvml_when_gpu_lookup_fails():
    with (
        patch(
            "gpu_fanctl.gpu.nvml.pynvml.nvmlInit",
        ),
        patch(
            "gpu_fanctl.gpu.nvml.pynvml.nvmlDeviceGetCount",
            return_value=1,
        ),
        patch(
            "gpu_fanctl.gpu.nvml.pynvml.nvmlDeviceGetHandleByIndex",
            return_value="handle-0",
        ),
        patch(
            "gpu_fanctl.gpu.nvml.pynvml.nvmlDeviceGetUUID",
            return_value="GPU-other",
        ),
        patch(
            "gpu_fanctl.gpu.nvml.pynvml.nvmlShutdown",
        ) as shutdown,
    ):
        with pytest.raises(GPUMonitorError, match="GPU-target"):
            NVMLMonitor("GPU-target")

    shutdown.assert_called_once()


def test_nvml_monitor_raises_gpu_monitor_error_when_initialization_fails():
    with patch(
        "gpu_fanctl.gpu.nvml.pynvml.nvmlInit",
        side_effect=pynvml.NVMLError("NVML unavailable"),
    ):
        with pytest.raises(
            GPUMonitorError,
            match="Failed to initialize NVML",
        ):
            NVMLMonitor("GPU-target")


def test_nvml_monitor_raises_gpu_monitor_error_when_gpu_enumeration_fails():
    with (
        patch("gpu_fanctl.gpu.nvml.pynvml.nvmlInit"),
        patch(
            "gpu_fanctl.gpu.nvml.pynvml.nvmlDeviceGetCount",
            side_effect=pynvml.NVMLError("Enumeration failed"),
        ),
        patch("gpu_fanctl.gpu.nvml.pynvml.nvmlShutdown") as shutdown,
    ):
        with pytest.raises(
            GPUMonitorError,
            match="Failed to find GPU",
        ):
            NVMLMonitor("GPU-target")

    shutdown.assert_called_once()
